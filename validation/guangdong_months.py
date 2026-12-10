#!/usr/bin/env python3
"""Check the Guangdong monthly workbook: 81 months, TB/pertussis 81, influenza 41."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import pandas as pd


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="../dataset-repo/data/303_city_daily")
    ap.add_argument("--out", default="../output/validation/guangdong_months.json")
    args = ap.parse_args()
    wb = Path(args.data_dir).parent / "guangdong_monthly" / "呼吸道传染病数据（三种病）.xlsx"
    df = pd.read_excel(wb, sheet_name="发病数")
    out = {
        "file": wb.name,
        "rows": int(len(df)),
        "unique_months": int(df["月份"].nunique()),
        "month_min": str(df["月份"].min()),
        "month_max": str(df["月份"].max()),
        "tuberculosis_nonnull": int(df["肺结核"].notna().sum()),
        "pertussis_nonnull": int(df["百日咳"].notna().sum()),
        "influenza_nonnull": int(df["流行性感冒"].notna().sum()),
    }
    p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
