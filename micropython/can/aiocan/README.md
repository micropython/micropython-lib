# aiocan

An async CAN bus library for MicroPython, built on top of `machine.CAN` and
`asyncio`. Modelled after [aioble](../../bluetooth/aioble/), it bridges the
`machine.CAN` IRQ callback to cooperative tasks via `asyncio.ThreadSafeFlag`,
so CAN traffic can be processed without threads or polling loops.

## Installation

Once `aiocan` is published to the micropython-lib package index:

```python
import mip
mip.install("aiocan")
```

Until then, copy the `aiocan/` directory from this source checkout to
`/lib/aiocan/` on your device. The firmware must already provide the native
APIs listed in [Dependencies](#dependencies); installing this package does
not add CAN support or `asyncio.Queue` to older firmware.

## Quick start

```python
import asyncio
from machine import CAN
import aiocan

async def main():
    # Create a machine.CAN object and wrap it with aiocan.Bus
    can = CAN(1, bitrate=500_000)
    can.set_filters(None)  # machine.CAN defaults to rejecting all frames
    bus = aiocan.Bus(can)

    # Send a raw CAN frame
    await bus.send(0x123, b'\x01\x02\x03')

    # Receive a single frame (blocks until one arrives)
    msg = await bus.recv(0x456, timeout_ms=500)
    print(hex(msg.id), msg.data)

    # Subscribe to repeated messages (e.g. a PDO)
    async with bus.subscribe(0x181) as q:
        for _ in range(10):
            msg = await q.get()
            print(msg)

    # Subscribe to several IDs on one queue
    async with bus.subscribe([0x181, 0x182, 0x183]) as q:
        for _ in range(10):
            msg = await q.get()
            print(msg)

    # Subscribe to every frame on the bus
    async with bus.subscribe_all() as q:
        for _ in range(10):
            msg = await q.get()
            print(msg)

    # Periodic transmit — returns a handle to update or cancel
    heartbeat = bus.send_periodic(0x700 | 0x01, b'\x05', period_ms=1000)
    await asyncio.sleep(5)
    heartbeat.update(b'\x7F')   # change payload
    heartbeat.cancel()           # stop

    await bus.deinit()

asyncio.run(main())
```

## Two-board example

[`examples/two_board_ping.py`](examples/two_board_ping.py) exchanges numbered
ping and pong frames between the LilyGo T-2CAN and a Pyboard v1.1. Copy the
file to both boards, set `ROLE = "ping"` on one and `ROLE = "echo"` on the
other, then run both. Each board must have `aiocan` installed and firmware
meeting the [Dependencies](#dependencies).

The example uses 500 kbit/s and controller 1 on each board. The T-2CAN uses
its onboard CAN-B transceiver (GPIO7 TX, GPIO6 RX). On the Pyboard v1.1,
connect Y4/TX (PB9) to the transceiver TX input and Y3/RX (PB8) to its RX
output. Connect both transceivers' CANH and CANL lines together, and connect
the Pyboard transceiver ground to the Pyboard ground. With two 120-ohm
terminators, resistance across CANH and CANL should be about 60 ohms.

## API

### `aiocan.Bus(can)`

Wrap a `machine.CAN`-compatible object with async receive dispatching.
`can` must already be constructed and configured (bitrate, mode and receive
filters) before being passed in. `Bus` preserves the filter configuration; it
does not change filters implicitly. `machine.CAN` starts in accept-none mode,
so call `can.set_filters(None)` to receive all frames, or install filters for
the IDs you need. Any `machine.CAN`-like object is accepted — useful for
passing mock objects in tests.

```python
import asyncio
from machine import CAN
import aiocan

async def main():
    # Omit mode=CAN.MODE_LOOPBACK for normal operation.
    can = CAN(1, bitrate=250_000, mode=CAN.MODE_LOOPBACK)
    can.set_filters(None)
    bus = aiocan.Bus(can)
    try:
        async with bus.subscribe(0x123) as q:
            await bus.send(0x123, b'\x01')
            print(await asyncio.wait_for_ms(q.get(), 500))
    finally:
        await bus.deinit()

asyncio.run(main())
```

Mode constants come from `machine.CAN` directly (e.g. `CAN.MODE_LOOPBACK`),
since they're only needed when constructing the `machine.CAN` object itself.
State constants are mirrored onto the `Bus` instance at construction time
(e.g. `bus.STATE_ACTIVE`, `bus.STATE_BUS_OFF`) for convenience.

`Bus` must be constructed from within a running asyncio event loop — it
starts a background receive task immediately — typically as the first thing
done inside the `async def main()` passed to `asyncio.run()`.

---

#### `await bus.send(can_id, data, flags=0)`

Send a CAN frame. `flags` may include `machine.CAN.FLAG_RTR` and/or
`machine.CAN.FLAG_EXT_ID`. Raises `BusOffError` if the controller is in the
`BUS_OFF` state, or `TxError` if the hardware TX queue is full.

---

#### `await bus.recv(can_id, timeout_ms=None)`

Wait for a single frame with the given arbitration ID. Returns a `Message`.
Raises `CanTimeoutError` if `timeout_ms` elapses without a matching frame.

---

#### `bus.subscribe(can_id, maxsize=4)`

Async context manager that yields an `asyncio.Queue` (see
[Dependencies](#dependencies)), populated as matching frames arrive. Frames
are dropped (with a warning) if the queue is full.

```python
async with bus.subscribe(0x181) as q:
    msg = await q.get()
```

`can_id` may also be a list or tuple of IDs, in which case frames matching
any of them are delivered to the same queue:

```python
async with bus.subscribe([0x181, 0x182, 0x183]) as q:
    msg = await q.get()
```

Multiple subscribers for the same `can_id` are supported; each queue receives
the same `Message` object for a matching frame. Treat received messages as
read-only, since changing their attributes affects other subscribers.

---

#### `bus.subscribe_all(maxsize=4)`

Async context manager that yields an `asyncio.Queue` receiving every frame on
the bus, regardless of arbitration ID. Behaves like `subscribe()` in all
other respects (dropped frames on overflow, multiple subscribers allowed) and
can be used alongside ID-specific subscriptions. Queues share the same
`Message` object for a matching frame.

```python
async with bus.subscribe_all() as q:
    msg = await q.get()
```

---

#### `bus.send_periodic(can_id, data, period_ms, flags=0)` → `PeriodicTask`

Start transmitting `data` on `can_id` every `period_ms` milliseconds.

Transmission is best-effort: if the controller rejects a send, that cycle is
dropped without retrying. Rejections and exceptions produce warnings when
`aiocan.set_log_level(2)` (or higher) is enabled; warnings are disabled by
default. The task continues with the next cycle.

---

#### `bus.state()` → `int`

Return the current bus state (one of the `bus.STATE_*` constants).

---

#### `await bus.wait_state_change()` → `int`

Wait for a native `CAN.IRQ_STATE` notification, then return the controller's
current state. These notifications report transitions to a more severe error
state, not recovery to a less severe state. Use `state()` to inspect the
current state; `restart()` returns the state after bus-off recovery.

Only one task may wait on this method at a time. Notifications are coalesced,
not queued: a pending notification can make the call return immediately, and
the returned state need not be the state that originally triggered it.

```python
state = await bus.wait_state_change()
if state == bus.STATE_BUS_OFF:
    await bus.restart()
```

---

#### `bus.set_filters(filters)`

Configure hardware receive filters. Frames that do not match are discarded by
the controller before reaching the CPU.

| Value | Effect |
|---|---|
| `None` | Accept all |
| `[]` | Reject all |
| `[(id, mask, flags), ...]` | Accept frames where `frame_id & mask == id & mask` |

`machine.CAN` starts in accept-none mode. Call `set_filters()` before
receiving if you want frames delivered.

Filters are applied before subscription matching: a frame that a filter
rejects never reaches the controller, so an active `subscribe()` /
`subscribe_all()` for that ID will silently see nothing.

---

#### `bus.get_counters()`

Return controller error/activity counters (TEC, REC, pending TX/RX, overruns).

---

#### `await bus.restart()`

Request recovery from `BUS_OFF`. Polls until the controller is no longer in
the BUS_OFF state, then returns the new state.

---

#### `await bus.deinit()`

Cancel the background receive task and shut down the CAN controller.

---

### `aiocan.Message`

Received frames are returned as `Message` objects.

| Attribute | Type | Description |
|---|---|---|
| `id` | `int` | Arbitration ID |
| `data` | `bytes` | Payload (0–8 bytes) |
| `error_flags` | `int` | Error flags (`RECV_ERR_FULL`, `RECV_ERR_OVERRUN`) |
| `rtr` | `bool` | Remote transmission request frame |
| `extid` | `bool` | 29-bit extended ID frame |

---

### `aiocan.PeriodicTask`

Returned by `bus.send_periodic()`. Its `can_id`, `period_ms` and `flags`
attributes are public and safe to change directly between cycles — the
transmit loop re-reads them each time.

#### `task.update(data)`

Replace the payload for subsequent transmissions. If `len(data)` matches the
existing payload length the update is done in-place (no allocation); otherwise
a new `bytearray` is allocated.

#### `task.cancel()`

Stop the periodic transmission. `await bus.deinit()` also cancels all periodic
tasks started by that bus before deinitialising the CAN controller.

---

### Exceptions

| Exception | Description |
|---|---|
| `CanError` | Base class for aiocan errors |
| `BusOffError` | Raised by `send()` when the controller is in the BUS_OFF state |
| `TxError` | TX queue was full when `send()` was called |
| `CanTimeoutError` | `recv()` timed out without a matching frame |

`CanTimeoutError` is a subclass of `CanError`, so `except CanError` still
catches it.

---

## Logging

Call `aiocan.set_log_level(n)` to control verbosity — assigning directly to
`aiocan.log_level` has no effect, since it's a plain int copied into the
package namespace at import time, not a live reference:

| Value | Output |
|---|---|
| `0` | Silent |
| `1` | Errors only (default) |
| `2` | Errors + warnings |
| `3` | + info messages |

---

## Dependencies

The firmware must provide:

- The unified `machine.CAN` API (`irq()`, `recv()` without a FIFO argument,
  and `send()` with flags) on a CAN-capable port and board.
- MicroPython `asyncio`, including `ThreadSafeFlag`, `Queue`, and `QueueFull`.
  Core Queue support was added in
  [micropython/micropython#19459](https://github.com/micropython/micropython/pull/19459).

These are firmware requirements, not additional packages installed by `mip`.
The separate `aioqueue` package does not satisfy the core `asyncio.Queue`
import used by aiocan. CPython's standard `asyncio` lacks `ThreadSafeFlag`;
the mock controller does not make aiocan directly runnable on CPython.

## Tests

With a MicroPython interpreter containing core `asyncio.Queue` support, run
`micropython -m tests.test_rx_fairness` and
`micropython -m tests.test_mock_can` from this directory. Neither test requires
CAN hardware.

## Notes

- **machine.CAN API**: older port-specific APIs (STM32
  `rxcallback`/`recv(fifo)`) are not supported.
- **Threading**: aiocan is single-threaded. All interaction must happen from
  within `asyncio.run()`.
- **Receive scheduling**: the receive task yields after each dispatched frame,
  allowing subscribers and timers to run while the controller still has queued
  frames. This adds a scheduler handoff per frame; it does not prevent queue
  overflow when a subscriber cannot keep up.
- **IRQ safety**: `Bus._irq()` only calls `ThreadSafeFlag.set()`, which is
  safe to call from hard IRQ context.
- **Filter auto-configuration**: automatic `set_filters()` based on active
  subscriptions is a planned enhancement; for now, filters must be set
  manually.
