#!/usr/bin/env python3
"""读取尼康相机镜头信息（PTP over USB）——pyusb 版，可在 Windows/Linux 跑。

依赖：
    pip install pyusb
Windows 还需要把相机的 USB 驱动换成 WinUSB（用 Zadig 选 "Nikon ..." -> WinUSB）。
注意：换驱动后尼康官方软件可能不认相机，可回滚。

用法：
    python read_nikon_lens_ptp.py

会打印：Lens ID (0xD0E0)、Lens Sort (0xD0E1)、Lens Type (0xD0E2)、
焦距/光圈 (0x5008/0x5007)，以及所有支持的 Nikon 私有属性原始值。

如果 Windows 下 pyusb 报 "No backend"/"Access denied"：
  - 确认已装 libusb（pyusb 1.2+ 自带后端；或 pip install libusb-package）
  - 确认相机用 WinUSB 驱动
  - 换用 Linux/WSL + gphoto2 的 read_nikon_lens_ptp.sh
"""

import struct
import sys

try:
    import usb.core
    import usb.util
except ImportError:
    sys.exit("需要 pyusb: pip install pyusb")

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

    def open(self):
        dev = self.dev
        try:
            dev.set_configuration()
        except usb.core.USBError:
            pass
        cfg = dev.get_active_configuration()
        itf = None
        for i in cfg:
            if i.bInterfaceClass == PTP_CLASS:
                itf = i
                break
        if itf is None:
            raise RuntimeError("没有找到 PTP 接口（class 6）")
        self.itf = itf
        try:
            usb.util.claim_interface(dev, itf.bInterfaceNumber)
        except usb.core.USBError as e:
            raise RuntimeError("claim interface 失败（Windows 需要 WinUSB 驱动）: %s" % e)
        for ep in itf:
            attr = usb.util.endpoint_type(ep.bmAttributes)
            if attr != usb.util.ENDPOINT_TYPE_BULK:
                continue
            if usb.util.endpoint_direction(ep.bEndpointAddress) == usb.util.ENDPOINT_IN:
                self.ep_in = ep.bEndpointAddress
            else:
                self.ep_out = ep.bEndpointAddress
        if self.ep_in is None or self.ep_out is None:
            raise RuntimeError("没找到 bulk 端点")

    def _read_container(self, timeout=3000):
        data = self.dev.read(self.ep_in, 0x20000, timeout=timeout)
        if len(data) < 12:
            return None, b""
        ln, typ, code, tid = struct.unpack_from("<IHHI", data, 0)
        return (typ, code, tid), bytes(data[12:ln])

    def command(self, code, params=(), has_data=False):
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
            if typ == 2:          # 数据阶段
                data += payload
                continue
            if typ == 3:          # 响应
                return hdr[1], data   # (response code, data)
        return None, data

    def get_prop(self, prop):
        rcode, data = self.command(CMD_GET_DEVICE_PROP_VALUE, [prop])
        if rcode != 0x2001:  # OK
            return None
        return data

    def device_info_props(self):
        rcode, data = self.command(CMD_GET_DEVICE_INFO)
        if rcode != 0x2001 or not data:
            return []
        i = 0
        def u8():
            nonlocal i
            v = data[i]; i += 1; return v
        def u16():
            nonlocal i
            v = struct.unpack_from("<H", data, i)[0]; i += 2; return v
        def u32():
            nonlocal i
            v = struct.unpack_from("<I", data, i)[0]; i += 4; return v
        def s():
            nonlocal i
            n = u8()
            v = data[i:i + n * 2].decode("utf-16-le", "replace")
            i += n * 2
            return v.rstrip("\x00")
        try:
            u16()  # StandardVersion
            u32()  # VendorExtensionID
            u16()  # VendorExtensionVersion
            s()    # VendorExtensionDesc
            u16()  # FunctionalMode
            n = u32(); i += 4 * n   # OperationsSupported
            n = u32(); i += 4 * n   # EventsSupported
            n = u32(); i += 4 * n   # DevicePropertiesSupported
            n = u32(); i += 4 * n   # CaptureFormats
            n = u32(); i += 4 * n   # ImageFormats
            s(); s(); s(); s()      # Manufacturer/Model/DeviceVersion/Serial
        except Exception:
            return []
        return []

    def get_device_info(self):
        rcode, data = self.command(CMD_GET_DEVICE_INFO)
        if rcode != 0x2001 or not data:
            return None
        i = 0
        def u8():
            nonlocal i
            v = data[i]; i += 1; return v
        def u16():
            nonlocal i
            v = struct.unpack_from("<H", data, i)[0]; i += 2; return v
        def u32():
            nonlocal i
            v = struct.unpack_from("<I", data, i)[0]; i += 4; return v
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
            n = u32(); info["ops"] = [u32() for _ in range(n)]
            n = u32(); info["events"] = [u32() for _ in range(n)]
            n = u32(); info["props"] = [u32() for _ in range(n)]
            n = u32(); info["capture_formats"] = [u32() for _ in range(n)]
            n = u32(); info["image_formats"] = [u32() for _ in range(n)]
            info["manufacturer"] = s()
            info["model"] = s()
            info["device_version"] = s()
            info["serial"] = s()
        except Exception as e:
            info["parse_error"] = str(e)
        return info


def fmt(v):
    if not v:
        return "(空)"
    txt = "".join(chr(c) if 32 <= c < 127 else "." for c in v)
    ints = " ".join(str(x) for x in v[:8])
    return "hex=%s ascii=%s ints=[%s]" % (v.hex(), txt, ints)


def main():
    devs = list(usb.core.find(find_all=True, idVendor=NIKON_VID) or [])
    if not devs:
        sys.exit("没找到尼康 USB 设备（相机是否已连接并设为 PTP 模式？）")
    print("找到 %d 个尼康设备" % len(devs))
    for dev in devs:
        print("  %04x:%04x bus=%s addr=%s" % (dev.idVendor, dev.idProduct, dev.bus, dev.address))
    ptp = Ptp(devs[0])
    ptp.open()
    rcode, _ = ptp.command(CMD_OPEN_SESSION, [1])
    print("OpenSession -> 0x%04X" % (rcode or 0))
    info = ptp.get_device_info()
    if info:
        print("型号:", info.get("manufacturer"), info.get("model"),
              "固件:", info.get("device_version"), "序列号:", info.get("serial"))
        props = set(info.get("props") or [])
        print("支持的属性数:", len(props))
    else:
        props = set()

    named = {
        0xD0E0: "Lens ID",
        0xD0E1: "Lens Sort",
        0xD0E2: "Lens Type",
        0x5007: "FNumber",
        0x5008: "FocalLength",
    }
    print("\n== 关键镜头属性 ==")
    for p, name in named.items():
        v = ptp.get_prop(p)
        print("0x%04X %-10s %s" % (p, name, fmt(v) if v is not None else "(不支持/读失败)"))

    print("\n== 其它 Nikon 私有属性（0xD0C0-0xD0FF，能读则打印）==")
    for p in range(0xD0C0, 0xD100):
        if props and p not in props:
            continue
        v = ptp.get_prop(p)
        if v is not None:
            print("0x%04X %s" % (p, fmt(v)))

    ptp.command(CMD_CLOSE_SESSION)
    print("\n完成。把上面的输出发回即可。")


if __name__ == "__main__":
    main()
