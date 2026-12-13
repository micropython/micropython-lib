from examples.mock_can import MockCAN


def test_filters():
    can = MockCAN()
    ext, rtr = can.FLAG_EXT_ID, can.FLAG_RTR
    # One masked standard-ID filter and one exact extended RTR filter.
    can.set_filters([(0x120, 0x7F0, 0), (0x123, 0x1FFFFFFF, ext | rtr)])
    can.inject(0x123, b"extended data", ext)
    can.inject(0x124, b"", ext | rtr)
    can.inject(0x133, b"wrong ID")
    can.inject(0x121, b"standard")
    can.inject(0x122, b"", rtr)
    can.inject(0x123, b"", ext | rtr)
    assert can.recv() == (0x121, b"standard", 0, 0)
    assert can.recv() == (0x122, b"", rtr, 0)
    assert can.recv() == (0x123, b"", ext | rtr, 0)
    assert can.recv() is None


def test_counters():
    can = MockCAN()
    can.set_filters(None)
    can.send(0x123, b"\x01")
    can.inject(0x456, b"\x02")
    assert can.get_counters() == [0, 0, 0, 0, 0, 0, 2, 0]
    assert can.recv() == (0x123, b"\x01", 0, 0)
    assert can.get_counters() == [0, 0, 0, 0, 0, 0, 1, 0]


test_filters()
test_counters()
print("MockCAN filter and counter tests passed")
