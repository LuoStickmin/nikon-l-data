# 01 · 容器格式 · Container format

## 中文

`NKLD*.BIN`（相机菜单里的 **L** / 失真控制数据）是一个简单的大端容器：

```
+----------------+  0x00
| 32 B header    |
+----------------+  0x20 = 记录区起点
| N × 128 B 记录 |  (v1 版本是 280 B/条)
+----------------+  end = 0x20 + N*128
| trailer        |  CRC + 魔数 + 稀疏条目 + 最终 CRC + 0xCD 填充
+----------------+
```

### 头部（32 B，全大端）

| 偏移 | 类型 | 含义 | 实测（2.018） |
|---|---|---|---|
| `+0x00` | u16 | 记录区偏移 | `0x0020` |
| `+0x04` | u16 | 版本（高字节=主，低字节=次） | `0x0212` = 2.018 |
| `+0x06` | u16 | 记录条数 | `307` |
| `+0x08` | u32 | 魔数 | `0x87C7CAAC` |
| `+0x0C` | u32 | 长度字段 A（= end − 0x1E） | `0x9982` |
| `+0x1E` | u16 | 长度字段 B（= end + 4） | `0x99A4` |

### 记录（128 B，v2）

```
+0x00 u16 tag      +0x02 u16 k1     +0x04 u16 k2     +0x06 u8 b6
+0x07 u8  k3       +0x08 u8 k4      +0x09 u8 (未用)
+0x0A u32 wordA    +0x0E u32 wordB  +0x12 u16 halfC
+0x14 27 × u32 系数
```

键的语义见 [`02-lens-keys.md`](02-lens-keys.md)；系数区见 [`03-coefficients.md`](03-coefficients.md)。

### 尾部（trailer）

| 偏移 | 类型 | 含义 |
|---|---|---|
| `+0x00` | u16 | 数据 CRC16（覆盖 头部+记录区） |
| `+0x04` | u32 | 魔数 `0xF8E7C8A6` |
| `+0x0C` | u32 | len1：最终 CRC 相对 trailer 起点的偏移 |
| `+0x10` | u16 | 条目数 m |
| `+0x14` | u16 | 条目大小（`0x34` = 52 B） |
| `+0x18` | m×52 B | 条目（按世代追加，2.017 的 3 条在 2.018 里逐字节保留） |
| `+len1` | u16 | 最终 CRC16 |
| 之后 | — | `0xCD` 填充（有条目时 24 B，无条目时 0） |

### CRC16

- 多项式 `0x1021`、初值 `0`、无最终异或（= CRC-16/CCITT，`binascii.crc_hqx(data, 0)`）；
- 满足 `crc16(A ‖ crc16(A)) == 0`，所以**最终 CRC 实际只校验尾部**：

  实测：把记录区加长 768 B、改 6 条记录后，数据 CRC 从 `5920` 变成 `5D52`，
  而最终 CRC 仍是 `EAD2`；只改尾部条目时再变。见 [`04-hardware-validation.md`](04-hardware-validation.md)。

### 证据

- `tools/nkld.py` 的 `parse()` 是这套字段的参考实现；
- `out/NKLD0218.info.txt` 是 2.018 的解析输出（条数、CRC 实测值）；
- 九个版本的长度/条数对照见 [`07-version-history.md`](07-version-history.md)。

## English

`NKLD*.BIN` (the camera menu's **L** / distortion-control data) is a simple
big-endian container:

```
32 B header | N × 128 B records (v1 used 280 B) | trailer
```

### Header (32 B, big-endian)

| Offset | Type | Meaning | 2.018 value |
|---|---|---|---|
| `+0x00` | u16 | record offset | `0x0020` |
| `+0x04` | u16 | version (major << 8 \| minor) | `0x0212` = 2.018 |
| `+0x06` | u16 | record count | `307` |
| `+0x08` | u32 | magic | `0x87C7CAAC` |
| `+0x0C` | u32 | length A (= end − 0x1E) | `0x9982` |
| `+0x1E` | u16 | length B (= end + 4) | `0x99A4` |

### Record (128 B, v2)

```
+0x00 u16 tag   +0x02 u16 k1   +0x04 u16 k2   +0x06 u8 b6   +0x07 u8 k3
+0x08 u8 k4     +0x09 u8 pad   +0x0A u32 wordA +0x0E u32 wordB +0x12 u16 halfC
+0x14 27 × u32 coefficients
```

### Trailer

| Offset | Type | Meaning |
|---|---|---|
| `+0x00` | u16 | data CRC16 over header + records |
| `+0x04` | u32 | magic `0xF8E7C8A6` |
| `+0x0C` | u32 | len1: offset of the final CRC from the trailer start |
| `+0x10` | u16 | entry count m |
| `+0x14` | u16 | entry size (`0x34` = 52 B) |
| `+0x18` | m × 52 B | entries, appended per generation |
| `+len1` | u16 | final CRC16 |
| after | | `0xCD` fill (24 B when entries exist, 0 otherwise) |

### CRCs

CRC-16/CCITT (poly `0x1021`, init 0, no final XOR). Because
`crc16(A ‖ crc16(A)) == 0`, the final CRC effectively covers only the trailer:
appending 768 bytes of records changed the data CRC (`5920` → `5D52`) while the
final CRC stayed `EAD2`.

### Evidence

- `tools/nkld.py:parse()` is the reference implementation;
- `out/NKLD0218.info.txt` is the parse output for 2.018;
- the nine-release size/count table is in [`07-version-history.md`](07-version-history.md).
