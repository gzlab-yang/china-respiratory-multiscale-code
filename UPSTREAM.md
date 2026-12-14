# Upstream: what is not in this repository

This repository starts from five archived input files. The following steps are
**upstream** and are not implemented here.

## 1. DXY raw data -> `DXYArea.xlsx` / `DXYArea.csv`

- The DXY read/export code is third-party code from the DXY-COVID-19 project; it
  reads the DXY API/MongoDB and exports CSV/JSON.
- It does not produce the curated `cases_snapshot.csv.gz`.

## 2. `DXYArea` -> `cases_snapshot.csv.gz` (manual Excel)

The case records were curated manually in Excel. The rules are described
in the paper (city-name normalization, municipality aggregation, special
entries, official-notice checks, cumulative revisions, daily-new differencing),
but there is **no code** for this step and no per-row change log in this
repository.

Consequences:

- Product-level reproduction is available (snapshots -> 303 XLSX).
- Full-chain reproduction from DXY raw data is **not** available.
- The manual curation and its per-row decisions cannot be independently
  regenerated from the code here. See the data repository's `DATA_DICTIONARY.md`
  for the documented fields.
- The current `cases_snapshot.csv.gz` has 8 columns: the original 7 plus a
  three-region `所属地域` (东部/中部/西部; 100/103/100). `03` carries the
  column through `cases_clean`, but `06` selects only the four case fields; the
  published 303 table's region column still comes from `model_snapshot.csv.gz`.
  The added column does not change the 303 product.

## 3. Baidu migration

The migration columns in `model_snapshot.csv.gz` are already extracted. The
Baidu `historycurve` acquisition/cleaning and the 359-city -> 306 -> 303 mapping
are not in this repository. The platform's 2020 history windows leave
2020-03-16 to 2020-09-21 missing.

## 4. AgERA5 / CDS weather

The 27 weather columns in `model_snapshot.csv.gz` are already extracted at city
points. The repository does not include the 2020-2022 CDS batch download, the
NetCDF parser, or the city-centroid computation.

## 5. Population, GDP and Guangdong monthly table

- Population: the 2020 census baseline and verification status are provided as a
  workbook; no code builds them from census bulletins.
- GDP: `province_context.xlsx` is a separate province-year table (93 rows); no
  code expands it to city-day rows.
- Guangdong monthly: the 81-month workbook is provided; no code extracts it from
  the CDC notices.

## 6. Figures and paper tables

The code does not generate Figures 1-5. `validation/paper_table5.py`,
`paper_fig3_5_counts.py` and `guangdong_months.py` recompute selected numbers,
but they are not the original figure code.

## How to obtain the raw data

- DXY: `BlankerL/DXY-COVID-19-Data` (GitHub, archived; MIT for code). Use the
  full `DXYArea.csv`, not the Excel-truncated `DXYArea.xlsx`.
- Air quality: China National Environmental Monitoring Centre hourly city files.
- Migration: Baidu Qianxi `historycurve.jsonp` (platform terms apply).
- Weather: AgERA5 via Copernicus CDS, DOI `10.24381/cds.6c68c9bb`.
- Population: 7th National Population Census and provincial/city bulletins.
- GDP: China Statistical Yearbook 2021-2023, Table 3-9.
- Guangdong: Guangdong CDC public notices and attachments.

Redistribution of these raw files may be restricted; see the data repository's
`THIRD_PARTY.md`.

## What would be needed for full-chain reproduction

1. A scripted DXY export from the raw repository (the third-party code can be
   archived, but it is not the cleaning step).
2. A written manual-cleaning protocol plus a per-row change log (or code that
   reproduces the Excel rules), including the fill decisions and revisions.
3. Baidu/CDS historical extraction and the city-centroid table.
4. Population/GDP/Guangdong extraction code and source links.
5. Figure and table code.
