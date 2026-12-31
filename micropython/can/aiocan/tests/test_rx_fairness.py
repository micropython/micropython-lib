# Run on MicroPython with core asyncio.Queue support, from the aiocan directory:
# micropython -m tests.test_rx_fairness

import asyncio
import aiocan
from examples.mock_can import MockCAN


async def test_rx_fairness():
    can = MockCAN(loopback=False)
    can.set_filters(None)
    bus = aiocan.Bus(can)
    consumer = None
    try:
        # A ready consumer must be able to drain even a single-entry queue
        # while the receive task works through an existing controller backlog.
        async with bus.subscribe(0x123, maxsize=1) as q:

            async def consume():
                for sequence in range(16):
                    msg = await q.get()
                    assert msg.data == bytes((sequence,)), (sequence, msg.data)

            consumer = asyncio.create_task(consume())
            await asyncio.sleep_ms(0)
            for sequence in range(16):
                can.inject(0x123, bytes((sequence,)))
            await asyncio.wait_for_ms(consumer, 500)
    finally:
        if consumer is not None:
            consumer.cancel()
        await bus.deinit()
        await asyncio.sleep_ms(0)


asyncio.run(test_rx_fairness())
print("RX backlog delivered in order without starving the consumer")
