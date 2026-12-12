# 贡献指南 · Contributing

## 我们收什么 · What we accept

| 类型 / type | 说明 / notes |
|---|---|
| `lenses.json` 条目 / lens entries | 见下方模板 / template below |
| 实测证据 / measurements | PTP 抓包、畸变测量数据，用**文本**提交 / PTP captures and measurements as **text** |
| 工具与文档 / tooling & docs | bug、改进、翻译、勘误 / fixes, improvements, translations |
| 勘误 / corrections | 指出哪条结论被新证据推翻 / show which claim a new measurement overturns |

## 我们不收什么 · What we cannot accept

**任何尼康二进制或官方数据的派生文件**，包括但不限于：

- `NKLD*.BIN`、官方升级 exe、解包产物、机身固件；
- **由官方数据生成的成品 BIN**——即使只是在 2.018 上多加了一条记录；
- 相机 flash/ROM dump；
- 大体积 NEF 原片（可以给下载链接或裁切截图）。

**Any Nikon binary or file derived from official data**, including:

- `NKLD*.BIN`, official installers, unpacked artefacts, camera firmware;
- **ready-to-flash BINs built from official data** — even if only one record was added;
- camera flash/ROM dumps;
- large NEF originals (link or a crop instead).

原因：这些文件包含尼康的数据/代码，再分发有版权风险。本仓库只发布**配方与工具**
（参数、脚本、生成方法），由使用者用自己合法获得的官方文件生成。
Reason: they contain Nikon's data/code and redistributing them is a copyright risk.
This repository ships the **recipe and the tools**; users build from their own
officially obtained copy.

## 条目模板 · Entry template

```json
{
  "name": "Tamron SP AF 17-50mm f/2.8 XR Di II VC (B005)",
  "lensid": "0xF3",
  "mcu": "0x84",
  "sort": 1,
  "donor": 128,
  "slots": "all",
  "notes": "8-byte lens ID F3 54 2B 50 24 24 84 0E; LensSort read over PTP on a D750; donor 128 is the 17-55/2.8, the closest DX fast standard zoom."
}
```

提交时请一并给出（写在 PR 描述里即可）：

- **PTP 依据**：机身型号 + `0xD0E0`/`0xD0E1` 的原始十六进制（可贴 `docs/evidence/` 同格式的文本）；
- **NEF 依据**：镜头的 8 字节 LensID（ExifTool 输出即可，不用上传 NEF）；
- **donor 理由**：焦段范围、最大光圈为什么接近。

For a PR, include: the body model and the raw hex of `0xD0E0`/`0xD0E1`; the 8-byte
lens ID from your own NEF (ExifTool output is enough — do not upload the NEF); and why
the chosen donor is optically close.

## 审核标准 · Review criteria

1. 键能算出来并**至少能对上一条已有记录**，或者是明确的新镜头；
2. donor 选择有理由，不是随手挑的；
3. 有实测证据（PTP / NEF / 测量），而不是"听说"；
4. 不包含被禁止的文件。

1. The key must be computable and either match an existing record or be a clearly new
   lens; 2. the donor choice must be justified; 3. claims need measurements, not
   hearsay; 4. no prohibited files.

## 许可 · License

提交即表示你同意以 **MIT** 许可贡献代码与文档；若内容派生自 ExifTool 的镜头 ID 表
（例如 `out/lens-index-2.018.csv` 的 `lens` 列），该部分按 **Perl Artistic 2.0** 分发。
By submitting you agree to license your contribution under **MIT**; content derived
from ExifTool's lens-ID table is distributed under the **Perl Artistic License 2.0**.

完整声明见 [`docs/10-legal.md`](docs/10-legal.md)。
Full statement: [`docs/10-legal.md`](docs/10-legal.md).
