# 10 · 开源与法律声明 · License & legal notice

## 中文

### 许可范围

| 内容 | 许可 |
|---|---|
| 代码（`tools/`、`tools-ghidra/`）与文档（`README.md`、`docs/`） | **MIT**，见 [`LICENSE`](../LICENSE) |
| `out/lens-index-2.018.csv` 的 `lens` 列（镜头名） | 派生自 ExifTool，按 **Perl Artistic License 2.0** 分发 |
| `out/` 下其余分析产物（字段表、密钥、解码系数） | MIT（本项目自测结果） |
| 尼康固件、升级包、`NKLD*.BIN` | **不包含**，需自行从尼康下载中心获取 |

### 第三方组件

| 组件 | 用途 | 许可 |
|---|---|---|
| [ExifTool](https://exiftool.org/) | 8 字节镜头 ID → 镜头名称对照 | Perl Artistic License 2.0（或 GPL） |
| [lensfun](https://lensfun.github.io/) | 仅作参考曲线比较，**未复制其数据** | 数据库为 CC BY-SA 3.0 |
| Windows WPD / MTP | `tools/wpd/nikon_lens_wpd.cs` 调用的系统 API | 操作系统组件 |

`out/lens-index-2.018.csv` 是"记录 → 镜头身份"的派生表；若你再分发该文件，请保留
ExifTool 的署名与其许可条款。

### 目的与边界

- 本项目是**互操作性研究**：让合法持有的相机能对官方数据未覆盖的镜头做畸变校正；
- **没有破解任何加密或授权机制**：分析的容器没有签名，只有两个校验用 CRC；
- 仓库**不包含**任何尼康固件、升级包或解包数据；
- 刷写镜头数据会修改相机存储，**风险由使用者承担**；请先备份/保留官方文件；
- 请自行确认所在司法辖区的法律要求（例如美国 DMCA §1201、欧盟 2009/24/EC、
  日本著作权法第 30 条之 4 等）。作者不对合规性作任何陈述。

### 商标

“Nikon”“NIKKOR”及相关标识归尼康公司所有。本项目与尼康公司无隶属、赞助或背书关系，
也未获得其授权。

### 免责

软件按“现状”提供，不附带任何明示或默示担保。因使用本仓库内容（包括刷写相机）造成的
任何直接或间接损失，作者不承担责任。详见 [`LICENSE`](../LICENSE) 的 MIT 条款。

### 贡献

欢迎 PR。提交即表示你同意以 MIT 许可贡献代码与文档；若提交的是数据库条目或派生表，
请注明数据来源与其许可。

### 联系与下架

若你认为本仓库的某部分侵犯了你的权利，请通过仓库 Issue 联系，我们会尽快处理。

## English

### License scope

| content | license |
|---|---|
| code (`tools/`, `tools-ghidra/`) and docs (`README.md`, `docs/`) | **MIT**, see [`LICENSE`](../LICENSE) |
| the `lens` column of `out/lens-index-2.018.csv` | derived from ExifTool, distributed under the **Perl Artistic License 2.0** |
| other analysis output under `out/` | MIT (our own measurements) |
| Nikon firmware, update packages, `NKLD*.BIN` | **not included**; download them from Nikon |

### Third-party components

| component | use | license |
|---|---|---|
| [ExifTool](https://exiftool.org/) | 8-byte lens ID → lens name | Perl Artistic License 2.0 (or GPL) |
| [lensfun](https://lensfun.github.io/) | reference curves for comparison only, **no data copied** | database is CC BY-SA 3.0 |
| Windows WPD / MTP | system API used by `tools/wpd/nikon_lens_wpd.cs` | OS component |

`out/lens-index-2.018.csv` is a derived "record → lens identity" table; if you
redistribute it, keep ExifTool's attribution and license terms.

### Purpose and boundaries

- This is **interoperability research**: letting a legitimately owned camera correct
  lenses that Nikon's official data does not cover.
- **No encryption or authorisation mechanism is circumvented**: the container has no
  signature, only two CRC fields used for integrity.
- The repository contains **no** Nikon firmware, update package or extracted data.
- Writing lens data modifies camera storage — **at your own risk**; keep an official
  file to restore.
- Check your local law (e.g. DMCA §1201 in the US, Directive 2009/24/EC in the EU,
  Article 30-4 of the Japanese Copyright Act). The authors make no compliance claim.

### Trademarks

“Nikon”, “NIKKOR” and related marks belong to Nikon Corporation. This project is not
affiliated with, sponsored or endorsed by Nikon.

### Disclaimer

The software is provided “as is”, without warranty of any kind. The authors are not
liable for any damage, including damage to a camera, arising from its use. See the MIT
terms in [`LICENSE`](../LICENSE).

### Contributions

PRs are welcome. By submitting you agree to license your code and docs under MIT; for
database entries or derived tables, state the data source and its license.

### Contact / takedown

If you believe part of this repository infringes your rights, open an issue and we
will address it promptly.
