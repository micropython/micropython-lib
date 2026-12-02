"""Composite CDC and WinUSB vendor interface that echoes bulk data.

Install usb-device and use firmware with BOTH runtime USBDevice.config(desc_bos=...)
and USBDevice.config(vendor_control=True) support. BOS support alone does not
imply vendor forwarding. Configuration fails explicitly if either requested
keyword is unavailable. The board must provide a built-in CDC driver;
builtin_driver=True retains it.

Assign a VID/PID owned by your project and use a GUID generated once for your
application. Reuse that GUID across devices/releases so host software can find
its DeviceInterfaceGUIDs interface. Omit guid to skip the registry property.
WinUSB's vendor_code must not collide with other device vendor requests. An
existing BOS can be supplied as desc_bos=; its capabilities are preserved.
An existing MS OS 2.0 capability is rejected to avoid advertising two handlers.
Interface descriptor builders may change their own state. If configuration
fails after a builder runs, activation is blocked until a configuration succeeds;
reconfigure or replace affected interface objects before reconnecting.
With BOS, the default bcdUSB is at least 0x0210; explicit values above
0x0200 are accepted for Windows BOS discovery. The composite MS OS 2.0
configuration subset uses index 0 for the first configuration. Microsoft
MS OS 2.0 table 11 describes this field as a configuration value, but on
Windows 11 with an H5 CDC + WinUSB composite, value 1 produced Code 28 with no
interface GUID; changing only this field to 0 on a fresh device instance
bound WinUSB and exposed the GUID.

This loopback is for full-speed USB only (64-byte bulk maximum packet size).
The vendor interface echoes bulk OUT data on bulk IN, one packet at a time.
The host should discover the endpoint addresses, write at most 64 bytes and
read the same number of bytes before sending the next packet. The device NAKs
OUT while the preceding echo is pending. Configuration is disconnected before
replacement. The GUID and VID/PID must be changed for a real product.
The OS 2.0 request is handled before device_control_xfer and interface callbacks.
An optional device_control_xfer(stage, request) callback returns None for an
unclaimed device-recipient vendor request, or False/True/a buffer under the same
rules as interface callbacks. Existing interface callbacks still handle their
requests. No Microsoft OS 1.0 descriptors are provided.
"""

import usb.device
from usb.device.core import Interface
from usb.device.winusb import WinUSB


class VendorInterface(Interface):
    def __init__(self):
        super().__init__()
        self.buffer = bytearray(64)
        self.view = memoryview(self.buffer)
        self.sent = 0
        self.received = 0

    def num_eps(self):
        return 1  # One endpoint number shared by IN and OUT.

    def desc_cfg(self, desc, itf_num, ep_num, strs):
        self.ep_out = ep_num
        self.ep_in = ep_num | 0x80
        desc.interface(itf_num, 2)
        desc.endpoint(self.ep_out, "bulk", 64, 0)
        desc.endpoint(self.ep_in, "bulk", 64, 0)

    def on_open(self):
        super().on_open()
        self._receive()

    def _receive(self):
        if self.is_open():
            self.submit_xfer(self.ep_out, self.buffer, self._received)

    def _received(self, ep, result, count):
        if not self.is_open():
            return
        if result != 0:
            self._receive()
            return
        self.sent = 0
        self.received = count
        self.submit_xfer(self.ep_in, self.view[:count], self._sent)

    def _sent(self, ep, result, count):
        if not self.is_open():
            return
        if result == 0:
            self.sent += count
        if self.sent < self.received:
            self.submit_xfer(self.ep_in, self.view[self.sent : self.received], self._sent)
        else:
            self._receive()

    def on_interface_control_xfer(self, stage, request):
        if request[0] == 0xC1 and request[1] == 1:
            return b"WinUSB example" if stage == 1 else True
        return False


vendor = VendorInterface()
winusb = WinUSB(vendor, vendor_code=0x20, guid="{12345678-1234-5678-9ABC-DEF012345678}")
usb.device.get().init(
    vendor,
    builtin_driver=True,
    device_class=0xEF,
    device_subclass=0x02,
    device_protocol=0x01,
    winusb=winusb,
)
