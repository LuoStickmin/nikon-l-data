# 06 · D750 固件侧 · The D750 firmware side

## 中文

固件：`b1010_115a.bin`（D750 主固件，装载基址 `0x90020000`，ARM Thumb-2）。
**文件偏移 = VA − `0x90020000`**；反汇编可用 capstone（`CS_ARCH_ARM / CS_MODE_THUMB`）。

### 查找函数 `0x9004D924`

- `r7` = lensinfo；`r6 = [r7+0x34]` = L 数据基址；
- 头部：`+0` 记录偏移（BE u16 = 0x20）、`+6` 记录数（BE u16）；
- 逐条比较四个键：`rec+2`(k1)、`rec+4`(k2)、`rec+7`(k3)、`rec+8`(k4)；
- 命中后（`0x9004DB00` 起）把记录搬进 0x84 字节运行时结构，最后
  `memcpy(0x101E70D8, 结构, 0x84)`。

### 记录 → 运行时结构

| 运行时 | 记录 | 说明 |
|---|---|---|
| `+0x00` | `+0..1` | tag |
| `+0x02` | `+2..3` | k1 |
| `+0x04` | `+4..5` | k2 |
| `+0x06/07/08` | `+6/+7/+8` | b6 / k3 / k4 |
| `+0x0C..0x0F` | `+0x0A..0x0D` 倒序 | wordA → LE u32 |
| `+0x10..0x13` | `+0x0E..0x11` 倒序 | wordB |
| `+0x14..0x15` | `+0x12..0x13` 倒序 | halfC |
| `+0x18+4k` | `+0x14+4k` 倒序 | 27 个系数词 → LE u32（`0x9004DB5C` 的循环） |

### 关于 `0x9004DC04`（重要保留）

早期笔记说它是"镜头系数的插值代码"，**这一判断被推翻了**：它的 5 个调用点
（`0x90160D9C` 等）都在栈上自己拼一个 7 字段描述符（2×u16 + 2 个表指针 +
起始/列数/步长），是一个**通用的双表双线性插值**助手；而 L 结构在 `+0x10/+0x14`
放的是 wordB/halfC 两个**数值**，不是指针。真正消费 27 个词的代码尚未定位
（直接搜 `0x101E70D8` 只有写侧两处引用，读侧应是基址+偏移）。

### 其它已确认的固件事实

- 版本检查只看主版本字节 == 2、长度 ≤ `0x20000`；
- D90 是 FR60，用 Ghidra + `desrdev/ghidra-fr60` 可干净反汇编（见附录 `ghidra-fr60.md`）；
- D750 是 Thumb-2，Ghidra 里需要先 `clearListing` 再置 `TMode=1`。

### 证据

- 附录：[`legacy/lens-matching.md`](legacy/lens-matching.md)（匹配逻辑逆向原始笔记）、
  [`legacy/d750-lens-runtime.md`](legacy/d750-lens-runtime.md)（本轮结构映射与插值结论）；
- 复现：`capstone` 直接读 `b1010_115a.bin`，偏移 = VA − `0x90020000`。

## English

Firmware: `b1010_115a.bin` (D750 main, base `0x90020000`, ARM Thumb-2).
**File offset = VA − `0x90020000`**; capstone with `CS_MODE_THUMB` disassembles it.

### Lookup `0x9004D924`

`r7` = lensinfo, `r6 = [r7+0x34]` = L-data base; the header gives the record offset
(`+0`), count (`+6`). Each record is compared on `rec+2` (k1), `rec+4` (k2),
`rec+7` (k3) and `rec+8` (k4). On a hit (from `0x9004DB00`) the record is copied
into a 0x84-byte runtime struct and `memcpy`'d to `0x101E70D8`.

### Record → runtime struct

See the table above: tag/k1/k2/b6/k3/k4 verbatim, wordA/wordB/halfC and the 27
words byte-reversed into little-endian u32 (loop at `0x9004DB5C`).

### A correction to the earlier note

`0x9004DC04` is **not** the lens-coefficient interpolator: all five call sites build
their own 7-field stack descriptor (two u16, two table pointers, start/cols/step),
i.e. it is a generic two-table bilinear helper. The lens struct stores values, not
pointers, at `+0x10/+0x14`. The real consumer of the 27 words is still unlocated
(a literal scan for `0x101E70D8` finds only the writer).

### Other confirmed facts

The loader only checks the major version byte (2) and a length ≤ `0x20000`.
The D90 is FR60 (Ghidra + `desrdev/ghidra-fr60` works); the D750 needs
`clearListing` + `TMode=1` before disassembly.

### Evidence

Annexes [`legacy/lens-matching.md`](legacy/lens-matching.md) and
[`legacy/d750-lens-runtime.md`](legacy/d750-lens-runtime.md).
