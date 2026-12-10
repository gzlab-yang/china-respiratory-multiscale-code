"""Shared XLSX reader for the delivered 303-city files."""
from pathlib import Path
from openpyxl import load_workbook


def date_str(v) -> str:
    if hasattr(v, "strftime"):
        return v.strftime("%Y-%m-%d")
    return str(v)[:10]


def read_city(path: Path):
    w = load_workbook(path, read_only=True, data_only=True)
    ws = w.active
    it = ws.iter_rows(values_only=True)
    header = list(next(it))
    rows = [r for r in it if r[0] is not None]
    w.close()
    return header, rows


def read_all(data_dir: Path):
    files = sorted(p for p in Path(data_dir).glob("*.xlsx") if p.name[:3].isdigit())
    if not files:
        raise SystemExit(f"no XLSX files in {data_dir}")
    header = None
    out = []
    for f in files:
        h, rows = read_city(f)
        if header is None:
            header = h
        if h != header:
            raise SystemExit(f"header mismatch: {f}")
        out.append((f, rows))
    return header, out
