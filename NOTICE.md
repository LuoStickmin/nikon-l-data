# Notice / 声明

This repository contains an independent, read-only structural analysis of Nikon's
"L" / distortion-control data (camera menu: **L** / **LD**), plus tooling that can
build modified lens-data files from an official one.

本仓库是对尼康“失真控制数据”（相机菜单里的 **L**）的独立只读结构分析，以及一个
可以基于官方文件生成修改版镜头数据的工具集。

## What is not distributed / 不分发的内容

- No Nikon firmware, update package or extracted data file (`NKLD*.BIN`, `*.exe`,
  `*.bin`) is included. Obtain them from Nikon's public download center and verify
  the checksums from Nikon's own release notes.
  不包含任何尼康固件、升级包或解包出的数据文件；请自行从尼康下载中心获取并核对校验和。
- Firmware images referenced in the notes (D750 / D780 / D3300 / D90) are not
  included either.
  笔记里提到的机身固件同样不随仓库分发。

## What is included / 包含的内容

- Analysis output under `out/` (field dumps, recovered keys, decoded coefficients,
  the record→lens index) — the author's own results, shared for reproducibility.
  `out/` 下的分析产物（字段表、恢复出的密钥、解码系数、记录索引），供复现。
- Self-measured PTP captures under `docs/evidence/`.
  `docs/evidence/` 下的自测 PTP 抓包。
- Scripts and documentation.
  脚本与文档。

## Trademarks / 商标

“Nikon”, “NIKKOR” and related marks belong to Nikon Corporation. This project is
not affiliated with, sponsored or endorsed by Nikon.
“Nikon”、“NIKKOR” 等商标归尼康公司所有；本项目与尼康无隶属或背书关系。

## Using the tooling / 使用工具

Building modified lens data is at your own risk: it writes the lens-data partition
of a camera. Keep an official file at hand to restore. Version numbers may go up or
down — Nikon imposes no rollback restriction on L-data updates — but bumping them
keeps your builds distinguishable.
修改版镜头数据由使用者自行承担风险：它会写入相机的镜头数据分区。请保留官方文件用于
恢复。版本号可升可降（尼康对 L 数据升级没有回退限制），递增只是为了区分不同构建。

## Third-party attribution / 第三方署名

- **ExifTool** (https://exiftool.org), Perl Artistic License 2.0 — the `lens` column
  of `out/lens-index-2.018.csv` is derived from its Nikon lens-ID table. Redistributing
  that file means keeping this attribution and its license.
  `out/lens-index-2.018.csv` 的 `lens` 列派生自 ExifTool 的 Nikon 镜头 ID 表，
  再分发该文件时请保留署名与许可。
- **lensfun** (https://lensfun.github.io), database CC BY-SA 3.0 — used only for
  reference comparisons; no lensfun data is redistributed here.
  仅用于参考曲线比较，未复制或再分发其数据。

Full statement / 完整声明： [`docs/10-legal.md`](docs/10-legal.md)。

