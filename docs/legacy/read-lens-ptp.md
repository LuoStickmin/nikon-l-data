> **附录 / Annex** — 早期中文原始笔记，保留作证据链；当前结论见 [`../README.md`](../README.md)（01–09）。
> Early Chinese research note kept as an evidence trail; current docs are in [`../README.md`](../README.md).

# Reading live lens info from a Nikon camera over PTP

Goal: read what the camera reports for the mounted lens — `Lens ID`, `Lens Sort`,
`Lens Type`, focal length, f-number — and correlate it with the `k1`/`k2` fields
of the L-data records. In particular this should help decode the `k1` high byte
and the `k2` low byte.

## Option A: Linux / WSL + gphoto2

```bash
sudo apt install gphoto2

# WSL: attach the USB device first (Windows admin PowerShell):
#   winget install usbipd
#   usbipd list
#   usbipd attach --wsl --busid <camera busid>

gphoto2 --auto-detect
bash tools/read_nikon_lens_ptp.sh > lens-ptp.txt
```

The script prints the camera summary, every lens/focal related config entry, and —
if `ptpcam` is installed — reads `0xD0E0` (Lens ID), `0xD0E1` (Lens Sort) and
`0xD0E2` (Lens Type) directly.

## Option B: native Windows + pyusb (needs a driver swap)

1. `pip install pyusb libusb-package`
2. Bind the camera to the **WinUSB** driver with [Zadig](https://zadig.akeo.ie/)
   (select the "Nikon ..." device -> WinUSB). Nikon's own software / Windows
   Explorer stop seeing the camera afterwards; the change is reversible.
3. Run:

```powershell
python tools/read_nikon_lens_ptp.py
```

## Option C: native Windows, stock driver, **no changes** (recommended on Windows)

Tested on Windows 10 22H2 with a D750 that Windows had bound to its own WPD/MTP
driver. `libusb` enumerates the device but `claim_interface` fails with
`Access denied` (the WPD driver owns it), so Option B needs an admin driver swap.
Instead, talk to the camera through the WPD API and its MTP-extension commands:
the driver forwards a raw MTP/PTP opcode (`0x1015 GetDevicePropValue`) and we read
the payload back.

Build (nothing to install — .NET Framework ships `csc.exe`):

```powershell
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /platform:x64 /out:nikon_lens_wpd.exe tools\wpd\nikon_lens_wpd.cs
.\nikon_lens_wpd.exe D750 D0E0,D0E1,D0E2,D0E3,D0E4,D0E5,D0E6,5007,5008
```

Output (D750 + AF-S DX 18-70, `out/lens-ptp-d750-18-70.txt`):

```
0xD0E0: len=2  hex=7F 00            Lens ID            = 0x7F
0xD0E1: len=1  hex=01               Lens Sort          = 1
0xD0E2: len=1  hex=2B               Lens Type          = 0x2B
0xD0E3: len=4  hex=08 07 00 00      Min focal length   = 1800 -> 18 mm
0xD0E4: len=4  hex=58 1B 00 00      Max focal length   = 7000 -> 70 mm
0xD0E5: len=2  hex=5E 01            f/ at min focal    = 350  -> f/3.5
0xD0E6: len=2  hex=C2 01            f/ at max focal    = 450  -> f/4.5
0x5007: len=2  hex=5E 01            current f-number   = f/3.5
0x5008: len=4  hex=08 07 00 00      current focal      = 18 mm
```

Property names follow libgphoto2 (`camlibs/ptp2/ptp.c`, `PTP_DPC_NIKON_*`).

### Implementation notes (things that silently fail)

* `PROPVARIANT` must be declared 24 bytes on x64 (`[StructLayout(LayoutKind.Explicit, Size = 24)]`),
  otherwise the native 24-byte write overflows the marshalled struct and every
  `IPortableDeviceValues::GetAt/GetValue` starts returning `0x80070490`.
* `WPD_COMMAND_MTP_EXT_READ_DATA` needs `WPD_PROPERTY_MTP_EXT_TRANSFER_DATA` as an
  **input** buffer (`VT_VECTOR|VT_UI1`, via `SetBufferValue`). Omitting it gives
  `0x80070490` from the driver.
* `WPD_PROPERTY_COMMON_HRESULT` is `VT_ERROR`: use `GetErrorValue`, not
  `GetUnsignedIntegerValue`.
* If the tool dies between `EXECUTE_COMMAND_WITH_DATA_TO_READ` and `END_DATA_TRANSFER`,
  the camera stays stuck in the data phase and answers `0x8007001F` for ~1 minute.
  Just retry after a short wait (the tool retries once per property).
* `0xD0E7+` and the `0xD0F0` block are `0x200A` (PTP *DevicePropNotSupported*) on the
  D750; lens properties really end at `0xD0E6`.
* The camera needs to be in its normal shooting mode, not "mass storage"; the USB
  menu item on the D750 is "MTP/PTP", which is what this path uses.

## What these properties mean

- `0xD0E0` **Lens ID**: the lens ID byte (our record `k1` low byte = it ^ 0x4E);
- `0xD0E1` **Lens Sort**, `0xD0E2` **Lens Type**: the source of the `k1` high byte
  (see below);
- `0xD0E3`/`0xD0E4` min/max focal, `0xD0E5`/`0xD0E6` max aperture at min/max focal:
  a cheap fingerprint of the mounted lens (18–70 mm f/3.5–4.5 = AF-S DX 18-70);
- `0x5007` f-number, `0x5008` focal length: confirm the current focal position.

## Result: the k1/k2 record key

Three lenses captured live; the two Nikon ones each hit a unique record after
phase-mask decoding, the Tamron one (as expected) hits nothing:

| lens | PTP values | computed key | record |
|---|---|---|---|
| AF-S DX 18-70 f/3.5-4.5G | ID 0x7F, Sort 1, Type 0x2B, 18–70 mm, f/3.5–4.5 | k1=0x1131, k2=0x6AE1 | `idx=129` k3=0xF8 k4=0x90 |
| AF Nikkor 50mm f/1.8D | ID 0x76, Sort 1, Type 0x21, 50 mm, f/1.8 | k1=0x1138, k2=0x6A1F | `idx=116` k3=0xF8 k4=0x90 |
| Tamron 17-50 f/2.8 (B005) | ID 0xF3, Sort 1, Type 0x0F, 17–50 mm, f/2.8 | k1=0x11BD, k2=0x6AE1 | **none** |

```
k1 = (0x10 | LensSort) << 8 | (LensIDNumber ^ 0x4E)
k2 = 0x6A00 | (MCUVersion ^ 0x65)
```

`LensIDNumber` and `MCUVersion` are bytes 0 and 6 of the 8-byte MakerNote LensID
(`7F 40 2D 5C 2C 34 84 xx` for the 18-70, `76 … 7A` for the 50/1.8D,
`F3 54 2B 50 24 24 84 0E` for the B005), so they come from a NEF; `LensSort` is PTP
`0xD0E1`. `tools/lens_key.py` does the arithmetic and the record lookup.

The B005 case is the payoff: live `Lens ID 0xF3` matches ExifTool's B005 entry, and
its MCU (0x84) is the same as the 18-70's, so it shares `k2 = 0x6AE1` — only `k1`
differs (`0x11BD` vs `0x1131`). No record in 2.018 has `k1 = 0x11BD`, which is
exactly why the body has no distortion data for it.

The `k1` high byte is the remaining piece: every record in 2.018 has `k1_hi` in
`0x10..0x15`, i.e. `0x10 | n` for `n = 0..5`, and `n` tracks the L-data block the
lens belongs to (0x11 pre-2013, 0x10 2013–14, 0x13 2014–15, 0x12 2016–17,
0x14/0x15 2018). All three live lenses report `LensSort = 1` and land on `0x11`;
a lens reporting a different `LensSort` (AF-P / E-era) would confirm the mapping
outright.

## Hardware validation (2026-12-12, D750 + B005)

把 18-70 记录（idx 129）的 k1 从 `0x1131` 改成 `0x11BD`（B005 的 LensID），版本号写 2.019，
用 SD 卡官方升级流程刷入。装 B005、17mm、自动失真控制 开/关 各拍一张：边缘直线的弯曲
程度明显改变。由此确认：

- 相机确实按 `k1/k2` 选记录，公式在真机上成立；
- 改过的 L 数据被接受并生效；
- 该版本里 18-70 记录失效（键被改掉），刷回官方数据即恢复。

对比 2.009 与 2.018 中同一镜头的记录体：索引相位相同的记录逐字节一致，相位不同的只在
每个字节的第 6/7 位上不同（XOR 只有 `0x40`/`0xC0`），说明**系数区也按 `idx % 4` 做了
相位掩码**——追加记录时必须让新记录的相位与模板记录一致。

### k3/k4 are focal-length slots (measured 2026-12-12)

Adding one record with the template's first slot (k3=0xF8, k4=0x90) made the
correction appear at 35 mm and 50 mm (grid lines move outward: -19.0/-0.5/+6.5/
+11.5 px at 35 mm, -6.5/-1.0/+5.5 px at 50 mm) but not at 17 mm (+2/+3/+2/0/-3 px,
i.e. nothing).  The corpus only ever uses `k3` in {F8, F4, F0, EA, E0}; the first
test had no F0 and only two `k4=0x91` slots.

With all ten combinations (`F8/F4/F0/EA/E0` x `same` `k4 in {0x90,0x91}`) the wide
end corrects too: at 17 mm the three vertical grid lines move -5 / -1 / +9 px
(ON-OFF), centre unchanged, i.e. the barrel correction finally reaches the corners.

So a lens entry is not "one record": the body queries a different `k3` per focal
position, and the full set of five `k3` values (times the two `k4` flags) is what
covers the whole zoom range.  Note the coefficient body is identical in all of our
records (cloned from the 17-55), so the *amount* of correction still comes from the
donor, not from B005.

### Capacity note

Each appended record must sit at a phase matching its donor body (see below), so
in practice a lens currently costs 10 real records + 28 filler records = 38 x 128 B
= 4.9 KB.  With the 128 KB container limit that allows roughly 17 more lenses from
the current 44 KB file.  Recovering all four phase masks would remove the fillers
(6 records per lens, ~110 lenses).
