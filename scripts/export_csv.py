"""Write the numbered sheets of the workbook back to data/*.csv.

    python -X utf8 scripts/export_csv.py            update the files whose content changed
    python -X utf8 scripts/export_csv.py --check    only say what differs

The workbook is the master copy. The CSV files are its plain-text twin: they
show in a diff what was recoded, and scripts/build_workbook.py can restore the
workbook from them. The decisions of a second reviewer are included as soon as
there are any. Nothing is written when a column that held values comes back
empty, which happens when a program saved the workbook without calculating it.
"""
import argparse
import csv
import datetime as dt
import io
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SHEETS = {"1_identification": "1 Identification", "2_screening": "2 Screening", "3_eligibility": "3 Eligibility", "4_included": "4 Included",
          "5_feature_evidence": "5 Feature Evidence", "6_comparisons": "6 Comparisons", "7_sensitivity": "7 Sensitivity",
          "8_benchmarks": "8 Benchmarks", "10_source_bands": "10 Source Bands", "11_model_sizes": "11 Model Sizes", "search_strings": "Search Strings", "codebook": "Codebook",
          "prisma_checklist": "PRISMA Checklist"}
SECOND = "Reviewer 2 Decision"


def text(v):
    if v is None:
        return ""
    if isinstance(v, dt.datetime):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def keep(old, new):
    """The old spelling when both mean the same number, so that 1.0 does not turn into 1."""
    if old == new:
        return old
    try:
        return old if float(old) == float(new) else new
    except ValueError:
        return new


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="report differences without writing")
    ap.add_argument("--book", type=Path, default=ROOT / "DAS-SLR-Workbook.xlsx")
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    a = ap.parse_args()
    wb = openpyxl.load_workbook(a.book, data_only=True, read_only=True)
    todo = []
    for name, sheet in SHEETS.items():
        path = a.data / f"{name}.csv"
        raw = path.read_bytes().decode("utf-8-sig")
        head, *old = list(csv.reader(io.StringIO(raw, newline="")))
        it = wb[sheet].iter_rows(values_only=True)
        titles = [text(h) for h in next(it)]
        rows = [r for r in it if any(c is not None for c in r)]
        lost = [h for h in head if h not in titles]
        if lost:
            raise SystemExit(f"Sheet '{sheet}' has no column {', '.join(lost)}. Restore the header, then run this again.")
        if SECOND in titles and SECOND not in head and any(r[titles.index(SECOND)] for r in rows):
            head = head + [SECOND]
        col = [titles.index(h) for h in head]
        new = []
        for i, r in enumerate(rows):
            before = old[i] if i < len(old) else []
            new.append([keep(before[j] if j < len(before) else "", text(r[c])) for j, c in enumerate(col)])
        for j, h in enumerate(head):
            if any(o[j] for o in old if j < len(o)) and not any(n[j] for n in new):
                raise SystemExit(f"Column '{h}' on sheet '{sheet}' is empty. Open the workbook in Excel, save it, and run this again. Nothing was written.")
        cells = sum(x != y for p, q in zip(old, new) for x, y in zip(p, q)) + sum(1 for r in new for x in r[len(old[0]):] if x)
        buf = io.StringIO(newline="")
        csv.writer(buf, lineterminator="\r\n" if "\r\n" in raw else "\n").writerows([head] + new)
        if buf.getvalue() != raw:
            todo.append((path, buf.getvalue()))
            print(f"{name}.csv: {cells} cells" + (f", {len(new) - len(old):+d} rows" if len(new) != len(old) else ""))
    if not a.check:
        for path, content in todo:
            path.write_bytes(b"\xef\xbb\xbf" + content.encode("utf-8"))
    print(f"{len(todo)} of {len(SHEETS)} files {'differ from' if a.check else 'updated from'} {a.book.name}" if todo else "The CSV files already match the workbook")


if __name__ == "__main__":
    main()
