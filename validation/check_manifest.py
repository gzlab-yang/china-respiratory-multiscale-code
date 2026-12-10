#!/usr/bin/env python3
"""Compare a generated product directory against expected/manifest.json."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from build_manifest import compute_manifest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--manifest", default="../expected/manifest.json")
    ap.add_argument("--out", default="../output/validation/manifest_check.json")
    args = ap.parse_args()
    expected = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    actual = compute_manifest(Path(args.data_dir))
    mismatches = []
    for k in ["files", "rows_per_file", "columns", "total_rows", "content_sha256"]:
        if expected.get(k) != actual.get(k):
            mismatches.append({"field": k, "expected": expected.get(k), "actual": actual.get(k)})
    for name, exp in expected["per_file"].items():
        act = actual["per_file"].get(name)
        if act is None:
            mismatches.append({"file": name, "error": "missing"})
        elif act["sha256"] != exp["sha256"]:
            mismatches.append({"file": name, "error": "hash", "expected": exp["sha256"], "actual": act["sha256"]})
    result = "PASS" if not mismatches else "FAIL"
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"result": result, "mismatches": mismatches[:20]}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"result": result, "mismatches": mismatches[:5]}, ensure_ascii=False, indent=2))
    return 0 if not mismatches else 1


if __name__ == "__main__":
    raise SystemExit(main())
