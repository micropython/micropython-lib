"""Composite CDC and WinUSB vendor interface that echoes bulk data.

Needs firmware with USBDevice.config(desc_bos=..., vendor_control=...) support.
Change the GUID and VID/PID for a real product. Run on the board with
"import winusb_cdc", then run winusb_host_windows.py on the host.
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
        winusb.interface_number = itf_num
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


# Interface GUID that Windows uses to name this device. Generate a unique one
# per product; {DEE824EF-729B-4A0E-9C14-B7117D33A817} fails to bind.
winusb = WinUSB(vendor_code=0x20, guid="{12345678-1234-5678-9ABC-DEF012345678}", composite=True)
vendor = VendorInterface()
usb.device.get().init(
    vendor,
    builtin_driver=True,
    device_class=0xEF,
    device_subclass=0x02,
    device_protocol=0x01,
    desc_bos=winusb.desc_bos(),
    device_control_xfer=winusb.control_xfer,
)
