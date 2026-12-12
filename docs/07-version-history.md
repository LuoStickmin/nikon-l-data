# 07 · 版本演化 · Version history

## 中文

尼康共发布过 9 个公开版本（更早的 1.001–1.005 无公开记录）：

| 版本 | 文件 | 大小 (B) | 记录数 | 记录大小 | 尾部条目 |
|---|---|---|---|---|---|
| 1.006 | NKLD01006.BIN | 56,594 | 202 | 280 | 0 |
| 1.009 | NKLD01009.BIN | 59,954 | 214 | 280 | 0 |
| 2.005 | NKLD02005.BIN | 28,962 | 226 | 128 | 0 |
| 2.009 | NKLD02009.BIN | 31,652 | 247 | 128 | 0 |
| 2.013 | NKLD0213.BIN | 34,748 | 271 | 128 | 0 |
| 2.015 | NKLD0215.BIN | 36,208 | 282 | 128 | 1 |
| 2.016 | NKLD0216.BIN | 36,360 | 283 | 128 | 1 |
| 2.017 | NKLD0217.BIN | 38,768 | 301 | 128 | 3 |
| 2.018 | NKLD0218.BIN | 39,588 | 307 | 128 | 4 |

**两代格式**：v1（1.006/1.009）是 280 B/条、32 B 头 + 62 个词；v2（2.005 起）是
128 B/条、20 B 头 + 27 个词。v1 的混淆算法未解。

**增量**：

- 2.005 → 2.009：+21 条（各处插入 + 尾部）；
- 2.009 → 2.013：+24 条（1 条插入 + 23 条尾部）；
- 2.013 → 2.015：+11 条 —— 官方对应 105/1.4E 与 AF-P 70-300；
- 2.015 → 2.016：删 2 条重复、+3 条 —— 10-20 与 28/1.4E；
- 2.016 → 2.017：+18 条 —— 180-400 与增距镜组合；
- 2.017 → 2.018：+6 条 —— 120-300/2.8E。

**尾部条目按世代追加**：2.017 的 3 条 52 B 条目在 2.018 里逐字节原样保留，2.018 只多第 4 条。

**更早版本里的同一支镜头**：18-70 记录在 2.005 是 `idx 121`、2.009 是 `idx 128`
（相位 0）、2.013 起是 `idx 129`（相位 1）——这正是相位掩码实验的数据来源。

### 证据

- 附录：[`legacy/l-2013-2017-2018.md`](legacy/l-2013-2017-2018.md)（九版逐条对比）、
  [`legacy/l-2017-vs-2018.md`](legacy/l-2017-vs-2018.md)（2.017 vs 2.018）；
- `tools/nkld.py info` 可直接打印任一版本的头/尾字段。

## English

Nine public releases exist (1.001–1.005 were never published):

| version | records | record size | trailer entries |
|---|---|---|---|
| 1.006 | 202 | 280 | 0 |
| 1.009 | 214 | 280 | 0 |
| 2.005 | 226 | 128 | 0 |
| 2.009 | 247 | 128 | 0 |
| 2.013 | 271 | 128 | 0 |
| 2.015 | 282 | 128 | 1 |
| 2.016 | 283 | 128 | 1 |
| 2.017 | 301 | 128 | 3 |
| 2.018 | 307 | 128 | 4 |

Two record formats: v1 (1.006/1.009) is 280 B with 62 words; v2 (2.005 onward) is
128 B with 27 words. The v1 obfuscation is unsolved.

Deltas: 2.005→2.009 +21, 2.009→2.013 +24 (1 inserted + 23 appended),
2.013→2.015 +11 (105/1.4E and AF-P 70-300), 2.015→2.016 −2 duplicates +3
(10-20 and 28/1.4E), 2.016→2.017 +18 (180-400 and converters), 2.017→2.018 +6
(120-300/2.8E).

Trailer entries are appended per generation: the three 52 B entries of 2.017 are
byte-identical in 2.018, which only adds a fourth.

The same 18-70 record moves between releases (idx 121 in 2.005, idx 128 in 2.009,
idx 129 from 2.013) — that is what made the phase-mask experiment possible.

### Evidence

[`legacy/l-2013-2017-2018.md`](legacy/l-2013-2017-2018.md),
[`legacy/l-2017-vs-2018.md`](legacy/l-2017-vs-2018.md), and `tools/nkld.py info`.
