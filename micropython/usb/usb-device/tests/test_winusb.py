# Run from usb-device: micropython -m tests.test_winusb
import struct
from usb.device.winusb import WinUSB

GUID = "{12345678-1234-5678-9ABC-DEF012345678}"
GUID_PROPERTY = struct.pack("<HHHH", 10 + 42 + 80, 4, 7, 42) + b"".join(
    struct.pack("<H", ord(c)) for c in "DeviceInterfaceGUIDs\0"
)
GUID_PROPERTY += struct.pack("<H", 80) + b"".join(struct.pack("<H", ord(c)) for c in GUID + "\0\0")
COMPATIBLE_ID = struct.pack("<HH8s8s", 20, 3, b"WINUSB", b"")

# Single function: header, compatible ID and GUID property.
winusb = WinUSB(guid=GUID)
expected = COMPATIBLE_ID + GUID_PROPERTY
assert (
    winusb.descriptor_set()
    == struct.pack("<HHIH", 10, 0, 0x06030000, 10 + len(expected)) + expected
)

# Composite: configuration subset 0 and function subset for the interface number.
winusb = WinUSB(guid=GUID, composite=True)
winusb.interface_number = 3
features = COMPATIBLE_ID + GUID_PROPERTY
function = struct.pack("<HHBBH", 8, 2, 3, 0, 8 + len(features))
config = struct.pack("<HHBBH", 8, 1, 0, 0, 16 + len(features))
expected = config + function + features
assert (
    winusb.descriptor_set()
    == struct.pack("<HHIH", 10, 0, 0x06030000, 10 + len(expected)) + expected
)

# The GUID is optional.
assert len(WinUSB().descriptor_set()) == 10 + len(COMPATIBLE_ID)

# BOS holds one platform capability that gives the set length and vendor code.
winusb = WinUSB(vendor_code=0x42, guid=GUID)
bos = winusb.desc_bos()
assert bos[:5] == struct.pack("<BBHB", 5, 15, len(bos), 1) and len(bos) == 33
assert bos[5:8] == bytes((28, 16, 5))
assert bos[9:25] == b"\xdf\x60\xdd\xd8\x89\x45\xc7\x4c\x9c\xd2\x65\x9d\x9e\x64\x8a\x9f"
assert struct.unpack("<IHB", bos[25:32]) == (0x06030000, len(winusb.descriptor_set()), 0x42)

# Only the descriptor set request is answered; anything else falls through.
request = struct.pack("<BBHHH", 0xC0, 0x42, 0, 7, 1000)
assert winusb.control_xfer(1, request) == winusb.descriptor_set()
assert winusb.control_xfer(2, request) is True
for other in (
    struct.pack("<BBHHH", 0xC0, 0x43, 0, 7, 1000),  # other vendor code
    struct.pack("<BBHHH", 0xC0, 0x42, 0, 8, 1000),  # other wIndex
    struct.pack("<BBHHH", 0x40, 0x42, 0, 7, 0),  # host to device
):
    assert winusb.control_xfer(1, other) is None

print("WinUSB tests passed")
