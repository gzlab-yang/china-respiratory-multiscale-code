# Code for the 303-City Daily Dataset

Version 1.0.0 · 2026-12-10

[中文](README.zh-CN.md) | English

A reproducible pipeline that builds the 303-city daily dataset (53 columns,
one XLSX per study unit) from archived input snapshots.

## Requirements

- Python 3.10 or newer
- `numpy`, `pandas`, `openpyxl` (see `requirements.txt`)
- Optional: `pytest` for `tests/` (`requirements-dev.txt`)

## Quick start

Clone the data repository next to this one:

```bash
git clone https://github.com/gzlab-yang/china-respiratory-multiscale-dataset.git
cd china-respiratory-multiscale-code
python -m pip install -r requirements.txt
python run_all.py
```

`run_all.py` automatically finds the data repository under either
`../china-respiratory-multiscale-dataset` or `../dataset-repo`.

By default the pipeline uses `inputs/air_daily.csv.gz` and skips steps `01`–`02`.
To rebuild the daily air-quality table from the three raw archives, place them
in `inputs/air_zips/` and run:

```bash
python run_all.py --with-air-raw
```

## Inputs

`inputs/` contains:

| File | Role |
| --- | --- |
| `cases_snapshot.csv.gz` | curated case records; 8 columns, including a three-region `所属地域` |
| `model_snapshot.csv.gz` | migration, 27 weather variables, coordinates, region |
| `population_snapshot.csv` | 2020 population baseline |
| `city_registry.csv` | 303-unit registry |
| `air_daily.csv.gz` | daily air-quality table used by `06` |
| `SHA256SUMS` | hashes checked by `run_all.py` |
| `air_zips/` | optional raw air archives (not included) |

The same files are in the data repository under `reproduction_inputs/`.

## Outputs

```text
output/
  303城疫情多变量数据/        303 XLSX files
  city_daily_merged.csv.gz   53-column merged table
  verification_reference.csv rebuilt vs published data repository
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
src/                01-08, common.py, headers.json
inputs/             five input files, checksums, optional air_zips/
expected/           manifest.json (303 files; rows, columns, missing counts, hashes)
validation/         Table 5, figure dates, Guangdong months, manifest check
tests/              input and manifest tests
run_all.py          one-command build and verification
config.json         local paths
config.example.json template
UPSTREAM.md         data acquisition / curation steps outside this repository
```

## Validation

- `08_verify_outputs.py` compares the rebuilt table with the published 303 XLSX
  value-by-value (rtol=1e-13, atol=1e-10). Expected: **303/303 “全部一致”**.
- `expected/manifest.json` stores per-file row, column, missing-value counts and
  a canonical content hash; `validation/check_manifest.py` checks a new export
  against it.
- `validation/paper_table5.py` reports both the paper-window and full-1,094-day
  missingness figures.
- `tests/` checks input hashes, manifest shape and the negative-case count.

## Scope

The pipeline starts from archived input snapshots. Raw data acquisition, the
manual curation of the case series, and figure generation are outside this
repository; see `UPSTREAM.md` for the boundary. Column definitions and coverage
are documented in the data repository's `DATA_DICTIONARY.md`.

## Data and citation

Dataset repository:
https://github.com/gzlab-yang/china-respiratory-multiscale-dataset

Citation metadata is in `CITATION.cff`. Update the author list and paper
reference before publication.

## License

License to be determined. See `LICENSE-TBD.md`. Code and data licenses should be
chosen separately; third-party source terms still apply.

## Contact

Please open a GitHub issue for questions or bug reports.
