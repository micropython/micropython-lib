"""Echo a packet through the vendor interface of winusb_cdc.py using WinUsbPy.

Needs WinUsbPy: py -m pip install git+https://github.com/felHR85/WinUsbPy.git
Usage: py winusb_host_windows.py 0x1234 0x5678
"""

import sys
from ctypes import byref, c_ubyte, c_ulong, create_string_buffer

from winusbpy import WinUsbPy
from winusbpy.winusbutils import WinUsb_ReadPipe, WinUsb_WritePipe

vid, pid = (int(arg, 0) for arg in sys.argv[1:3])

# Windows lists any WinUSB device that has a GUID set, as winusb_cdc.py does.
api = WinUsbPy()
api.list_usb_devices(deviceinterface=True, present=True)
# WinUsbPy's find_device() cannot match a VID/PID; match it in the device path.
api.find_device = lambda name: "vid_%04x&pid_%04x" % (vid, pid) in api.device_paths[name].lower()
if not api.init_winusb_device(None, vid, pid):
    sys.exit("WinUSB device not found")

pipes = [api.query_pipe(i) for i in range(2)]
ep_in = next(p.pipe_id for p in pipes if p.pipe_id & 0x80)
ep_out = next(p.pipe_id for p in pipes if not p.pipe_id & 0x80)

# WinUsbPy's read() and write() fail with the current WinUSB handle, so call WinUSB directly.
winusb = api.api.exec_function_winusb
data = b"Hello WinUSB!"
count = c_ulong()
if not winusb(
    WinUsb_WritePipe,
    api.handle_winusb,
    c_ubyte(ep_out),
    data,
    c_ulong(len(data)),
    byref(count),
    None,
):
    sys.exit("write failed")
buf = create_string_buffer(64)
if not winusb(
    WinUsb_ReadPipe, api.handle_winusb, c_ubyte(ep_in), buf, c_ulong(64), byref(count), None
):
    sys.exit("read failed")
print(buf.raw[: count.value])
api.close_winusb_device()
