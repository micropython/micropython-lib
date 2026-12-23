import asyncio

import aiohttp


class Stream:
    def __init__(self):
        self.lines = iter((b"HTTP/1.1 101 Switching Protocols\r\n", b"\r\n"))
        self.close_count = 0

    async def readline(self):
        return next(self.lines)

    async def aclose(self):
        self.close_count += 1


class Session(aiohttp.ClientSession):
    async def request_raw(self, method, url, **kwargs):
        stream = Stream()
        return stream, stream


async def test_overlapping_websockets():
    session = Session()
    first = session.ws_connect("ws://example.com/first")
    second = session.ws_connect("ws://example.com/second")
    a = await first.__aenter__()
    b = await second.__aenter__()

    await first.__aexit__(None, None, None)
    assert a.ws.reader.close_count == 1
    assert b.ws.reader.close_count == 0
    await second.__aexit__(None, None, None)
    assert b.ws.reader.close_count == 1


asyncio.run(test_overlapping_websockets())
