#!/usr/bin/env python3
"""Read Nikon lens information over PTP (USB) using pyusb.

Works on Windows and Linux.

Requirements:
    pip install pyusb
On Windows the camera must be bound to WinUSB (use Zadig and select the
"Nikon ..." device -> WinUSB). Note that Nikon's own software may stop
recognizing the camera afterwards; the driver change is reversible.

Usage:
    python read_nikon_lens_ptp.py

Prints Lens ID (0xD0E0), Lens Sort (0xD0E1), Lens Type (0xD0E2),
focal length / f-number (0x5008 / 0x5007), and the raw values of every
Nikon private property (0xD0C0-0xD0FF) that can be read.

Troubleshooting on Windows ("No backend" / "Access denied"):
  - install libusb (pyusb 1.2+ ships a backend; or pip install libusb-package)
  - make sure the camera uses the WinUSB driver
  - alternatively use Linux/WSL with gphoto2: read_nikon_lens_ptp.sh
"""

import struct
import sys

try:
    import usb.core
    import usb.util
except ImportError:
    sys.exit("pyusb is required: pip install pyusb")

NIKON_VID = 0x04B0
PTP_CLASS = 6

CMD_GET_DEVICE_INFO = 0x1001
CMD_OPEN_SESSION = 0x1002
CMD_CLOSE_SESSION = 0x1003
CMD_GET_DEVICE_PROP_VALUE = 0x1015


class Ptp:
    def __init__(self, dev):
        self.dev = dev
        self.tid = 0
        self.ep_in = None
        self.ep_out = None
        self.itf = None

    def open(self):
        dev = self.dev
        try:
            dev.set_configuration()
        except usb.core.USBError:
            pass
        cfg = dev.get_active_configuration()
        for i in cfg:
            if i.bInterfaceClass == PTP_CLASS:
                self.itf = i
                break
        if self.itf is None:
            raise RuntimeError("no PTP interface (class 6) found")
        try:
            usb.util.claim_interface(dev, self.itf.bInterfaceNumber)
        except usb.core.USBError as e:
            raise RuntimeError(
                "claim interface failed (on Windows the camera needs the WinUSB driver): %s" % e
            )
        for ep in self.itf:
            if usb.util.endpoint_type(ep.bmAttributes) != usb.util.ENDPOINT_TYPE_BULK:
                continue
            if usb.util.endpoint_direction(ep.bEndpointAddress) == usb.util.ENDPOINT_IN:
                self.ep_in = ep.bEndpointAddress
            else:
                self.ep_out = ep.bEndpointAddress
        if self.ep_in is None or self.ep_out is None:
            raise RuntimeError("no bulk endpoints found")

    def _read_container(self, timeout=3000):
        data = self.dev.read(self.ep_in, 0x20000, timeout=timeout)
        if len(data) < 12:
            return None, b""
        ln, typ, code, tid = struct.unpack_from("<IHHI", data, 0)
        return (typ, code, tid), bytes(data[12:ln])

    def command(self, code, params=()):
        self.tid += 1
        body = b"".join(struct.pack("<I", p) for p in params)
        pkt = struct.pack("<IHHI", 12 + len(body), 1, code, self.tid) + body
        self.dev.write(self.ep_out, pkt, timeout=3000)
        data = b""
        for _ in range(4):
            hdr, payload = self._read_container()
            if hdr is None:
                break
            typ = hdr[0]
            if typ == 2:            # data phase
                data += payload
                continue
            if typ == 3:            # response
                return hdr[1], data
        return None, data

    def get_prop(self, prop):
        rcode, data = self.command(CMD_GET_DEVICE_PROP_VALUE, [prop])
        if rcode != 0x2001:         # OK
            return None
        return data

    def get_device_info(self):
        rcode, data = self.command(CMD_GET_DEVICE_INFO)
        if rcode != 0x2001 or not data:
            return None
        i = 0

        def u8():
            nonlocal i
            v = data[i]
            i += 1
            return v

        def u16():
            nonlocal i
            v = struct.unpack_from("<H", data, i)[0]
            i += 2
            return v

        def u32():
            nonlocal i
            v = struct.unpack_from("<I", data, i)[0]
            i += 4
            return v

        def s():
            nonlocal i
            n = u8()
            v = data[i:i + n * 2].decode("utf-16-le", "replace")
            i += n * 2
            return v.rstrip("\x00")

        info = {}
        try:
            info["std_version"] = u16()
            info["vendor_ext_id"] = u32()
            info["vendor_ext_ver"] = u16()
            info["vendor_ext_desc"] = s()
            u16()  # FunctionalMode
            n = u32()
            info["ops"] = [u32() for _ in range(n)]
            n = u32()
            info["events"] = [u32() for _ in range(n)]
            n = u32()
            info["props"] = [u32() for _ in range(n)]
            n = u32()
            info["capture_formats"] = [u32() for _ in range(n)]
            n = u32()
            info["image_formats"] = [u32() for _ in range(n)]
            info["manufacturer"] = s()
            info["model"] = s()
            info["device_version"] = s()
            info["serial"] = s()
        except Exception as e:
            info["parse_error"] = str(e)
        return info


def fmt(v):
    if not v:
        return "(empty)"
    txt = "".join(chr(c) if 32 <= c < 127 else "." for c in v)
    ints = " ".join(str(x) for x in v[:8])
    return "hex=%s ascii=%s ints=[%s]" % (v.hex(), txt, ints)


def main():
    devs = list(usb.core.find(find_all=True, idVendor=NIKON_VID) or [])
    if not devs:
        sys.exit("no Nikon USB device found (is the camera connected in PTP mode?)")
    print("found %d Nikon device(s)" % len(devs))
    for dev in devs:
        print("  %04x:%04x bus=%s addr=%s" % (dev.idVendor, dev.idProduct, dev.bus, dev.address))
    ptp = Ptp(devs[0])
    ptp.open()
    rcode, _ = ptp.command(CMD_OPEN_SESSION, [1])
    print("OpenSession -> 0x%04X" % (rcode or 0))
    info = ptp.get_device_info()
    if info:
        print("model:", info.get("manufacturer"), info.get("model"),
              "firmware:", info.get("device_version"), "serial:", info.get("serial"))
        props = set(info.get("props") or [])
        print("supported properties:", len(props))
    else:
        props = set()

    named = {
        0xD0E0: "Lens ID",
        0xD0E1: "Lens Sort",
        0xD0E2: "Lens Type",
        0x5007: "FNumber",
        0x5008: "FocalLength",
    }
    print("\n== key lens properties ==")
    for p, name in named.items():
        v = ptp.get_prop(p)
        print("0x%04X %-10s %s" % (p, name, fmt(v) if v is not None else "(unsupported / read failed)"))

    print("\n== other Nikon private properties (0xD0C0-0xD0FF) ==")
    for p in range(0xD0C0, 0xD100):
        if props and p not in props:
            continue
        v = ptp.get_prop(p)
        if v is not None:
            print("0x%04X %s" % (p, fmt(v)))

    ptp.command(CMD_CLOSE_SESSION)
    print("\ndone. Send the output above back.")


if __name__ == "__main__":
    main()
