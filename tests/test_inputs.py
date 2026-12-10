import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "cases_snapshot.csv.gz",
    "model_snapshot.csv.gz",
    "population_snapshot.csv",
    "city_registry.csv",
    "air_daily.csv.gz",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def test_required_inputs_exist():
    for name in REQUIRED:
        assert (ROOT / "inputs" / name).exists(), name


def test_input_hashes():
    sums = {}
    for line in (ROOT / "inputs" / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, name = line.split(maxsplit=1)
            sums[name] = h
    for name in REQUIRED:
        assert sums[name] == sha256(ROOT / "inputs" / name), name


def test_headers_53_columns():
    headers = json.loads((ROOT / "src" / "headers.json").read_text(encoding="utf-8"))
    assert len(headers) == 53
    assert headers[0] == "dataDate"
    assert headers[-1] == "o3_valid_8h_windows"
