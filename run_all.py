#!/usr/bin/env python3
"""Reproduce the 303-city daily product from the archived input snapshots.

Scope: product-level reproduction only. The DXY -> cases_snapshot manual Excel
cleaning, Baidu/CDS historical extraction, population/GDP/Guangdong curation and
figure generation are NOT in this repository; see UPSTREAM.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
INPUT = (ROOT / CONFIG["input_dir"]).resolve()
WORK = (ROOT / CONFIG["work_dir"]).resolve()
AIR_ZIP_DIR = (ROOT / CONFIG["air_zip_dir"]).resolve()
def resolve_ref() -> Path:
    candidates = [
        ROOT / CONFIG["reference_dir"],
        ROOT.parent / "china-respiratory-multiscale-dataset" / "data" / "303_city_daily",
        ROOT.parent / "dataset-repo" / "data" / "303_city_daily",
    ]
    for p in candidates:
        if p.exists():
            return p.resolve()
    return candidates[0].resolve()


REF = resolve_ref()
WORK.mkdir(parents=True, exist_ok=True)
(WORK / "validation").mkdir(parents=True, exist_ok=True)

REQUIRED_INPUTS = [
    "cases_snapshot.csv.gz",
    "model_snapshot.csv.gz",
    "population_snapshot.csv",
    "city_registry.csv",
    "air_daily.csv.gz",
]
AIR_ZIPS = [
    "城市_20200101-20201231.zip",
    "城市_20210101-20211231.zip",
    "城市_20220101-20221231.zip",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run(script: str, *args: str) -> None:
    cmd = [sys.executable, str(ROOT / "src" / script), *args]
    print(f"\n$ {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--with-air-raw", action="store_true", help="run 01-02 from the three raw air zips")
    parser.add_argument("--skip-validation", action="store_true", help="skip paper-table/figure/manifest checks")
    args = parser.parse_args()

    missing = [n for n in REQUIRED_INPUTS if not (INPUT / n).exists()]
    if missing:
        raise SystemExit(f"missing inputs: {missing}; see README.md")

    input_hashes = {n: sha256(INPUT / n) for n in REQUIRED_INPUTS}
    sums_path = INPUT / "SHA256SUMS"
    if sums_path.exists():
        for line in sums_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            h, name = line.split(maxsplit=1)
            if input_hashes.get(name) != h:
                raise SystemExit(f"input hash mismatch: {name} (expected {h})")
        print("SHA256SUMS: OK")
    print("inputs:")
    for n, h in input_hashes.items():
        print(f"  {n}: {h[:16]}…")

    if args.with_air_raw:
        missing_zips = [n for n in AIR_ZIPS if not (AIR_ZIP_DIR / n).exists()]
        if missing_zips:
            raise SystemExit(f"missing air zips: {missing_zips}; see inputs/air_zips/README.md")
        run("01_air_hourly_clean.py")
        run("02_air_daily_aggregate.py")
    else:
        shutil.copyfile(INPUT / "air_daily.csv.gz", WORK / "air_daily.csv.gz")
        print("\nusing inputs/air_daily.csv.gz (skip 01-02); add --with-air-raw to re-run the hourly aggregation")

    for script in [
        "03_case_records_clean.py",
        "04_mobility_weather_calendar.py",
        "05_population_baseline.py",
        "06_merge_multivariable.py",
        "07_export_xlsx.py",
    ]:
        run(script)

    # verify rebuilt CSV against the published data repo
    if not REF.exists():
        raise SystemExit(f"reference_dir not found: {REF}; clone the dataset repo next to this one or edit config.json")
    run("08_verify_outputs.py", "--reference-dir", str(REF))
    ref_ver = WORK / "verification.csv"
    shutil.copyfile(ref_ver, WORK / "verification_reference.csv")

    # verify the newly exported XLSX against the rebuilt CSV
    export_dir = WORK / "303城疫情多变量数据"
    run("08_verify_outputs.py", "--reference-dir", str(export_dir))
    shutil.copyfile(WORK / "verification.csv", WORK / "verification_export.csv")

    def count_all_ok(path: Path) -> dict:
        df = pd.read_csv(path)
        col = "逐值核验"
        return {"rows": int(len(df)), "all_ok": bool((df[col] == "全部一致").all()) if col in df else False}

    verification = {
        "reference": count_all_ok(WORK / "verification_reference.csv"),
        "export": count_all_ok(WORK / "verification_export.csv"),
    }

    validation = {}
    if not args.skip_validation:
        for script, out in [
            ("paper_table5.py", "paper_table5.json"),
            ("paper_fig3_5_counts.py", "paper_fig3_5_counts.json"),
            ("guangdong_months.py", "guangdong_months.json"),
        ]:
            cmd = [sys.executable, str(ROOT / "validation" / script),
                   "--data-dir", str(REF),
                   "--out", str(WORK / "validation" / out)]
            print(f"\n$ {' '.join(cmd)}", flush=True)
            subprocess.run(cmd, cwd=ROOT, check=True)
            validation[script] = json.loads((WORK / "validation" / out).read_text(encoding="utf-8"))

        cmd = [sys.executable, str(ROOT / "validation" / "check_manifest.py"),
               "--data-dir", str(export_dir),
               "--manifest", str(ROOT / "expected" / "manifest.json"),
               "--out", str(WORK / "validation" / "manifest_check.json")]
        print(f"\n$ {' '.join(cmd)}", flush=True)
        subprocess.run(cmd, cwd=ROOT, check=True)
        validation["manifest_check"] = json.loads((WORK / "validation" / "manifest_check.json").read_text(encoding="utf-8"))

    merged = WORK / "city_daily_merged.csv.gz"
    merged_shape = list(pd.read_csv(merged, nrows=0).shape) if merged.exists() else None
    files = sorted((WORK / "303城疫情多变量数据").glob("*.xlsx"))
    report = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "pandas": pd.__version__,
        "scope": "product-level: archived snapshots -> 303 XLSX; not full-chain from DXY raw",
        "inputs": input_hashes,
        "work_dir": str(WORK),
        "reference_dir": str(REF),
        "outputs": {
            "xlsx_files": len(files),
            "merged_columns": merged_shape[1] if merged_shape else None,
            "verification_reference": verification["reference"],
            "verification_export": verification["export"],
        },
        "validation": validation,
    }
    (WORK / "reproduction_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n" + "=" * 60)
    print(f"XLSX files: {len(files)}")
    print(f"verification vs data repo: {verification['reference']}")
    print(f"verification vs new export: {verification['export']}")
    if validation.get("manifest_check"):
        print(f"manifest check: {validation['manifest_check'].get('result')}")
    print(f"report: {WORK / 'reproduction_report.json'}")
    ok = verification["reference"]["all_ok"] and verification["export"]["all_ok"]
    if validation.get("manifest_check"):
        ok = ok and validation["manifest_check"].get("result") == "PASS"
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
