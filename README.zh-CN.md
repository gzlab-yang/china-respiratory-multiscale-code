# 303 城日尺度数据集代码

版本 1.0.0 · 2026-12-10

[English](README.md) | **中文**

从归档的输入快照构建 303 城日尺度数据集（53 列，一个研究单元一个 XLSX）的
可复现流水线。

## 环境要求

- Python 3.10 或更新版本
- `numpy`、`pandas`、`openpyxl`（见 `requirements.txt`）
- 可选：`pytest`（`requirements-dev.txt`，用于 `tests/`）

## 快速开始

把数据仓库 clone 到同级目录：

```bash
git clone https://github.com/gzlab-yang/china-respiratory-multiscale-dataset.git
cd china-respiratory-multiscale-code
python -m pip install -r requirements.txt
python run_all.py
```

`run_all.py` 会自动识别 `../china-respiratory-multiscale-dataset` 或
`../dataset-repo` 下的数据仓库。

默认使用 `inputs/air_daily.csv.gz`，跳过 `01`—`02`。如果要从小时候原始
压缩包重建日尺度空气表，把三个年度 zip 放到 `inputs/air_zips/`，运行：

```bash
python run_all.py --with-air-raw
```

## 输入

`inputs/` 包含：

| 文件 | 作用 |
| --- | --- |
| `cases_snapshot.csv.gz` | 已整理的病例记录 |
| `model_snapshot.csv.gz` | 迁徙、27 项气象、坐标、地域 |
| `population_snapshot.csv` | 2020 年人口基线 |
| `city_registry.csv` | 303 城名录 |
| `air_daily.csv.gz` | `06` 使用的日尺度空气表 |
| `SHA256SUMS` | `run_all.py` 校验的哈希 |
| `air_zips/` | 可选原始空气压缩包（未包含） |

同样的文件也放在数据仓库的 `reproduction_inputs/` 下。

## 输出

```text
output/
  303城疫情多变量数据/        303 个 XLSX
  city_daily_merged.csv.gz   53 列合并表
  verification_reference.csv 重建结果 vs 发布的数据仓库
  verification_export.csv    重建结果 vs 新导出
  reproduction_report.json
  validation/
    paper_table5.json
    paper_fig3_5_counts.json
    guangdong_months.json
    manifest_check.json
```

## 目录结构

```text
src/                01—08、common.py、headers.json
inputs/             五个输入文件、校验值、可选 air_zips/
expected/           manifest.json（303 个文件；行数、列数、缺失数、哈希）
validation/         Table 5、图时点、广东月表、manifest 校验
tests/              输入与 manifest 测试
run_all.py          一键构建与验证
config.json         本地路径
config.example.json 模板
UPSTREAM.md         不在本仓库内的数据获取/整理步骤
```

## 验证

- `08_verify_outputs.py` 把重建表与发布的 303 个 XLSX 逐值比较
  （rtol=1e-13，atol=1e-10），预期 **303/303 “全部一致”**；
- `expected/manifest.json` 保存每个文件的行数、列数、缺失数和规范化内容哈希，
  `validation/check_manifest.py` 用新导出与它比对；
- `validation/paper_table5.py` 同时给出论文窗口和完整 1,094 天索引的缺失率；
- `tests/` 检查输入哈希、manifest 结构和负新增条数。

## 范围

流水线从归档的输入快照开始。原始数据获取、病例序列的人工整理和图件生成不在
本仓库内，具体边界见 `UPSTREAM.md`；数据覆盖和核验情况见数据仓库的
`KNOWN_LIMITATIONS.md`。

## 数据与引用

数据仓库：
https://github.com/gzlab-yang/china-respiratory-multiscale-dataset

引用元数据见 `CITATION.cff`。正式发布前请补充作者列表和论文引用信息。

## 许可

许可证待确定，见 `LICENSE-TBD.md`。代码与数据应分别选择许可证；第三方
原始数据的条款仍然适用。

## 联系

问题或 bug 请提交 GitHub Issue。
