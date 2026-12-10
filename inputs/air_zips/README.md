# Optional: raw air-quality zips

`run_all.py` uses `inputs/air_daily.csv.gz` by default. If you want to re-run the
hourly-to-daily aggregation (`01`–`02`), put the three original archives here:

- `城市_20200101-20201231.zip`
- `城市_20210101-20211231.zip`
- `城市_20220101-20221231.zip`

and run:

```bash
python run_all.py --with-air-raw
```

The archives are not included in this repository because they are large
third-party source files; see `UPSTREAM.md`.
