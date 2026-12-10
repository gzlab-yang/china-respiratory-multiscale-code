import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_manifest_shape():
    m = json.loads((ROOT / "expected" / "manifest.json").read_text(encoding="utf-8"))
    assert m["files"] == 303
    assert m["rows_per_file"] == [1094]
    assert m["columns"] == 53
    assert m["total_rows"] == 303 * 1094
    assert len(m["per_file"]) == 303
    assert len(m["content_sha256"]) == 64


def test_manifest_flags_negative_cases():
    m = json.loads((ROOT / "expected" / "manifest.json").read_text(encoding="utf-8"))
    assert sum(v["neg_new"] for v in m["per_file"].values()) == 60
