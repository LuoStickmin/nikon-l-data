# 02 · 记录键 · Record keys

## 中文

相机在机身里用四个值去记录区里找"该用哪条记录"：

```
k1 = (0x10 | LensSort) << 8 | (LensIDNumber ^ 0x4E)
k2 = 0x6A00 | (MCUVersion ^ 0x65)
k3, k4 = 焦段档位（见下）
```

- `LensIDNumber`、`MCUVersion`：NEF 里 8 字节镜头 ID 的**第 0 字节**和**第 6 字节**
  （ExifTool 的 Nikon 表可直接查）；
- `LensSort`：只能从相机 PTP `0xD0E1` 读；
- 记录里存的是**掩码后**的值，按 `idx % 4` 的相位 XOR（见 [`03-coefficients.md`](03-coefficients.md)）。

### 三支镜头的实测（D750）

| 镜头 / lens | PTP 值 / PTP values | k1 / k2 | 命中记录 / record |
|---|---|---|---|
| AF-S DX 18-70 f/3.5-4.5G | ID 0x7F, Sort 1, Type 0x2B, 18–70 mm, f/3.5–4.5 | 0x1131 / 0x6AE1 | `idx 129` ✅ |
| AF Nikkor 50mm f/1.8D | ID 0x76, Sort 1, Type 0x21, 50 mm, f/1.8 | 0x1138 / 0x6A1F | `idx 116` ✅ |
| Tamron 17-50 f/2.8 (B005) | ID 0xF3, Sort 1, Type 0x0F, 17–50 mm, f/2.8 | 0x11BD / 0x6AE1 | 无 / none |

原始 PTP 抓包：[`evidence/18-70-ptp.txt`](evidence/18-70-ptp.txt)、
[`evidence/50mm-f18-ptp.txt`](evidence/50mm-f18-ptp.txt)、
[`evidence/b005-ptp.txt`](evidence/b005-ptp.txt)。

B005 的 8 字节 ID `F3 54 2B 50 24 24 84 0E` 与实测 `Lens ID 0xF3` 一致；它的 MCU 是
`0x84`，和 18-70 相同，所以两支镜头只差 k1 的一个字节（0xBD vs 0x31）。

### k3 / k4 是焦段档位

- 语料里 `k3` 只取 `F8 / F4 / F0 / EA / E0`，`k4` 只取 `90 / 91`；
- 只放 `F8/90` 一条记录时，只有 35 mm 与 50 mm 被校正，17 mm 毫无反应；
- 补齐十种组合后 17 mm 也校正（详见 [`04-hardware-validation.md`](04-hardware-validation.md)）。

### 自己算 / 查

```bash
python tools/lens_key.py --lensid 0xF3 --mcu 0x84 --sort 1
```

输出键值并到 `out/records-2.018.csv` 里找匹配记录。

### 证据

- `tools/lens_key.py`：键公式 + 记录查询；
- `out/lens-index-2.018.csv`：307 条记录反解出的 (lensid, mcu, k1, k2, k3, k4, 相位, 镜头名)；
- 固件侧如何构造这四个键：见 [`06-firmware-d750.md`](06-firmware-d750.md)。

## English

The body looks a record up with four values:

```
k1 = (0x10 | LensSort) << 8 | (LensIDNumber ^ 0x4E)
k2 = 0x6A00 | (MCUVersion ^ 0x65)
k3, k4 = focal-length slot (below)
```

`LensIDNumber` and `MCUVersion` are bytes 0 and 6 of the 8-byte MakerNote lens ID,
`LensSort` comes from PTP `0xD0E1`, and the stored record bytes are XOR-masked by
the record phase `idx % 4`.

### Three live lenses (D750)

| lens | PTP values | k1 / k2 | matching record |
|---|---|---|---|
| AF-S DX 18-70 f/3.5-4.5G | 0x7F / sort 1 / type 0x2B / 18–70 mm | 0x1131 / 0x6AE1 | `idx 129` ✅ |
| AF Nikkor 50mm f/1.8D | 0x76 / sort 1 / type 0x21 / 50 mm | 0x1138 / 0x6A1F | `idx 116` ✅ |
| Tamron 17-50 f/2.8 (B005) | 0xF3 / sort 1 / type 0x0F / 17–50 mm | 0x11BD / 0x6AE1 | none |

### k3 / k4 are focal slots

The corpus only uses `k3 ∈ {F8,F4,F0,EA,E0}` and `k4 ∈ {90,91}`. One `F8/90`
record corrected 35 mm and 50 mm but not 17 mm; all ten combinations correct the
wide end too.

### Evidence

- `tools/lens_key.py` — key arithmetic and record lookup;
- `out/lens-index-2.018.csv` — every record decoded into lensid/mcu/k1/k2/k3/k4/phase/name;
- firmware-side construction of the four keys: [`06-firmware-d750.md`](06-firmware-d750.md).
