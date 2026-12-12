# 文档索引 · Documentation index

每个主题一份文档，**前半中文、后半 English**。附录（`legacy/`）是早期中文原始笔记，
保留作为证据链，不再更新。
Each topic is one document with **Chinese first, English second**. The `legacy/`
folder keeps the original Chinese research notes as an evidence trail; it is frozen.

| 文档 / Doc | 中文 | English |
|---|---|---|
| [01-container.md](01-container.md) | 容器格式：头、记录、尾部、CRC16 | container: header, records, trailer, CRCs |
| [02-lens-keys.md](02-lens-keys.md) | 记录键 k1/k2/k3/k4 的推导与实测 | how k1/k2/k3/k4 are derived and measured |
| [03-coefficients.md](03-coefficients.md) | 27 个系数词：布局、混淆、相位掩码 | the 27 words: layout, obfuscation, phase masks |
| [04-hardware-validation.md](04-hardware-validation.md) | 刷机实验与图像测量 | flashing experiments and image measurements |
| [05-build-your-own.md](05-build-your-own.md) | 给任意镜头生成数据的完整流程 | end-to-end guide for any lens |
| [06-firmware-d750.md](06-firmware-d750.md) | D750 固件如何消费这些记录 | how the D750 consumes the records |
| [07-version-history.md](07-version-history.md) | 1.006 → 2.018 九个版本 | nine releases from 1.006 to 2.018 |
| [08-tooling.md](08-tooling.md) | 每个脚本的作用与用法 | what every script does |
| [09-annexes.md](09-annexes.md) | 附录清单（中文原始笔记） | annex list (original Chinese notes) |
| [10-legal.md](10-legal.md) | 开源许可、第三方署名、法律声明 | license, attribution, legal notice |

## 证据目录 · Evidence folder

| 文件 / File | 内容 / Content |
|---|---|
| [evidence/18-70-ptp.txt](evidence/18-70-ptp.txt) | D750 + 18-70 的 PTP 原始输出 |
| [evidence/50mm-f18-ptp.txt](evidence/50mm-f18-ptp.txt) | D750 + 50/1.8D 的 PTP 原始输出 |
| [evidence/b005-ptp.txt](evidence/b005-ptp.txt) | D750 + B005 的 PTP 原始输出 |
| [`../out/lens-index-2.018.csv`](../out/lens-index-2.018.csv) | 307 条记录 → 镜头名/键值/相位 |
| [`../out/records-2.018.csv`](../out/records-2.018.csv) | 307×37 原始记录字段 |
| [`../out/key-2.018-keys.json`](../out/key-2.018-keys.json) | 恢复出的 108 个 u16 密钥（含歧义说明） |
| [`../out/key-2.018-decoded.csv`](../out/key-2.018-decoded.csv) | 解码后的 307×27 系数 |

## 约定 · Conventions

- 地址：文件偏移 = VA − `0x90020000`（D750 主固件装载基址）。
  File offset = VA − `0x90020000` (D750 main firmware load base).
- 字节序：容器与记录都是大端；运行时结构是小端。
  Container and records are big-endian; the runtime struct is little-endian.
- 相位：记录 `idx % 4`，影响系数区的掩码。
  Phase is `idx % 4` and affects the coefficient masking.
