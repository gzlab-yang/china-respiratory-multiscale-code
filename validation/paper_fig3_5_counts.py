#!/usr/bin/env python3
"""Recompute the number of units with a cumulative case value at the three figure dates."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from xlsx_io import date_str, read_all

CUM = 7
DATES = ["2020-12-31", "2021-12-31", "2022-12-14"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="../dataset-repo/data/303_city_daily")
    ap.add_argument("--out", default="../output/validation/paper_fig3_5_counts.json")
    args = ap.parse_args()
    _, all_rows = read_all(Path(args.data_dir))
    out = {}
    for d in DATES:
        vals = [r[CUM] for _, rows in all_rows for r in rows if date_str(r[0]) == d]
        out[d] = {"rows": len(vals), "nonnull": sum(1 for v in vals if v is not None)}
    p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
