## requests

This module provides a lightweight version of the Python
[requests](https://requests.readthedocs.io/en/latest/) library.

It includes support for all HTTP verbs, https, json decoding of responses,
redirects, basic authentication, HTTP/1.1 requests, and reading response
bodies with Content-Length or Transfer-Encoding: chunked via streaming
``.raw`` or lazy ``.content``.

### Limitations

* Certificates are only verified when ``verify`` is the path of a CA file
  (see below). ``verify=True`` isn't supported yet.
* A dictionary passed as post data will not do automatic JSON or
  multipart-form encoding of post data (this can be done manually).
* Compressed requests/responses are not currently supported.
* File upload is not supported.
* HTTP keep-alive connection reuse is not supported (Connection: close by default).

### Verifying certificates

By default HTTPS requests accept any server certificate, as if
``verify=False``. To verify the certificate chain and the hostname, pass the
path of a CA file as ``verify``, as in CPython's requests:

```py
import requests

with requests.get("https://example.com", verify="ca.pem") as r:
    print(r.status_code)
```

* The file holds the root CA certificate the server's chain ends at: a single
  DER certificate, or one or more in PEM. The server must send any
  intermediate certificates. It's read into RAM for each request, so keep it
  to the roots you need rather than a whole CA bundle.
* ``verify=True`` raises ``NotImplementedError`` for https URLs: there's no
  default store of root certificates on the device.
* ``verify`` is ignored for ``http://`` URLs, as in CPython.
* The device's clock must be set, for example with ``ntptime``, or
  certificates fail their validity check.
* A certificate that fails verification raises ``ValueError`` (``OSError``
  in rare cases), so catch both when retrying.
* Redirects to ``https://`` are verified with the same file. Unlike CPython,
  a redirect from ``https://`` to ``http://`` raises ``ValueError`` instead of
  continuing unencrypted.
* Verification needs a port whose ``tls`` module uses mbedTLS. esp8266's
  axTLS can't verify certificates.
* Firmware that freezes ``requests`` uses the frozen copy ahead of one
  installed in ``/lib``.

### Redirects

Redirects (301, 302, 303, 307 and 308) to an absolute URL, or to a path
such as ``/next``, are followed up to 30 times; one more raises
``ValueError``. After a 301, 302 or 303, the request is sent again without
a body, as a GET unless it was a HEAD. After a 307 or 308, it's sent
again with the same method and body. A body given as a generator has
already been read by then, so it's sent empty.

A ``parse_headers`` callable is called with the header lines of every
response, redirects included. ``.headers`` is the dict it filled for the
last one.

As in CPython requests, ``Authorization`` is dropped when a redirect
changes the scheme, the host or the port, except from http to https on the
default ports. ``Cookie`` follows the same rule. Header names are matched as
written, so give them as ``Authorization`` and ``Cookie`` in ``headers``.

### Follow-up work

* Verifying certificates by default, which needs a source of root
  certificates on the device (see issue #838).
* ``stream=True`` incremental body reads (see issue #777).
