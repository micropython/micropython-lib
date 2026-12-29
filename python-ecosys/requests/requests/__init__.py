import socket


class BodyStream:
    def __init__(self, sock, remaining):
        self._sock = sock
        self._chunk = remaining < 0
        self._remaining = remaining

    def read(self, n=-1):
        buf = bytearray(n if n >= 0 else 256)
        if n >= 0:
            got = self.readinto(buf)
            return buf[:got] if got else b""
        result = b""
        while True:
            got = self.readinto(buf)
            if not got:
                return result
            result += buf[:got]

    def readinto(self, buf):
        s = self._sock
        if self._remaining <= 0:
            if self._remaining == 0:
                return 0
            self._remaining = int(s.readline().split(b";")[0], 16)
            if self._remaining == 0:
                while True:
                    l = s.readline()
                    if not l or l == b"\r\n":
                        return 0
        if len(buf) > self._remaining:
            buf = memoryview(buf)[: self._remaining]
        got = s.readinto(buf)
        if not got:
            raise ValueError("Connection closed before body complete")
        self._remaining -= got
        if self._remaining == 0 and self._chunk:
            s.readline()
            self._remaining = -1
        return got

    def close(self):
        self._sock.close()


class Response:
    def __init__(self, f):
        self.raw = f
        self.encoding = "utf-8"
        self._cached = None

    def close(self):
        if self.raw:
            self.raw.close()
            self.raw = None
        self._cached = None

    @property
    def content(self):
        if self._cached is None:
            try:
                self._cached = self.raw.read()
            finally:
                self.raw.close()
                self.raw = None
        return self._cached

    @property
    def text(self):
        return str(self.content, self.encoding)

    def json(self):
        import json

        return json.loads(self.content)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def request(
    method,
    url,
    data=None,
    json=None,
    headers=None,
    stream=None,
    auth=None,
    timeout=None,
    parse_headers=True,
    verify=False,
):
    headers = (headers or {}).copy()
    chunked_data = data and getattr(data, "__next__", None) and not getattr(data, "__len__", None)

    if auth is not None:
        import binascii

        username, password = auth
        formatted = b"{}:{}".format(username, password)
        formatted = str(binascii.b2a_base64(formatted)[:-1], "ascii")
        headers["Authorization"] = "Basic {}".format(formatted)

    origin = None  # scheme, host and port of the request that was redirected
    context = None  # TLS context, shared by every https request of a redirect chain
    # The first request, then up to 30 redirects, as in CPython requests.
    for _ in range(31):
        redirect = None  # redirection url, None means no redirection
        try:
            proto, dummy, host, path = url.split("/", 3)
        except ValueError:
            proto, dummy, host = url.split("/", 2)
            path = ""
        if proto == "http:":
            port = 80
        elif proto == "https:":
            import tls

            port = 443
        else:
            raise ValueError("Unsupported protocol: " + proto)

        for splitter in "?#":
            host, *_path = host.split(splitter, 1)
            if _path:
                path = splitter + _path[0] + path

        if ":" in host:
            host, port = host.split(":", 1)
            port = int(port)

        # As in CPython requests, keep Authorization on a redirect only to the
        # same scheme, host and port, or from http to https on the default ports.
        # Cookie, given in headers, follows the same rule.
        if (
            origin
            and origin != (proto, host, port)
            and (origin, proto, port) != (("http:", host, 80), "https:", 443)
        ):
            headers.pop("Authorization", None)
            headers.pop("Cookie", None)

        ai = socket.getaddrinfo(host, port, 0, socket.SOCK_STREAM)[0]

        resp_d = None
        if parse_headers is not False:
            resp_d = {}

        if proto == "https:" and context is None:
            if verify is True:
                # As in CPython requests, True would verify against a default store
                # of root certificates, which MicroPython doesn't have.
                raise NotImplementedError("verify=True; pass the path of a CA file")
            # Set up the context before opening the socket, so that a CA file that
            # fails to load leaves nothing to close.
            context = tls.SSLContext(tls.PROTOCOL_TLS_CLIENT)
            context.verify_mode = tls.CERT_NONE
            if verify:
                context.verify_mode = tls.CERT_REQUIRED
                with open(verify, "rb") as f:
                    context.load_verify_locations(f.read())

        s = socket.socket(ai[0], socket.SOCK_STREAM, ai[2])

        try:
            if timeout is not None:
                # Note: settimeout is not supported on all platforms, will raise
                # an AttributeError if not available.
                s.settimeout(timeout)
            s.connect(ai[-1])
            if proto == "https:":
                s = context.wrap_socket(s, server_hostname=host)
            s.write(b"%s /%s HTTP/1.1\r\n" % (method, path))

            if "Host" not in headers:
                headers["Host"] = host

            if json is not None:
                assert data is None
                from json import dumps

                data = dumps(json)
                json = None

                if "Content-Type" not in headers:
                    headers["Content-Type"] = "application/json"

            if data:
                if chunked_data:
                    if "Transfer-Encoding" not in headers and "Content-Length" not in headers:
                        headers["Transfer-Encoding"] = "chunked"
                else:
                    if isinstance(data, str):
                        data = bytes(data, "utf-8")
                    if "Content-Length" not in headers:
                        headers["Content-Length"] = str(len(data))

            if "Connection" not in headers:
                headers["Connection"] = "close"

            # Iterate over keys to avoid tuple alloc
            for k in headers:
                s.write(k)
                s.write(b": ")
                s.write(headers[k])
                s.write(b"\r\n")

            s.write(b"\r\n")

            if data:
                if chunked_data:
                    if headers.get("Transfer-Encoding") == "chunked":
                        for chunk in data:
                            s.write(b"%x\r\n" % len(chunk))
                            s.write(chunk)
                            s.write(b"\r\n")
                        s.write("0\r\n\r\n")
                    else:
                        for chunk in data:
                            s.write(chunk)
                else:
                    s.write(data)

            l = s.readline().split(None, 2)
            if len(l) < 2:
                # Invalid response
                raise ValueError("HTTP error: BadStatusLine:\n%s" % l)
            status = int(l[1])
            reason = l[2].rstrip() if len(l) > 2 else ""
            remaining = None
            chunked = False
            while True:
                l = s.readline()
                if not l or l == b"\r\n":
                    break
                # print(l)
                lowerl = l.lower()
                if lowerl.startswith(b"transfer-encoding:"):
                    chunked = b"chunked" in l
                elif lowerl.startswith(b"location:") and (200 < status or status > 299):
                    if status not in [301, 302, 303, 307, 308]:
                        raise NotImplementedError("Redirect %d not yet supported" % status)
                    redirect = str(l[10:-2], "utf-8")
                    if redirect.startswith("/"):
                        redirect = proto + "//" + host + ":" + str(port) + redirect
                if parse_headers is False:
                    pass
                elif parse_headers is True:
                    l = str(l, "utf-8")
                    k, v = l.split(":", 1)
                    v = v.strip()
                    resp_d[k] = v
                    if lowerl.startswith(b"content-length:"):
                        remaining = int(v)
                else:
                    parse_headers(l, resp_d)
        except:
            # Close the socket whatever went wrong: a certificate that fails
            # verification raises ValueError, and running out of memory MemoryError.
            s.close()
            raise

        if redirect:
            s.close()
            if verify and proto == "https:" and not redirect.startswith("https:"):
                # A verified request never continues unencrypted.
                raise ValueError("verify: redirect to " + redirect)
            # Use the host specified in the redirect URL, as it may not be the same as the original URL.
            headers.pop("Host", None)
            if status in [301, 302, 303]:
                # Follow without a body, so drop the headers describing it.
                headers.pop("Content-Length", None)
                headers.pop("Content-Type", None)
                headers.pop("Transfer-Encoding", None)
                data = None
                method = "HEAD" if method == "HEAD" else "GET"
            url = redirect
            origin = (proto, host, port)
        else:
            if chunked:
                remaining = -1
            if method == "HEAD":
                # A response to HEAD has no body, whatever its headers say.
                remaining = 0
            resp = Response(s if remaining is None else BodyStream(s, remaining))
            resp.status_code = status
            resp.reason = reason
            if resp_d is not None:
                resp.headers = resp_d
            return resp

    raise ValueError("Too many redirects")


def head(url, **kw):
    return request("HEAD", url, **kw)


def get(url, **kw):
    return request("GET", url, **kw)


def post(url, **kw):
    return request("POST", url, **kw)


def put(url, **kw):
    return request("PUT", url, **kw)


def patch(url, **kw):
    return request("PATCH", url, **kw)


def delete(url, **kw):
    return request("DELETE", url, **kw)
