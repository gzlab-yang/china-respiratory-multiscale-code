# 303 城日尺度数据集代码

版本：`v1.0.0`（2026-12-10）

[English](README.md) | **中文**

本仓库从归档的输入快照复现**303 城日尺度成品**。这是**产品级复现**，不是从
DXY 原始数据开始的**全链条复现**。

```text
归档输入快照 -> 01—08 -> 303 个 XLSX
```

配套数据仓库：https://github.com/gzlab-yang/china-respiratory-multiscale-dataset

两个仓库 clone 到同一级目录即可；`run_all.py` 会自动识别
`../china-respiratory-multiscale-dataset` 或 `../dataset-repo`。

## 本仓库做什么

- `03`：对已整理的病例快照做同日重复合并、无日期剔除、保留负新增；
- `04`：把迁徙/气象/坐标快照筛到 303 城和研究日期；
- `05`：关联 2020 年人口基线；
- `06`：按城市—日期合并病例、人口、空气，得到 53 列表；
- `07`：一城一个 XLSX；
- `08`：把重建结果与发布的数据仓库逐值比较；
- `validation/`：重算论文 Table 5 的两种口径、图 3—5 时点、广东 81/81/41、manifest 校验。

## 本仓库不做什么

- 不读 `DXYArea.xlsx`/`DXYArea.csv`，不从 DXY 原始记录重建病例序列；
  DXY → `cases_snapshot` 的清洗是作者手动 Excel 完成的，没有代码。
- 不包含第三方 DXY 读取代码、百度迁徙历史提取、AgERA5/CDS 历史批量、
  人口/GDP/广东月表整理、图 1—5 制图。
- 不能复现全链条。详见 `UPSTREAM.md` 与数据仓库的 `KNOWN_LIMITATIONS.md`。

## 快速开始

```bash
# 1) 把数据仓库 clone 到同一级目录
git clone https://github.com/gzlab-yang/china-respiratory-multiscale-dataset.git

# 2) 安装依赖并运行
python -m pip install -r requirements.txt
python run_all.py
```

默认使用 `inputs/air_daily.csv.gz`，跳过 `01`—`02`。要重跑空气小时→日，
把三个年度 zip 放到 `inputs/air_zips/`，运行：

```bash
python run_all.py --with-air-raw
```

`run_all.py` 会：

1. 检查五个输入文件和 `inputs/SHA256SUMS`；
2. 跑 `03`—`07`；
3. 跑 `08`：对数据仓库、对新导出各一次；
4. 跑 `validation/paper_table5.py`、`paper_fig3_5_counts.py`、
   `guangdong_months.py`、`check_manifest.py`；
5. 写 `output/reproduction_report.json`。

完整跑一次需要几分钟，因为 `07` 要导出 303 个 XLSX，validation 还要读回来。

## 输入

`inputs/` 包含：

- `cases_snapshot.csv.gz`：手工清洗后的病例记录（不是 DXY 原始数据）；
- `model_snapshot.csv.gz`：迁徙、27 项气象、坐标、地域；
- `population_snapshot.csv`：2020 年人口基线；
- `city_registry.csv`：303 城名录；
- `air_daily.csv.gz`：`06` 使用的日尺度空气表；
- `air_zips/`：可选原始空气 zip（未包含，见 `UPSTREAM.md`）；
- `SHA256SUMS`：五个输入文件的哈希。

这些文件也放在数据仓库的 `reproduction_inputs/` 下。它们是**程序输入**，
不是 DXY 原始数据。

## 输出

```text
output/
  303城疫情多变量数据/        303 个 XLSX
  city_daily_merged.csv.gz   53 列合并表
  verification_reference.csv 重建结果 vs 数据仓库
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
inputs/             五个输入文件 + 可选 air_zips/
expected/           manifest.json（303 文件的行数/列数/缺失数/哈希）
validation/         Table 5、图时点、广东月表、manifest 校验
tests/              输入哈希、manifest、负新增计数
run_all.py          一条命令完成产品级复现
config.json         本地路径（数据仓库需在同级目录）
config.example.json 模板
UPSTREAM.md         哪些上游步骤不在本仓库、如何获取原始数据
```

## 验证

- 交付的 303 个 XLSX 逐值核对（`08`，rtol=1e-13 / atol=1e-10）；
  预期结果：**303/303 “全部一致”**。
- `expected/manifest.json` 保存每个文件的行数、列数、缺失数和规范化内容哈希；
  `check_manifest.py` 用新导出与它比对。
- `paper_table5.json` 同时给出论文窗口和完整 1,094 天索引两种缺失率
  （0.36%/0.44% vs 4.80%/4.97%）。

## 数据与许可

数据仓库：https://github.com/gzlab-yang/china-respiratory-multiscale-dataset

代码许可证**待作者确认**，见 `LICENSE-TBD.md`；建议 MIT/BSD-3/Apache-2.0。
代码许可证不覆盖原始数据提供方的条款。
