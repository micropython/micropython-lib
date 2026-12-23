# Copyright 2026 teamprof.net@gmail.com
#
# Permission is hereby granted, free of charge, to any person obtaining a copy of this
# software and associated documentation files (the "Software"), to deal in the Software
# without restriction, including without limitation the rights to use, copy, modify,
# merge, publish, distribute, sublicense, and/or sell copies of the Software, and to
# permit persons to whom the Software is furnished to do so, subject to the following
# conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
# INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
# PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
# HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE
# SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
import sys

from mpyprof.queue import Queue
from mpyprof.app_message import AppMessage
from mpyprof.log import Debug


class mpyProf:
    def __init__(self, queue_size=16):
        self._queue = Queue(queue_size)
        self._handlers = {}
        self._profiler = None
        self._done = False

    async def post_event(self, event, arg0=0, arg1=0, obj=None):
        """post event"""
        msg = AppMessage(event, arg0, arg1, obj)
        await self._queue.put(msg)

    async def on_message(self, msg):
        """route message to handler"""
        if msg.event in self._handlers:
            await self._handlers[msg.event](msg)
        else:
            self._unsupportedHandler(msg)

    async def message_loop_forever(self):
        """infinite loop to handle messages"""

        class _NullCtx:
            def __enter__(self):
                pass

            def __exit__(self, *args):
                pass

        _NULL_CTX = _NullCtx()
        ctx = self._profiler.measure(type(self).__name__) if self._profiler else _NULL_CTX

        while not self._done:
            msg = await self._queue.get()
            try:
                with ctx:
                    await self.on_message(msg)
            except Exception as e:
                sys.print_exception(e)

    def _unsupportedHandler(self, msg):
        class_name = type(self).__name__
        Debug.log(
            f"{class_name}: unsupported event={msg.event}, arg0={msg.arg0}, arg1={msg.arg1}, obj={msg.obj}"
        )
