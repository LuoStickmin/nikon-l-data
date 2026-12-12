> **附录 / Annex** — 早期中文原始笔记，保留作证据链；当前结论见 [`../README.md`](../README.md)（01–09）。
> Early Chinese research note kept as an evidence trail; current docs are in [`../README.md`](../README.md).

# 自己给一支副厂镜头做 L 数据（失真控制数据）

> 目标：让相机在装上某支副厂 CPU 镜头时，也能按 Nikon 自己的镜头数据做畸变校正。
> 原理与所有实测依据见 [`read-lens-ptp.md`](read-lens-ptp.md) 与
> [`d750-lens-runtime.md`](d750-lens-runtime.md)。

## 先说清楚能到什么程度

- **键（k1/k2）是准的**：`LensIDNumber + LensSort + MCUVersion` → 相机一定能查到这条记录；
- **系数是借的**：我们从一支光学特性接近的尼康镜头（donor）复制 27 个系数词，
  所以校正"形状对、幅度近似"，不是 B005 级别的原生精度；
- **只写镜头数据分区**，不动主固件，刷回官方文件即可恢复。

## 需要准备什么

1. 官方 `NKLD0218.BIN`（尼康下载中心的"失真控制数据"，解包官方 exe 得到）。
   版权原因本仓库不分发，请自行从 Nikon 下载。
2. Python 3（仓库脚本无第三方依赖）。
3. 相机 + 想加的那支镜头。

## 第 1 步：读出镜头的参数

相机用 USB 连电脑，任选一种方式读 PTP 属性：

- **Windows（免驱，推荐）**：编译运行
  [`tools/wpd/nikon_lens_wpd.cs`](../../tools/wpd/nikon_lens_wpd.cs)，读 `0xD0E0`(Lens ID)、
  `0xD0E1`(Lens Sort)、`0xD0E3/E4`(min/max 焦距)、`0xD0E5/E6`(最大光圈)；
- **Linux / WSL**：`gphoto2` + [`read_nikon_lens_ptp.sh`](../../tools/read_nikon_lens_ptp.sh)；
- **Windows + WinUSB**：[`read_nikon_lens_ptp.py`](../../tools/read_nikon_lens_ptp.py)。

`LensIDNumber` 和 `MCUVersion` 来自 NEF 里的 8 字节镜头 ID（字节 0 和字节 6）。
拍一张 NEF 用 ExifTool 看 `LensID`，或把 8 字节 ID 对照 ExifTool 的 Nikon 表。
`LensSort` 只能从相机 PTP 读（`0xD0E1`），实测绝大多数镜头是 `1`。

## 第 2 步：挑一支"光学近亲"当 donor

```bash
python tools/nkld_lens_db.py donors --index out/lens-index-2.018.csv --focal 17-50
python tools/nkld_lens_db.py donors --index out/lens-index-2.018.csv --aperture f/2.8
```

`out/lens-index-2.018.csv` 是官方 2.018 里 307 条记录的索引：`idx` 是记录号，
`lens` 是 ExifTool 解出的镜头名（同名冲突的会列多个候选），`phase` 是它的相位。

选 donor 的经验：**焦段范围和最大光圈都接近**的优先（比如 17-50/2.8 选 17-55/2.8）。
donor 的相位决定了新记录会落在哪个位置，脚本会自动处理。

## 第 3 步：写进 lenses.json

```json
{
  "lenses": [
    {
      "name": "Tamron SP AF 17-50mm f/2.8 XR Di II VC (B005)",
      "lensid": "0xF3",
      "mcu": "0x84",
      "sort": 1,
      "donor": 128,
      "slots": "all",
      "notes": "8-byte ID F3 54 2B 50 24 24 84 0E"
    }
  ]
}
```

`slots`：

| 值 | 记录数 | 用途 |
|---|---|---|
| `all` | 10 | `k3 ∈ {F8,F4,F0,EA,E0}` × `k4 ∈ {90,91}`，全焦段覆盖（推荐） |
| `six` | 6 | 模板的 6 条（省空间，广角端可能缺档） |
| `one` | 1 | 只测通路用 |

## 第 4 步：生成

```bash
python tools/nkld_lens_db.py build \
    --base NKLD0218.BIN \
    --lenses lenses.json \
    --out NKLD0225.BIN
```

默认版本号 = 原版本 + 1（只是为了区分构建；尼康对回退没有限制，可用 `--version 0x0219` 指定）。
脚本会重算两个 CRC，并把每条新记录读回来校验；输出里会打印每支镜头的键。

## 第 5 步：刷入

1. 文件拷到 SD 卡根目录，名字保持 `NKLD0225.BIN`（`NKLD????.BIN` 模式）；
2. 相机 → 设置 → 固件版本 → 按提示更新"失真控制数据"；
3. 刷完装镜头，拍开/关对比。

恢复官方数据：用同样的方法把版本号改成比当前更高、内容保持官方原样即可
（见仓库 `b005-test/` 里的 `NKLD0220.BIN` 思路）。

## 容量上限

容器长度字段上限 `0x20000`（128 KB）。当前 2.018 是 39,588 字节，每支镜头：

- `slots: all` + 相位对齐填充 ≈ **38 条 × 128 B ≈ 4.9 KB** → 约能加 17 支；
- `slots: six` ≈ 22 条 ≈ 2.8 KB → 约 30 支。

（如果把四个相位的掩码全部解出来，填充记录可以删掉，一支只要 6 条 ≈ 0.8 KB。）

## 贡献回仓库

欢迎把你测好的条目提 PR 到 `lenses.json`，格式就是上面的对象。请一并写清楚：

- 镜头全名、8 字节 LensID（来源：自己拍的 NEF）；
- `LensSort`（来源：PTP `0xD0E1`，写明机身型号）；
- donor 记录号与理由（焦段/光圈为什么接近）。

## 已知限制

1. **系数是借的**，不是该镜头的实测标定；广角端偏差可能肉眼可见。
2. **相位掩码未完全破解**：新记录必须与其 donor 同相位，所以有填充记录的开销。
3. **`k3/k4` 是焦段档位**，十条组合覆盖了语料里出现过的所有取值；若某支镜头在
   中间焦段仍不校正，说明还有未出现的档位。
4. 版本号可升可降（尼康对 L 数据没有回退限制）；测试时递增只是为了便于区分。
