# Inputs

| File | Role |
| --- | --- |
| `cases_snapshot.csv.gz` | curated case records (manual Excel cleaning product); 8 columns, 8th is a three-region `所属地域` |
| `model_snapshot.csv.gz` | migration, 27 weather variables, coordinates, region |
| `population_snapshot.csv` | 2020 population baseline |
| `city_registry.csv` | 303-unit registry |
| `air_daily.csv.gz` | daily air-quality table used by `06` |
| `SHA256SUMS` | hashes checked by `run_all.py` |

The same files are available in the dataset repository under
`reproduction_inputs/`. They are **not** DXY raw data. `cases_snapshot` was
produced by manual Excel cleaning; the code starts there.

`cases_snapshot.csv.gz` has 8 columns: the original 7 plus a three-region
`所属地域` (东部/中部/西部; 100/103/100). `03` carries it through
`cases_clean`, but `06` only selects the four case fields; the published 303
table's region column still comes from `model_snapshot.csv.gz`.

`air_zips/` is optional. Add the three raw hourly archives there and run
`python run_all.py --with-air-raw` to re-run `01`–`02`.
