# 05 · 给任意镜头做 L 数据 · Build lens data for any lens

## 中文

> 目标：让相机在装上某支副厂 CPU 镜头时也能做畸变校正。
> **键是精确的，系数是借来的**——得到的是"明显改善的近似校正"，不是原生精度。

### 准备

1. 官方 `NKLD0218.BIN`（尼康下载中心 → 失真控制数据；版权原因不入库）；
2. Python 3（脚本无第三方依赖）；
3. 相机 + 目标镜头。

### 第 1 步：读出镜头参数

| 参数 | 来源 |
|---|---|
| `LensIDNumber` | NEF 里 8 字节镜头 ID 的**第 0 字节**（ExifTool 可查） |
| `MCUVersion` | 同一 ID 的**第 6 字节** |
| `LensSort` | 相机 PTP `0xD0E1`（Windows 用 [`tools/wpd/nikon_lens_wpd.cs`](../tools/wpd/nikon_lens_wpd.cs)，Linux 用 `gphoto2`） |
| 焦距/光圈 | PTP `0xD0E3..0xD0E6`，用于挑 donor |

原始抓包示例见 [`evidence/`](evidence/)。

### 第 2 步：挑 donor

```bash
python tools/nkld_lens_db.py donors --index out/lens-index-2.018.csv --focal 17-50
```

`out/lens-index-2.018.csv` 里每条记录都列出：镜头名（ExifTool 解析，冲突时给多个候选）、
k1/k2/k3/k4、相位、记录号。**挑焦段与最大光圈最接近的**（例：17-50/2.8 → 17-55/2.8，`idx 128`）。

### 第 3 步：写 `lenses.json`

```json
{
  "lenses": [
    {
      "name": "Tamron SP AF 17-50mm f/2.8 XR Di II VC (B005)",
      "lensid": "0xF3", "mcu": "0x84", "sort": 1,
      "donor": 128, "slots": "all"
    }
  ]
}
```

`slots`：`all` = 10 条（全焦段，推荐）、`six` = 6 条、`one` = 1 条（只测通路）。

### 第 4 步：生成

```bash
python tools/nkld_lens_db.py build --base NKLD0218.BIN --lenses lenses.json --out NKLD0225.BIN
```

脚本自动：对齐相位（不够就插 `k1=k2=0` 的填充记录）、改版本号（默认 +1）、
重算两个 CRC、把每条新记录读回来校验。

### 第 5 步：刷入

SD 卡根目录放 `NKLD0225.BIN` → 相机 设置 → 固件版本 → 更新"失真控制数据"。
恢复官方：生成一个内容为官方原样的文件刷回即可（版本号无需更高）。
注意：相机连着 USB（MTP）时更新菜单可能不提示，先拔线或断电重开。

### 容量

| slots | 每条镜头 | 128 KB 上限下可加 |
|---|---|---|
| `all` | 10 真 + 28 填充 ≈ 4.9 KB | ~17 支 |
| `six` | 6 真 + 16 填充 ≈ 2.8 KB | ~30 支 |

相位掩码全部解出后可去掉填充（6 条 ≈ 0.8 KB → 一百多支）。

### 贡献条目

把你的镜头对象提 PR 到 `lenses.json`，附上：镜头全名、8 字节 LensID（自己拍的 NEF）、
`LensSort`（PTP 实测，注明机身）、donor 记录号与理由。

**只收参数与条目，不收成品 BIN**：任何 `NKLD*.BIN`、固件或官方数据的派生文件都不要提交，
仓库只发"配方"，生成留给使用者。细节见 [`../CONTRIBUTING.md`](../CONTRIBUTING.md)。

### 限制

1. 系数是借的，广角端可能有肉眼可见偏差；
2. 相位掩码未完全破解，因此有填充开销；
3. 版本号可升可降（尼康对 L 数据没有回退限制），工具默认 +1 只是为了区分构建；
4. 只影响机内 JPEG 的畸变校正，不动 RAW。

## English

> Goal: make the camera apply distortion correction for a third-party CPU lens.
> **The key is exact, the coefficients are borrowed** — an approximation, not native
> accuracy.

### Prerequisites

Official `NKLD0218.BIN` (Nikon download center, not redistributed), Python 3, the
camera and the lens.

### Step 1 — read the lens parameters

`LensIDNumber` and `MCUVersion` are bytes 0 and 6 of the 8-byte MakerNote lens ID
(ExifTool's Nikon table resolves names). `LensSort` comes from PTP `0xD0E1`; focal
range and max aperture from `0xD0E3..0xD0E6`.

### Step 2 — pick a donor

```
python tools/nkld_lens_db.py donors --index out/lens-index-2.018.csv --focal 17-50
```

Pick the closest focal range and aperture (17-50/2.8 → 17-55/2.8, `idx 128`).

### Step 3 — describe the lens in `lenses.json`

Same schema as above (`lensid`, `mcu`, `sort`, `donor`, `slots`).

### Step 4 — build

```
python tools/nkld_lens_db.py build --base NKLD0218.BIN --lenses lenses.json --out NKLD0225.BIN
```

The builder aligns phases (inserting `k1=k2=0` fillers), bumps the version, repairs
both CRCs and reads every new record back.

### Step 5 — install

Copy to the SD-card root and update the "distortion control data" from the camera
menu. To revert, flash a file containing only the official records — no version bump
is required. Note that the camera may hide the update entry while connected over USB
(MTP); unplug the cable or power-cycle first.

### Capacity

`all` ≈ 4.9 KB per lens (~17 lenses within the 128 KB container limit), `six`
≈ 2.8 KB (~30). Recovering all four phase masks would remove the fillers.

### Contributing

PR your entry to `lenses.json` with the full lens name, the 8-byte lens ID from your
own NEF, the measured `LensSort` (state the body), and the donor record + rationale.

**Entries and parameters only — no ready-to-flash BINs.** Any `NKLD*.BIN`, firmware or
file derived from official data will be rejected; the repository ships the recipe and
leaves generation to the user. See [`../CONTRIBUTING.md`](../CONTRIBUTING.md).

### Limits

Borrowed coefficients may deviate visibly at the wide end; phase masks are not fully
cracked; version numbers may go up or down (Nikon imposes no rollback restriction —
the +1 default only keeps builds distinguishable); only in-camera JPEG is affected.
