# 03 · 系数区 · The 27 coefficient words

## 中文

每条记录尾部有 **27 个 32 位词**（大端）。它们不是明文，而是**按位置 XOR 混淆 +
按记录相位掩码**后的数据。

### 明文是 16 位有符号数

- 对每个 `(相位, 词序号)`，存储值的高 16 位只有 2~4 种取值，且几乎总是成对的
  `M` 与 `~M`（如 `0x5D72`/`0xA28D`，和为 `0xFFFF`）；
- 说明明文是**符号扩展的 16 位值**，`密文 = 密钥 ^ sext16(明文)`；
- 用符号位对齐后，2.018 有 **98.36%（8153/8289）** 满足"低半为负 → 高半取 `~M`"，
  2.017 是 **98.33%（7991/8127）**。

### 密钥只恢复了一半

- 高 16 位密钥可由 `M` 直接读出；
- 低 16 位是用"同列随焦距平滑"的启发式搜出来的，**没有独立验证**，
  且每列存在 4 重等价（`v / ~v / v^0x8000 / ~v^0x8000`）——符号方向未定。
- 因此 `out/key-2.018-decoded.csv` 里的数值**幅值可信、符号待定**。

### 相位掩码

比较同一支镜头在不同版本里的记录体：

| 情况 | 结果 |
|---|---|
| 索引相位相同（18-70 在 2.005/2.013/2.015/2.018 都是 idx 129，phase 1） | 128 字节**逐字节完全一致** |
| 相位不同（2.009 里它在 idx 128，phase 0） | 每条 32 位词的 XOR **只由 `0x40`/`0xC0` 组成** |

也就是说系数区也参与了 `idx % 4` 的掩码，只是掩码模式比头部的 4 个常数更细
（逐词、逐字节不同）。**这就是为什么追加记录必须与其模板同相位**——
我们还没有绝对掩码，只能"复制同相位的体"。

### 尚未解决

1. 27 个词的**语义**：是畸变多项式？暗角表？还是别的？——"9 个焦距 × 3 系数"的
   假设被证伪：定焦 50/1.8D 的 27 个值彼此差异很大，不是"焦距采样"该有的样子；
2. 密钥低半与符号方向；
3. 因此目前只能借别的尼康镜头的系数体，无法为某支镜头**计算**系数。

### 证据

- `tools/analyze_obfuscation.py`：`M`/`~M` 统计；
- `tools/recover_key.py`：密钥低半恢复与解码（含 4 重歧义说明）；
- `out/key-2.018-keys.json`、`out/key-2.018-decoded.csv`：密钥与解码结果；
- 相位实验脚本与结论：见 [`04-hardware-validation.md`](04-hardware-validation.md) 与
  [`09-annexes.md`](09-annexes.md)（附录里的原始笔记）。

## English

Every record ends with **27 big-endian 32-bit words**. They are not plaintext:
each word is XOR-obfuscated per position and the area is phase-masked by `idx % 4`.

### The plaintext is 16-bit signed

For every `(phase, word)` the stored high half takes only 2–4 values, almost always
a pair `M` and `~M` (e.g. `0x5D72`/`0xA28D`), i.e. `stored = key ^ sext16(value)`.
With the sign bit aligned, 98.36 % (8153/8289) of 2.018 and 98.33 % (7991/8127) of
2.017 satisfy "negative low half ⇒ high half is `~M`".

### Only half the key is known

The high 16 bits come straight from `M`. The low 16 bits were recovered with a
smoothness heuristic, are **unverified**, and each column is ambiguous up to
`v / ~v / v^0x8000 / ~v^0x8000`. So `out/key-2.018-decoded.csv` is reliable in
magnitude but not in sign.

### Phase masking

| case | result |
|---|---|
| same index phase (18-70 at idx 129 in 2.005/2.013/2.015/2.018) | bodies are **byte-identical** |
| different phase (2.009 has it at idx 128, phase 0) | every 32-bit word differs only in bits 6–7 (`0x40`/`0xC0` XOR) |

Hence an appended record must reuse a body from the **same phase** as its slot —
absolute masks are still unknown, so we copy a same-phase body instead of re-masking.

### Open

1. What the 27 words mean (distortion polynomial? vignetting table?). The
   "9 focals × 3 coefficients" guess is dead: a 50 mm prime has 27 very different
   values, which a focal series would not.
2. The low half of the key and the sign direction.
3. Consequently coefficients must be borrowed from another Nikon lens, not computed.

### Evidence

- `tools/analyze_obfuscation.py` — the `M`/`~M` statistics;
- `tools/recover_key.py` — key recovery and decoding (documents the 4-fold ambiguity);
- `out/key-2.018-keys.json`, `out/key-2.018-decoded.csv`;
- annex notes in [`09-annexes.md`](09-annexes.md).
