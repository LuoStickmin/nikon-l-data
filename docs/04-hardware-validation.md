# 04 · 真机验证 · On-camera validation

## 中文

所有实验都在一台 D750 上通过 SD 卡官方升级流程完成（写的是镜头数据分区，不是主固件）。
实验期间每轮把容器版本号 +1（2.019 → 2.020 → … → 2.024）以便区分构建；后来确认
**尼康对版本回退没有限制**，低版本同样可以安装。另外相机连着 USB（MTP）时更新菜单
可能不提示，需要先拔线或断电重开。

### 实验一：键是否被采用（2.019）

把 18-70 那条记录（`idx 129`，phase 1）的 `k1` 从 `0x1131` 改成 B005 的 `0x11BD`
（只改 2 字节，相位掩码保持，CRC 重算），装 B005 拍摄：

- 17 mm 下开/关自动失真控制，边缘细线的弯曲程度**明显不同**；
- 结论：相机确实按 `k1/k2` 选记录，且接受改过的 L 数据。

### 实验二：一条记录够不够（2.023）

追加 6 条 B005 记录（模板 `F8/90 F4/90 F4/91 EA/90 E0/90 E0/91`），17/24/35/50 mm 各拍开/关：

| 焦段 | 竖线位移（ON−OFF，左/中/右） | 判断 |
|---|---|---|
| 17 mm | +2 / 0 / −3 px | 几乎不动 → 没匹配 |
| 35 mm | −19.0 / −0.5 / +11.5 px | 中心不动、两侧外扩 ✅ |
| 50 mm | −6.5 / −1.0 / +5.5 px | 同样外扩 ✅ |

### 实验三：补齐十个档位（2.024）

追加 `k3 ∈ {F8,F4,F0,EA,E0} × k4 ∈ {90,91}` 十条记录后：

| 焦段 | 竖线位移（ON−OFF） | 判断 |
|---|---|---|
| 17 mm | −5 / −1 / +9 px | 中心不动、两侧外扩 ✅ |
| 24 mm | −4 / −4 / +3 px（横线 −4/−2/+4） | 也是外扩，幅度小 ✅ |

**结论**：`k3/k4` 是焦段档位，五个 `k3` 值 × 两个 `k4` 覆盖了语料里出现过的全部组合。

### 测量方法与误差

- 目标：平板显示方格图（简单但**摩尔纹严重**，镜面反光会干扰线条检测）；
- 方法：同一机位拍开/关两张，提取网格线在扫描线上的位置，比较 ON−OFF；
- 误差：手持、屏幕摩尔纹会让个别线检测失败，所以表中只列能稳定对上的行/列；
- 更好的靶子：百叶窗、瓷砖墙或打印方格纸（哑光、铺满画面）。

### 复现

```bash
# 生成测试文件（需要官方 NKLD0218.BIN）
python tools/nkld_lens_db.py build --base NKLD0218.BIN --lenses lenses.json --out NKLD0225.BIN --version 0x0219
```

## English

All experiments ran on a D750 through the official SD-card update flow (lens-data
partition, not main firmware). Each round bumped the container version (2.019 → …
→ 2.024) simply to keep the builds distinguishable; it later turned out that **Nikon
imposes no rollback restriction** — a lower version installs fine. Note that the
camera may hide the update entry while connected over USB (MTP); unplug or power-cycle
first.

### Test 1 — is the key used at all (2.019)

Retargeting the 18-70 record (`idx 129`, phase 1) from `k1 = 0x1131` to B005's
`0x11BD` (2 bytes, phase mask preserved, CRCs repaired) and mounting the Tamron:
with auto distortion control on vs off the edge-line curvature changed visibly.
⇒ The camera selects records by `k1/k2` and accepts modified L data.

### Test 2 — is one record enough (2.023)

Six template slots added; shots at 17/24/35/50 mm:

| focal | vertical line shift (ON−OFF, left/centre/right) | verdict |
|---|---|---|
| 17 mm | +2 / 0 / −3 px | nothing |
| 35 mm | −19.0 / −0.5 / +11.5 px | centre fixed, edges outward ✅ |
| 50 mm | −6.5 / −1.0 / +5.5 px | same shape, smaller ✅ |

### Test 3 — all ten slots (2.024)

`k3 ∈ {F8,F4,F0,EA,E0} × k4 ∈ {90,91}`:

| focal | shift (ON−OFF) | verdict |
|---|---|---|
| 17 mm | −5 / −1 / +9 px | outward, centre fixed ✅ |
| 24 mm | −4 / −4 / +3 px (horizontal −4/−2/+4) | outward ✅ |

⇒ `k3/k4` are focal slots, and ten combinations cover every value seen in the corpus.

### Measurement caveats

The target was a tablet screen: strong moiré and specular reflections make some
line detections fail, so the table only lists rows/columns that matched reliably.
A matte target (venetian blinds, tiled wall, printed grid) is preferable.

### Reproduce

Build a test image with `tools/nkld_lens_db.py build ... --version 0x0219` from the
official `NKLD0218.BIN`, flash it, and compare on/off shots at the same framing.
