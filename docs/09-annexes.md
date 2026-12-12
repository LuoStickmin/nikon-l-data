# 09 · 附录 · Annexes

## 中文

`legacy/` 里是早期研究阶段的中文原始笔记，**保留原样作为证据链**，不再随新结论更新；
其中的判断若与 `docs/01..08` 冲突，以新文档为准（新文档会写明"哪条被推翻"）。

| 文件 | 内容 |
|---|---|
| [`legacy/lens-matching.md`](legacy/lens-matching.md) | D750 记录匹配逻辑逆向：lookup `0x9004D924`、lensinfo 字段、记录搬运 |
| [`legacy/d750-lens-runtime.md`](legacy/d750-lens-runtime.md) | 记录 → 0x84 运行时结构映射、`0x9004DC04` 通用插值器的结论与保留 |
| [`legacy/read-lens-ptp.md`](legacy/read-lens-ptp.md) | PTP 读取镜头属性的三种方案与实现坑（WPD/MTP 细节） |
| [`legacy/make-your-own-lens-data.md`](legacy/make-your-own-lens-data.md) | 生成器使用说明的早期版本（已被 `05-build-your-own.md` 取代） |
| [`legacy/l-2013-2017-2018.md`](legacy/l-2013-2017-2018.md) | 九版 L 数据逐条对比、v1 格式、k1/k2 早期推导 |
| [`legacy/l-2017-vs-2018.md`](legacy/l-2017-vs-2018.md) | 2.017 vs 2.018 的增量与新增镜头 |
| [`legacy/leads.md`](legacy/leads.md) | D90→D780 通用性带来的切口与探测结果 |
| [`legacy/ghidra-fr60.md`](legacy/ghidra-fr60.md) | Ghidra 12.2 + FR60 环境搭建与 D90 Firmware A 初读 |
| [`legacy/nef-d750-18-70.md`](legacy/nef-d750-18-70.md) | D750 + 18-70 样片分析（8 字节 LensID 来源） |
| [`legacy/nef-d5200-18-55.md`](legacy/nef-d5200-18-55.md) | D5200 + 18-55 样片分析 |

## English

`legacy/` holds the original Chinese research notes from the early phases. They are
kept verbatim as an evidence trail and are **frozen**; where they disagree with
`01..08`, the new documents win (and state which earlier claim was overturned).

| file | content |
|---|---|
| `lens-matching.md` | D750 record-matching RE: lookup `0x9004D924`, lensinfo fields, record copy |
| `d750-lens-runtime.md` | record → 0x84 runtime struct, the `0x9004DC04` caveat |
| `read-lens-ptp.md` | three ways to read lens props over PTP, WPD/MTP pitfalls |
| `make-your-own-lens-data.md` | early version of the builder guide (superseded by `05`) |
| `l-2013-2017-2018.md` | nine-release record comparison, v1 format, early k1/k2 derivation |
| `l-2017-vs-2018.md` | 2.017 vs 2.018 delta and new lenses |
| `leads.md` | D90→D780 commonality and follow-up ideas |
| `ghidra-fr60.md` | Ghidra 12.2 + FR60 setup and the first D90 read |
| `nef-d750-18-70.md` | D750 + 18-70 sample analysis (source of the 8-byte lens ID) |
| `nef-d5200-18-55.md` | D5200 + 18-55 sample analysis |
