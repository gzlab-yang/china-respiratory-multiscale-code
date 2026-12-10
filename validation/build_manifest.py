#!/usr/bin/env python3
"""Build a canonical manifest from the delivered 303 XLSX files."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from xlsx_io import date_str, read_all

CUM, NEW = 7, 8
AIR = list(range(40, 46))


def canonical_hash(header, rows) -> str:
    h = hashlib.sha256()
    h.update(("\t".join(header) + "\n").encode("utf-8"))
    for r in rows:
        vals = []
        for j, v in enumerate(r[: len(header)]):
            if v is None:
                vals.append("")
            elif j == 0:
                vals.append(date_str(v))
            elif isinstance(v, (int, float)):
                vals.append(format(float(v), ".12g"))
            else:
                vals.append(str(v))
        h.update(("\t".join(vals) + "\n").encode("utf-8"))
    return h.hexdigest()


def compute_manifest(data_dir: Path) -> dict:
    header, all_rows = read_all(data_dir)
    per = {}
    for f, rows in all_rows:
        rows = sorted(rows, key=lambda r: date_str(r[0]))
        nonnull = sum(1 for r in rows for v in r[: len(header)] if v is not None)
        cum_nn = sum(1 for r in rows if r[CUM] is not None)
        new_nn = sum(1 for r in rows if r[NEW] is not None)
        air_nn = sum(1 for r in rows for j in AIR if r[j] is not None)
        neg = sum(1 for r in rows if r[NEW] is not None and float(r[NEW]) < 0)
        per[f.name] = {
            "rows": len(rows),
            "columns": len(header),
            "nonnull": nonnull,
            "cum_nn": cum_nn,
            "new_nn": new_nn,
            "air_nn": air_nn,
            "neg_new": neg,
            "sha256": canonical_hash(header, rows),
        }
    ch = hashlib.sha256()
    for name in sorted(per):
        ch.update(f"{name}:{per[name]['sha256']}\n".encode("utf-8"))
    return {
        "files": len(per),
        "rows_per_file": sorted({v["rows"] for v in per.values()}),
        "columns": len(header),
        "total_rows": sum(v["rows"] for v in per.values()),
        "total_nonnull": sum(v["nonnull"] for v in per.values()),
        "content_sha256": ch.hexdigest(),
        "per_file": per,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="../dataset-repo/data/303_city_daily")
    ap.add_argument("--out", default="expected/manifest.json")
    args = ap.parse_args()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    m = compute_manifest(Path(args.data_dir))
    out.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in m.items() if k != "per_file"}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
