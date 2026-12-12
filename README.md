# 尼康 L 固件（失真控制数据 / “镜头校准文件”）研究笔记

日期：2026-12-10　范围：**只读静态分析**（升级数据、机身固件、NEF 样例）+ 相机 PTP 读取脚本。
没有向任何相机写入，也没有生成可刷写的固件。

## 0. 结论速览

- 下载页的“镜头校准文件”= 尼康 **Distortion Control Data**（中文“失真控制数据”），
  当前 **2.018**，解包为 **`NKLD0218.BIN`**（39,588 字节）。
- 官方版本共 9 个：**1.006 → 1.009 → 2.005 → 2.009 → 2.013 → 2.015 → 2.016 → 2.017 → 2.018**
  （更早的 1.001–1.005 无公开记录）。
- 容器：32 字节大端头 + `N` 条记录（v2 = 128 B：20 B 头 + 27 个 32 位词；v1 = 280 B）+ 尾部。
- 记录区按 `index % 4` 做 **4 相位 XOR 掩码**（k1 `[0,0xC0C0,0x8080,0x4040]`、
  k2 `[0,0x40C0,0x8080,0xC040]`、b6/k3/k4 `[0,0xC0,0x80,0x40]`）。
- 记录键：
  - `+2` 低字节 = **LensIDNumber ^ 0x4E**（五版覆盖率 99%+）；
  - `+4` = **0x6A00 | (MCUVersion ^ 0x65)**（294/306，MCU 可唯一确定 227 条记录对应的镜头）；
  - `+2` 高字节 = **0x10 | LensSort**（相机 PTP `0xD0E1` 实测锚点：18-70 报 LensSort=1 → k1=0x1131；
    全文件取值恰为 0x10..0x15）；`+7/+8`（k3/k4）仍未解。
- 一个完整镜头条目 = **6 条记录**（k3 = F8, F4, F4@91, EA, E0, E0@91）。
- 版本增量已拆清：2.015 = 105/1.4E + AF-P 70-300；2.016 = 10-20 + 28/1.4E；
  2.017 = 180-400 及 TC；2.018 = 120-300/2.8E。
- 系数区仍有 **4 重符号歧义**；v1（1.006/1.009，280 字节记录）混淆算法未解。
- D750 匹配逻辑已逆向（lookup `0x9004D924`、lensinfo 在 `ctx+0x2C5C`）；D90 已用 FR60 反汇编。
- 重打包原型可改字节并修好两个 CRC16；容器无签名。

## 1. 对象与样本

| 版本 | 文件 | 大小 | 记录数 | 记录大小 | 尾部条目 |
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

样本放在 `.local-samples/`（gitignore，不进仓库）。

## 2. 容器格式（大端）

- 头（32 B）：`+0=0x0020`（记录偏移）、`+4=版本`（u16）、`+6=记录数`（u16）、
  `+8=魔数 0x87C7CAAC`、`+0x0C/+0x1A=长度字段`；v1 的 `+2` 是文件总大小。
- 记录：v2 = 128 B（20 B 头 + 27 个 32 位大端词）；v1 = 280 B（32 B 头 + 62 个词）。
- 尾部：`+0` CRC16、`+4` 魔数 `0xF8E7C8A6`、`+0x0C` 长度、`+0x10` 条目数（u16）、
  `+0x14` 条目大小 `0x34`、若干 52 B 条目、结尾 CRC16，最后用 `0xCD` 填充
  （2.016 是 `0xBAADF00D`）。
- CRC16/CCITT：poly `0x1021`、init 0；`crc16(A || crc16(A)) == 0`。

## 3. 记录格式与 6 条模板

128 B 记录头：

```
+0  tag(2B)  +2 k1(u16)  +4 k2(u16)  +6 b6  +7 k3  +8 k4
+0xA wordA(u32)  +0xE wordB(u32)  +0x12 halfC(u16)  +0x14.. 27 个词
```

- 完整镜头条目 = 6 条记录：`k3 = F8, F4, F4(k4=91), EA, E0, E0(k4=91)`；
- 同一镜头的 6 条记录共享 k1/k2/b6，只是 k3/k4 和系数不同。

## 4. 记录键（已解部分）

- **k1 低字节** = Nikon LensIDNumber ^ 0x4E（ExifTool 8 字节 ID 的第 1 字节）；
- **k2** = 0x6A00 | (MCUVersion ^ 0x65)（8 字节 ID 的第 7 字节）；
- 用 MCU 反查 + ID 低字节，可唯一确定 227/306 条记录对应的具体镜头；
- **k1 高字节 = 0x10 | LensSort**（相机侧 PTP `0xD0E1`）：D750 实测三支镜头
  （18-70：ID 0x7F/Sort 1 → `k1=0x1131` 命中 idx=129；50/1.8D：ID 0x76/Sort 1 →
  `k1=0x1138` 命中 idx=116；B005：ID 0xF3/Sort 1 → `k1=0x11BD` 无记录）；
  全文件 k1 高字节只取 `0x10..0x15`，即 `0x10 | n`（n=0..5），与 L 数据分块/年代吻合
  （0x11 为 2013 前、0x10 为 2013–14、0x13 为 2014–15、0x12 为 2016–17、0x14/0x15 为 2018）；
  三支实测镜头 Sort 都是 1，仍需一支 `LensSort != 1` 的镜头（AF-P / E 型）做反向确认；
- **B005（Tamron 17-50/2.8）完整 key** = `k1 0x11BD / k2 0x6AE1`（MCU 0x84 与 18-70 相同，
  只差 LensID 字节），2.018 里 0 条匹配 —— 第三方镜头适配只剩“系数/标定”这一环；
- `k3/k4` 的语义（F8/F4/EA/E0、90/91）仍待解。

## 5. 系数区的 4 重符号歧义

- 27 个词的高 16 位随低 16 位符号在 `M`/`~M` 间翻转（98%+）；
- 用“同列随焦距平滑”恢复出 4 相位 × 27 词的密钥，但每列有 4 种等价表示
  （`v / ~v / v^0x8000 / ~v^0x8000`），符号方向未定；
- 解码结果在 `out/key-2.018-decoded.csv`（幅值可信、符号待定）。

## 6. 版本演化（9 版）

- 2.005→2.009：+21 条（列表各处插入 + 尾部）；2.009→2.013：+24 条（1 插入 + 23 尾部）；
- 2.013→2.015：+11 条（`12EC/12ED/12EA×8/12EB`）——官方 105/1.4E + AF-P 70-300；
- 2.015→2.016：删 2 条重复、+3 条（`12E6/12E5/12E2`）——官方 10-20 + 28/1.4E；
- 2.016→2.017：+18 条（`15E7/15E4/15E3` 各 6 条）——官方 180-400 及 TC；
- 2.017→2.018：+6 条（`14EF`×6）——官方 120-300/2.8E。

## 7. 机身固件侧

- **D750（ARM Thumb-2）**：查找函数 `0x9004D924`，用 `rec+2/+4/+7/+8` 与运行时
  lensinfo 的 `0x11/0x22/0x1b/0x23/0x27` 比较；lensinfo 在 `ctx+0x2C5C`，
  填充函数 `0x900C6C72`；命中后 `0x9004DB40` 按字节倒序搬运记录。
  记录 → 0x84 字节运行时结构的完整映射、以及 `0x9004DC04` 的二维插值语义，
  见 `docs/d750-lens-runtime.md`（含 capstone 反汇编口径：偏移 = VA - `0x90020000`）。
- **D90（FR60）**：Ghidra 12.2 + `desrdev/ghidra-fr60` 已能干净反汇编；`0x1ACF48`
  是 L 数据头校验（魔数/版本/长度）；`D90_0101.bin` 只是 Firmware A。
  详见 `docs/ghidra-fr60.md`、`docs/lens-matching.md`。

## 8. NEF 与 PTP

- NEF 的 MakerNote LensData（tag 0x0098）可解密出 8 字节 LensID（`tools/nef_info.py`）；
  已用于确认 18-55 VR、18-70、B005、18-200 等镜头身份；
- `tools/nef_measure_distortion.py` 做 raw vs 机内 JPEG 的畸变测量（55mm 信号弱、18mm 可用）；
- `tools/read_nikon_lens_ptp.sh` / `.py` 从相机实时读 `0xD0E0 Lens ID`、`0xD0E1 Lens Sort`、
  `0xD0E2 Lens Type`、焦距/光圈，用于解 k1 高字节；
- **Windows 免驱方案（实测可用）**：相机被 Windows WPD/MTP 驱动占用时，pyusb 无法 claim，
  但可以用 WPD 的 MTP 扩展命令直接发 PTP `0x1015`。见 `tools/wpd/nikon_lens_wpd.cs`、
  `docs/read-lens-ptp.md` 的 Option C；D750 + 18-70 的实测输出在
  `out/lens-ptp-d750-18-70.txt`（Lens ID 0x7F / Sort 1 / Type 0x2B / 18-70mm f/3.5-4.5）。

## 9. 重打包

```powershell
python tools\nkld_repack.py patch NKLD0218.BIN out.bin --record 0 --offset 0x14 --hex DEADBEEF
python tools\nkld_repack.py patch-raw NKLD0218.BIN out2.bin --offset 0x99BB --hex 00
python tools\nkld_repack.py selftest NKLD0218.BIN
```

改记录只需修数据 CRC；改尾部条目要修最终 CRC。注意 `patch` 改的是密文，
要让系数变成想要的值，得先确定 XOR 密钥的符号方向。

### 9.1 给第三方镜头插入记录（原型）

记录区没有空位，但尾部是按偏移定位的，所以可以在记录区末尾**追加**记录、把记录数
`+6` 与三个长度字段一起改掉，再重算两个 CRC：

```powershell
python tools\nkld_add_lens.py NKLD0218.BIN out\NKLD0218-b005.bin --lensid 0xF3 --mcu 0x84 --sort 1 --donor 129
```

`--donor` 选一条同族镜头记录作为模板，工具只重写 tag/k1/k2/b6/k3/k4（按相位掩码），
wordA/wordB/halfC 和 27 个系数词仍沿用 donor —— 这样得到的是**结构合法**的容器
（记录数 307→313、两个 CRC 全部通过、六条记录的键回读一致），用来验证键算术与
CRC/重定位路径；**光学系数仍需要 B005 的实测标定**，不能拿 donor 的系数当真。
B005 的键是 `k1=0x11BD / k2=0x6AE1`（`LensID 0xF3`、`MCU 0x84`、`Sort 1`）。

## 10. 尚未解决

1. **B005 的光学系数**：键已解（`0x11BD/0x6AE1`），但 27 个系数词需要 B005 在
   17/24/35/50mm 各光圈的实测标定，才能填进 `nkld_add_lens.py` 生成的记录；
2. **k1 高字节的反向锚点**：三支实测镜头（18-70 / 50-1.8D / B005）`LensSort` 均为 1、
   `k1_hi` 均为 0x11，需一支 `LensSort != 1` 的镜头（AF-P / E 型）确认 `0x10 | LensSort`；
3. **k3/k4 语义**（F8/F4/EA/E0、90/91）；
4. **系数符号方向**（4 重歧义）；
5. **v1 格式**（1.006/1.009，280 B 记录）的混淆算法；
6. **尾部 52 B 条目**的作用；
7. **flash 布局**：卡上文件是否原样写入、写前 CRC 校验调用点。

## 11. 复现

```powershell
python tools\nkld.py info   .local-samples\NKLD0218.BIN
python tools\nkld.py verify .local-samples\NKLD0218.BIN
python tools\nkld.py csv    .local-samples\NKLD0218.BIN out\records-2.018.csv
python tools\analyze_obfuscation.py out\records-2.018.csv
python tools\recover_key.py out\records-2.018.csv --out-prefix out\key-2.018
python tools\nkld_repack.py selftest .local-samples\NKLD0218.BIN
```

## 12. 仓库内容

```
README.md                     本文
tools/nkld.py                 容器解析 / CRC 校验 / 记录导出
tools/nkld_repack.py          改字节 + 修复两个 CRC16
tools/analyze_obfuscation.py  系数区符号扩展/密钥统计
tools/recover_key.py          密钥低半恢复 + 解码
tools/nef_info.py             NEF 镜头信息 / LensData 解密
tools/nef_measure_distortion.py  raw vs 机内 JPEG 的畸变测量
tools/read_nikon_lens_ptp.sh  PTP 读镜头属性（gphoto2，Linux/WSL）
tools/read_nikon_lens_ptp.py  PTP 读镜头属性（pyusb，需 WinUSB）
tools/wpd/nikon_lens_wpd.cs   PTP 读镜头属性（Windows WPD/MTP，免驱，csc 编译）
tools/lens_key.py             由 LensID/MCU/LensSort 算 k1/k2 并查记录
tools/nkld_add_lens.py        给任意镜头追加 4/6 条记录并重算 CRC（原型）
tools/nkld_lens_db.py         由 lenses.json 批量生成镜头数据（通用、可自行编译）
lenses.json                   镜头条目表：LensID / MCU / LensSort / donor / slots
out/records-2.018.csv         2.018 原始记录字段（307×37）
out/key-2.018-keys.json       恢复出的密钥（108×u16，含 4 重歧义说明）
out/key-2.018-decoded.csv     解码后的 307×27 系数
out/NKLD0218.info.txt         容器摘要 + CRC 校验输出
out/lens-ptp-d750-18-70.txt   D750 + 18-70 实测 PTP 输出（0xD0E0..0xD0E6/0x5007/0x5008）
out/lens-ptp-d750-50mm-f18.txt  D750 + AF 50mm f/1.8D 实测输出
out/lens-ptp-d750-b005.txt    D750 + Tamron B005（17-50/2.8）实测输出
out/lens-index-2.018.csv      307 条记录 → 镜头名/键值/相位的索引表（挑 donor 用）
docs/leads.md                 D90→D780 通用带来的新切口与探测结果
docs/ghidra-fr60.md           Ghidra 12.2 + FR60 环境与 D90 Firmware A 初读
docs/lens-matching.md         D750 L 数据匹配逻辑逆向（lookup/掩码/记录搬运）
docs/l-2017-vs-2018.md        2.017 vs 2.018 对比与新增镜头
docs/l-2013-2017-2018.md      九版 L 数据演化、v1 格式、k1/k2 记录键
docs/nef-d5200-18-55.md       D5200 + 18-55 样片分析
docs/nef-d750-18-70.md        D750 + 18-70 样片分析
docs/read-lens-ptp.md         PTP 读取相机镜头信息的方法
docs/d750-lens-runtime.md     D750 记录 → 运行时结构映射与插值函数语义
docs/make-your-own-lens-data.md  自己给一支副厂镜头做 L 数据的完整流程
.local-samples/               本地样本（.gitignore，不进入仓库）
```

## 13. 边界

- 只分析尼康公开发布的升级数据文件；没有破解任何加密算法，也没有生成可被相机接受的修改文件。
- 固件样本不随仓库分发；仓库中的数值/结论来自本地静态分析，可复现。
