# Code for the 303-City Daily Dataset

Version: `v1.0.0` (2026-12-10)

[中文](README.zh-CN.md) | English

This repository reproduces the **303-city daily product** from the archived input
snapshots. It is a **product-level** reproduction, not a full-chain reconstruction
from DXY raw data.

```text
archived snapshots -> 01-08 -> 303 XLSX
```

The companion dataset repository is here:

```text
../china-respiratory-multiscale-dataset/
```

Clone both repositories as siblings so `config.json` can find
`../china-respiratory-multiscale-dataset/data/303_city_daily`（或同级目录名 `dataset-repo`；`run_all.py` 会自动识别这两个名字）。

## What this repository does

- `03` deduplicates the curated case snapshot, drops undated rows, keeps negative
  daily-new values and writes audit files.
- `04` filters the migration/weather/coordinate snapshot to 303 units and the
  study dates.
- `05` joins the 2020 population baseline.
- `06` merges cases, population and air quality into the 53-column table.
- `07` exports one XLSX per unit.
- `08` compares the rebuilt table with the published 303 XLSX (value-by-value).
- `validation/` recomputes the paper's Table 5 counts, the three figure dates, the
  Guangdong month counts, and a canonical manifest check.

## What this repository does **not** do

- It does not read `DXYArea.xlsx`/`DXYArea.csv` or rebuild the case series from
  DXY raw records. The DXY -> `cases_snapshot` cleaning was done manually in
  Excel by the author; there is no code for it.
- It does not include the third-party DXY read code, the Baidu migration
  historical extraction, the AgERA5/CDS historical batch, the population/GDP/
  Guangdong manual curation, or the figure code.
- It cannot reproduce the **full chain** from DXY raw data. See `UPSTREAM.md`.

## Quick start

```bash
# 1) clone the data repository next to this one
git clone https://github.com/gzlab-yang/china-respiratory-multiscale-dataset.git
# default directory: china-respiratory-multiscale-dataset

# 2) install and run
python -m pip install -r requirements.txt
python run_all.py
```

The default run uses `inputs/air_daily.csv.gz` and skips `01`–`02`. To re-run
the hourly-to-daily air aggregation, put the three raw archives in
`inputs/air_zips/` and run:

```bash
python run_all.py --with-air-raw
```

`run_all.py`:

1. checks the five input files and `inputs/SHA256SUMS`;
2. runs `03`–`07`;
3. runs `08` against the data repository and against the new export;
4. runs `validation/paper_table5.py`, `paper_fig3_5_counts.py`,
   `guangdong_months.py` and `check_manifest.py`;
5. writes `output/reproduction_report.json`.

A full run takes a few minutes because `07` exports 303 XLSX files and the
validation scripts read them back.

## Inputs

`inputs/` contains:

- `cases_snapshot.csv.gz` — curated case records (manual Excel cleaning product);
- `model_snapshot.csv.gz` — migration, 27 weather variables, coordinates and
  region fields;
- `population_snapshot.csv` — 2020 population baseline;
- `city_registry.csv` — 303-unit registry;
- `air_daily.csv.gz` — daily air-quality table used by `06`;
- `air_zips/` — optional raw air archives (not included; see `UPSTREAM.md`);
- `SHA256SUMS` — hashes of the five inputs.

These inputs are also in the data repository under `reproduction_inputs/`.
They are the **program's inputs**, not DXY raw data.

## Outputs

```text
output/
  303城疫情多变量数据/        303 XLSX files
  city_daily_merged.csv.gz   53-column merged table
  verification_reference.csv rebuilt vs published data repo
  verification_export.csv    rebuilt vs new export
  reproduction_report.json
  validation/
    paper_table5.json
    paper_fig3_5_counts.json
    guangdong_months.json
    manifest_check.json
```

## Repository structure

```text
src/                01-08 and common.py, headers.json
inputs/             five input files + optional air_zips/
expected/           manifest.json (303 files, rows/columns/missing counts/hashes)
validation/         paper-table, figure-date, Guangdong-month and manifest checks
tests/              input and manifest tests
run_all.py          one-command product-level reproduction
config.json         local paths; run_all.py auto-detects the sibling data repo
config.example.json template
UPSTREAM.md         what is not reproducible and how to obtain raw data
```

## Verification

- The delivered 303 XLSX are checked value-by-value (`08`, tolerance
  rtol=1e-13 / atol=1e-10). Expected result: **303/303 “全部一致”**.
- `expected/manifest.json` stores per-file row/column/missing counts and a
  canonical content hash; `check_manifest.py` checks the new export against it.
- `paper_table5.json` reports both the paper's window denominator and the full
  1,094-day denominator (0.36%/0.44% vs 4.80%/4.97%).

## Data and license

Dataset repository: https://github.com/gzlab-yang/china-respiratory-multiscale-dataset

The code license is **pending author confirmation**; see `LICENSE-TBD.md`.
Suggested: MIT/BSD-3/Apache-2.0. The code license does not override the terms of
the original data providers.
