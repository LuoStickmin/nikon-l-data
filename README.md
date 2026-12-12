# Nikon L 数据（失真控制数据）研究 · Nikon L-Data (Distortion Control Data) Research

> 目标 / Goal：弄清尼康“失真控制数据”（`NKLD*.BIN`，相机里显示为 **L**）的容器格式、
> 镜头记录键与系数表，并据此给**副厂 CPU 镜头**补上记录。
> Understand the container, the per-lens record keys and the coefficient tables of
> Nikon's distortion-control data, so that third-party CPU lenses can be added.

**状态 / Status**：记录键已完全解出并在真机验证；系数表结构已定位但语义未破；
工具可让任何人自己生成镜头数据。 / Record keys are solved and validated on hardware;
the coefficient table is located but its semantics are not cracked yet; tooling lets
anyone build lens data themselves.

---

## 结论速览 · Findings at a glance

| 项目 / Item | 结论 / Result | 证据 / Evidence |
|---|---|---|
| 容器 / Container | 32 B 头 + N×128 B 记录 + 尾部（两个 CRC16） / 32 B header + N×128 B records + trailer with two CRC16s | [`01-container.md`](docs/01-container.md) |
| k1 | `(0x10 \| LensSort) << 8 \| (LensID ^ 0x4E)` | [`02-lens-keys.md`](docs/02-lens-keys.md) |
| k2 | `0x6A00 \| (MCU ^ 0x65)` | 同上 / same |
| k3 / k4 | **焦段档位**，`k3 ∈ {F8,F4,F0,EA,E0}`、`k4 ∈ {90,91}` / **focal-length slots** | [`04-hardware-validation.md`](docs/04-hardware-validation.md) |
| 系数区 / coefficients | 27×u32，按位置 XOR 混淆，且按 `idx % 4` 相位掩码 / 27 u32 values, XOR-obfuscated per position and phase-masked by `idx % 4` | [`03-coefficients.md`](docs/03-coefficients.md) |
| 真机验证 / HW validation | 改/加记录后相机确实按新键选记录并应用校正 / the camera selects and applies the added records | [`04-hardware-validation.md`](docs/04-hardware-validation.md) |
| 副厂适配 / third-party | B005 已可全焦段校正（系数借自 17-55）/ B005 corrects across the zoom range with a borrowed 17-55 body | [`05-build-your-own.md`](docs/05-build-your-own.md) |

## 仓库结构 · Repository map

```
README.md                     本页 / this page
lenses.json                   镜头条目表 / lens entries (edit this)
CONTRIBUTING.md               贡献指南（只收参数，不收成品 BIN）/ contribution policy
docs/README.md                文档索引 / documentation index
docs/01-container.md          容器格式 / container format
docs/02-lens-keys.md          记录键 / record keys
docs/03-coefficients.md       系数表与混淆 / coefficient table & obfuscation
docs/04-hardware-validation.md 刷机实测 / on-camera validation
docs/05-build-your-own.md     自己动手做 / build your own lens data
docs/06-firmware-d750.md      D750 固件侧 / firmware side
docs/07-version-history.md    九个版本 / nine releases
docs/08-tooling.md            工具说明 / tool reference
docs/09-annexes.md            附录（中文原始笔记）/ annexes
docs/10-legal.md              许可与法律声明 / license & legal notice
docs/evidence/                原始抓包与样例 / raw captures
tools/                        脚本 / scripts
out/                          数据表 / generated tables
```

## 快速开始 · Quick start

```bash
# 1. 从相机读出镜头参数（Windows 免驱）/ read the lens from the camera
#    见 docs/02-lens-keys.md / see docs/02-lens-keys.md
# 2. 在 lenses.json 里加一条 / add an entry to lenses.json
# 3. 生成 / build
python tools/nkld_lens_db.py build \
    --base NKLD0218.BIN --lenses lenses.json --out NKLD0225.BIN
```

`NKLD0218.BIN` 需自行从尼康下载中心获取（版权原因不入库）。
/ Download `NKLD0218.BIN` from Nikon yourself; it is not redistributed here.

## 已解决 / 未解决 · Solved / Open

- ✅ 容器、CRC、记录键（k1/k2/k3/k4）、记录追加、真机生效
  Container, CRCs, record keys, record insertion, on-camera effect.
- ⚠️ 27 个系数词的**语义**（是畸变多项式还是别的）与**密钥低半**未破
  Semantics of the 27 words and the low half of the XOR key are unknown.
- ⚠️ 系数只能从别的尼康镜头“借”，是该镜头的近似而非实测标定
  Coefficients are borrowed from a close Nikon lens — an approximation.

## 许可与声明 · License & notice

- 代码与文档 **MIT**；`out/lens-index-2.018.csv` 的镜头名列派生自 ExifTool（Artistic 2.0）。
  Code and docs are **MIT**; the lens-name column of `out/lens-index-2.018.csv` is
  derived from ExifTool (Artistic 2.0).
- 不包含任何尼康固件/升级包/数据文件。 / No Nikon firmware, update package or data file is included.
- 刷写镜头数据风险自负；与尼康无隶属关系。
  Writing lens data is at your own risk; no affiliation with Nikon.

详见 / See [`docs/10-legal.md`](docs/10-legal.md)、[`LICENSE`](LICENSE)、[`NOTICE.md`](NOTICE.md)。
