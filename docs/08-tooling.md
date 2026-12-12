# 08 · 工具 · Tooling

## 中文

| 脚本 | 作用 | 典型用法 |
|---|---|---|
| `tools/nkld.py` | 容器解析 / CRC 校验 / 记录导出 | `python tools/nkld.py info NKLD0218.BIN` |
| `tools/nkld_repack.py` | 原地改字节并修复两个 CRC | `python tools/nkld_repack.py selftest NKLD0218.BIN` |
| `tools/nkld_add_lens.py` | 追加 4/6 条记录（早期原型） | `python tools/nkld_add_lens.py ... --donor 129` |
| `tools/nkld_lens_db.py` | **通用生成器**：build / inspect / donors | 见 [`05-build-your-own.md`](05-build-your-own.md) |
| `tools/lens_key.py` | 由 LensID/MCU/LensSort 算 k1/k2 并查记录 | `python tools/lens_key.py --lensid 0xF3 --mcu 0x84 --sort 1` |
| `tools/analyze_obfuscation.py` | 系数区 `M`/`~M` 统计 | `python tools/analyze_obfuscation.py out/records-2.018.csv` |
| `tools/recover_key.py` | 密钥低半恢复 + 解码 | `python tools/recover_key.py out/records-2.018.csv --out-prefix out/key-2.018` |
| `tools/nef_info.py` | NEF 镜头信息 / LensData 解密 | `python tools/nef_info.py shot.NEF` |
| `tools/nef_measure_distortion.py` | raw vs 机内 JPEG 的畸变测量 | `python tools/nef_measure_distortion.py a.NEF b.JPG` |
| `tools/read_nikon_lens_ptp.py` | PTP 读镜头属性（pyusb，需 WinUSB） | `python tools/read_nikon_lens_ptp.py` |
| `tools/read_nikon_lens_ptp.sh` | 同上（gphoto2，Linux/WSL） | `bash tools/read_nikon_lens_ptp.sh` |
| `tools/wpd/nikon_lens_wpd.cs` | **Windows 免驱** PTP 读取器（WPD/MTP 扩展） | 见文件头注释，`csc.exe` 编译 |
| `tools-ghidra/*.java` | Ghidra 脚本（导出反汇编/引用） | Ghidra headless |

所有 Python 脚本只用标准库，Python 3.8+ 即可。

## English

| script | purpose | typical usage |
|---|---|---|
| `tools/nkld.py` | parse container / verify CRCs / dump records | `python tools/nkld.py info NKLD0218.BIN` |
| `tools/nkld_repack.py` | patch bytes in place and repair both CRCs | `python tools/nkld_repack.py selftest NKLD0218.BIN` |
| `tools/nkld_add_lens.py` | append 4/6 records (early prototype) | `python tools/nkld_add_lens.py ... --donor 129` |
| `tools/nkld_lens_db.py` | **generic builder**: build / inspect / donors | see [`05-build-your-own.md`](05-build-your-own.md) |
| `tools/lens_key.py` | k1/k2 from LensID/MCU/LensSort + record lookup | `python tools/lens_key.py --lensid 0xF3 --mcu 0x84 --sort 1` |
| `tools/analyze_obfuscation.py` | `M`/`~M` statistics of the coefficient area | `python tools/analyze_obfuscation.py out/records-2.018.csv` |
| `tools/recover_key.py` | recover the key low half and decode | `python tools/recover_key.py out/records-2.018.csv --out-prefix out/key-2.018` |
| `tools/nef_info.py` | NEF lens info / LensData decryption | `python tools/nef_info.py shot.NEF` |
| `tools/nef_measure_distortion.py` | raw vs in-camera JPEG distortion | `python tools/nef_measure_distortion.py a.NEF b.JPG` |
| `tools/read_nikon_lens_ptp.py` | PTP lens props via pyusb (needs WinUSB) | `python tools/read_nikon_lens_ptp.py` |
| `tools/read_nikon_lens_ptp.sh` | same via gphoto2 (Linux/WSL) | `bash tools/read_nikon_lens_ptp.sh` |
| `tools/wpd/nikon_lens_wpd.cs` | **driver-free** Windows reader (WPD/MTP) | see the file header, compile with `csc.exe` |
| `tools-ghidra/*.java` | Ghidra scripts (dump ranges / refs) | Ghidra headless |

All Python tools are standard-library only (Python 3.8+).

## Windows 上的免驱读取器 · The driver-free Windows reader

## 中文

相机被 Windows 的 WPD/MTP 驱动占用时，`libusb`（pyusb/gphoto2）无法 claim 设备，
但可以用 WPD 的 MTP 扩展命令直接发 PTP `0x1015`：

```powershell
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /platform:x64 /out:nikon_lens_wpd.exe tools\wpd\nikon_lens_wpd.cs
.\nikon_lens_wpd.exe D750 D0E0,D0E1,D0E2,D0E3,D0E4,D0E5,D0E6,5007,5008
```

实现上有三个坑（都写在源码注释里）：x64 的 `PROPVARIANT` 必须声明 24 字节；
`WPD_COMMAND_MTP_EXT_READ_DATA` 需要输入缓冲区；`COMMON_HRESULT` 是 `VT_ERROR`。

## English

When Windows binds the camera to its WPD/MTP driver, libusb (pyusb/gphoto2) cannot
claim it, but WPD's MTP-extension commands can still send a raw PTP `0x1015`:

```powershell
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /platform:x64 /out:nikon_lens_wpd.exe tools\wpd\nikon_lens_wpd.cs
.\nikon_lens_wpd.exe D750 D0E0,D0E1,D0E2,D0E3,D0E4,D0E5,D0E6,5007,5008
```

Three implementation traps (documented in the source): the x64 `PROPVARIANT` must be
24 bytes, `WPD_COMMAND_MTP_EXT_READ_DATA` needs an input buffer, and
`WPD_COMMON_HRESULT` is `VT_ERROR`.
