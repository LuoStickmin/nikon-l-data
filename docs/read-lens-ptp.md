# 从相机实时读取镜头信息（PTP）

目的：把相机对当前镜头报告的 `Lens ID / Lens Sort / Lens Type / 焦距 / 光圈` 读出来，
和 L 数据记录里的 `k1/k2` 对照——重点是解开 `k1` 高字节和 `k2` 低字节。

## 方法 A：Linux / WSL + gphoto2（推荐）

```bash
sudo apt install gphoto2

# WSL 需要先把 USB 挂进来（Windows 管理员 PowerShell）：
#   winget install usbipd
#   usbipd list
#   usbipd attach --wsl --busid <相机的 busid>

gphoto2 --auto-detect
bash tools/read_nikon_lens_ptp.sh > lens-ptp.txt
```

脚本会打印相机摘要、所有镜头/焦距相关配置，并在装了 `ptpcam` 时直接读
`0xD0E0`（Lens ID）、`0xD0E1`（Lens Sort）、`0xD0E2`（Lens Type）。

## 方法 B：Windows 原生 + pyusb

1. `pip install pyusb`
2. 用 [Zadig](https://zadig.akeo.ie/) 把相机的 USB 驱动换成 **WinUSB**
   （注意：换驱动后尼康官方软件可能不认相机，可以回滚）；
3. 运行：

```powershell
python tools/read_nikon_lens_ptp.py
```

脚本会读 `0xD0E0/0xD0E1/0xD0E2`、`0x5007 FNumber`、`0x5008 FocalLength`，
并把所有能读的 Nikon 私有属性（0xD0C0–0xD0FF）原始值打印出来。

## 这些属性对应什么

- `0xD0E0` **Lens ID**：镜头 ID（我们记录里 `k1` 低字节 = 它 ^ 0x4E）；
- `0xD0E1` **Lens Sort**、`0xD0E2` **Lens Type**：很可能就是 `k1` 高字节 / `k2` 的来源；
- `0x5008` 焦距、`0x5007` 光圈：用于确认当前焦距位置；
- 还有 Nikon 的 Min/Max Focal Length、Max Aperture at Min/Max Focal
  （libgphoto2 有对应属性），脚本会把 0xD0xx 段里能读的都打出来。

## 需要你做的

相机 + 任意一支镜头（最好就是 B005，或已知尼康镜头如 18-70）连上，跑上面任一方法，
把完整输出发回来。我们对照：

- `Lens ID` 是否等于 `k1 低字节 ^ 0x4E`；
- `Lens Sort/Type` 是否等于 `k1 高字节 / k2` 的某个掩码；
- 若是，我们就能对任意镜头（含 B005）算出记录键，完成适配。
