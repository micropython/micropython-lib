# MIT license; Copyright (c) 2026 Andrew Leech
#
# Microsoft OS 2.0 descriptors that make Windows bind WinUSB to one interface.
#
# Pass desc_bos() and control_xfer to usb.device.get().init() as desc_bos= and
# device_control_xfer=, and set interface_number from the interface's desc_cfg().
import struct

_MS_OS_20_UUID = b"\xdf\x60\xdd\xd8\x89\x45\xc7\x4c\x9c\xd2\x65\x9d\x9e\x64\x8a\x9f"
_MS_OS_20_VERSION = 0x06030000


def _utf16(value):
    # Property names and GUIDs are ASCII.
    return b"".join(struct.pack("<H", ord(c)) for c in value)


class WinUSB:
    # vendor_code is the bRequest Windows uses to read the descriptor set.
    # guid is a braced GUID string naming the interface for host software. Make it unique
    # per product; {DEE824EF-729B-4A0E-9C14-B7117D33A817} fails to bind.
    # composite must be True if the device has more than one function.
    def __init__(self, vendor_code=0x20, guid=None, composite=False):
        self.vendor_code = vendor_code
        self.guid = guid
        self.composite = composite
        self.interface_number = 0  # First interface of the WinUSB function.
        self._descriptor_set = None

    def descriptor_set(self):
        features = struct.pack("<HH8s8s", 20, 3, b"WINUSB", b"")
        if self.guid:
            name = _utf16("DeviceInterfaceGUIDs\0")
            value = _utf16(self.guid + "\0\0")
            features += (
                struct.pack("<HHHH", 10 + len(name) + len(value), 4, 7, len(name))
                + name
                + struct.pack("<H", len(value))
                + value
            )
        if self.composite:
            function = struct.pack("<HHBBH", 8, 2, self.interface_number, 0, 8 + len(features))
            # Windows uses a zero-based configuration index here, although the
            # specification names the field bConfigurationValue.
            features = (
                struct.pack("<HHBBH", 8, 1, 0, 0, 8 + len(function) + len(features))
                + function
                + features
            )
        return struct.pack("<HHIH", 10, 0, _MS_OS_20_VERSION, 10 + len(features)) + features

    def desc_bos(self):
        capability = struct.pack(
            "<BBBB16sIHBB",
            28,
            16,
            5,
            0,
            _MS_OS_20_UUID,
            _MS_OS_20_VERSION,
            len(self.descriptor_set()),
            self.vendor_code,
            0,
        )
        return struct.pack("<BBHB", 5, 15, 5 + len(capability), 1) + capability

    def control_xfer(self, stage, request):
        # Vendor, device-to-host, wIndex 7 (MS_OS_20_DESCRIPTOR_INDEX).
        if request[0] != 0xC0 or request[1] != self.vendor_code or request[4] != 7:
            return None
        if stage == 1:
            self._descriptor_set = self.descriptor_set()  # Must stay alive for the transfer.
            return self._descriptor_set
        return True
