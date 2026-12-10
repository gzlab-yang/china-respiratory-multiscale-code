#!/usr/bin/env python3
"""Recompute the missingness numbers behind Table 5 (full index and paper window)."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from xlsx_io import date_str, read_all

CUM, NEW = 7, 8
MIG = [5, 6]
WEATHER = list(range(11, 38))
AIR = list(range(40, 46))
POP, LAT, LON = 39, 9, 10


def rate(missing, total):
    return None if not total else round(missing / total, 6)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="../dataset-repo/data/303_city_daily")
    ap.add_argument("--out", default="../output/validation/paper_table5.json")
    args = ap.parse_args()
    header, all_rows = read_all(Path(args.data_dir))
    rows = [r for _, rs in all_rows for r in rs]
    n = len(rows)

    cum_nn = sum(1 for r in rows if r[CUM] is not None)
    new_nn = sum(1 for r in rows if r[NEW] is not None)
    mig_nn = sum(1 for r in rows for j in MIG if r[j] is not None)
    weather_nn = sum(1 for r in rows for j in WEATHER if r[j] is not None)
    air_nn = sum(1 for r in rows for j in AIR if r[j] is not None)
    pop_nn = sum(1 for r in rows if r[POP] is not None)
    coord_nn = sum(1 for r in rows for j in [LAT, LON] if r[j] is not None)

    cum_win = [r for r in rows if "2020-02-04" <= date_str(r[0]) <= "2022-12-14"]
    new_win = [r for r in rows if "2020-02-05" <= date_str(r[0]) <= "2022-12-14"]
    cum_win_nn = sum(1 for r in cum_win if r[CUM] is not None)
    new_win_nn = sum(1 for r in new_win if r[NEW] is not None)

    mig_2020 = [r for r in rows if date_str(r[0]).startswith("2020-")]
    mig_2020_missing = sum(1 for r in mig_2020 for j in MIG if r[j] is None)

    out = {
        "rows": n,
        "cities": len(all_rows),
        "columns": len(header),
        "cumulative": {
            "full_index_nonnull": cum_nn,
            "full_index_missing": n - cum_nn,
            "full_index_missing_rate": rate(n - cum_nn, n),
            "paper_window_nonnull": cum_win_nn,
            "paper_window_total": len(cum_win),
            "paper_window_missing": len(cum_win) - cum_win_nn,
            "paper_window_missing_rate": rate(len(cum_win) - cum_win_nn, len(cum_win)),
        },
        "new_cases": {
            "full_index_nonnull": new_nn,
            "full_index_missing": n - new_nn,
            "full_index_missing_rate": rate(n - new_nn, n),
            "paper_window_nonnull": new_win_nn,
            "paper_window_total": len(new_win),
            "paper_window_missing": len(new_win) - new_win_nn,
            "paper_window_missing_rate": rate(len(new_win) - new_win_nn, len(new_win)),
        },
        "migration": {
            "nonnull": mig_nn,
            "total": n * len(MIG),
            "missing": n * len(MIG) - mig_nn,
            "missing_rate": rate(n * len(MIG) - mig_nn, n * len(MIG)),
            "year_2020_missing_cells": mig_2020_missing,
            "year_2020_total_cells": len(mig_2020) * len(MIG),
            "year_2020_missing_rate": rate(mig_2020_missing, len(mig_2020) * len(MIG)),
        },
        "weather_27": {"nonnull": weather_nn, "total": n * len(WEATHER), "missing": n * len(WEATHER) - weather_nn},
        "air_6": {"nonnull": air_nn, "total": n * len(AIR), "missing": n * len(AIR) - air_nn, "missing_rate": rate(n * len(AIR) - air_nn, n * len(AIR))},
        "population": {"nonnull": pop_nn, "total": n, "missing": n - pop_nn},
        "coordinates": {"nonnull": coord_nn, "total": n * 2, "missing": n * 2 - coord_nn},
    }
    p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
