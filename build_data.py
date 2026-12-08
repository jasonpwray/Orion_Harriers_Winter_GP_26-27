#!/usr/bin/env python3
"""Rebuild data/gp_running_totals.csv from the Winter GP workbook.

Usage:  python build_data.py path/to/Orion_Harriers_Winter_GP.xlsx
Needs:  pip install openpyxl
"""
import csv, re, sys
from pathlib import Path
import openpyxl

TABLES = {  # heading text in column B of the Print sheet -> name used on the site
    "men's division 1": "Men Division 1", "mens division 1": "Men Division 1",
    "men's division 2": "Men Division 2", "mens division 2": "Men Division 2",
    "men's division 3": "Men Division 3", "mens division 3": "Men Division 3",
    "women's division 1": "Women Division 1", "womens division 1": "Women Division 1",
    "women's division 2": "Women Division 2", "womens division 2": "Women Division 2",
    "women's division 3": "Women Division 3", "womens division 3": "Women Division 3",
}
FIRST_RACE_COL, LAST_RACE_COL = 4, 19   # columns D..S hold R1..R16


def venues(wb):
    out = {}
    ws = wb["Fixtures"]
    n = 0
    for row in ws.iter_rows(min_row=3, values_only=True):
        venue = row[3]
        if not venue or not row[2] or not isinstance(row[1], (int, str)) or str(row[1]).strip().lower() == "race":
            continue
        n += 1
        # "Essex League - Hylands Park - (12:00 ...)" -> "Hylands Park"
        parts = [p.strip() for p in str(venue).split(" - ")]
        out[n] = parts[1] if len(parts) > 1 and not parts[1].startswith("(") else parts[0]
        out[n] = re.sub(r"\s*\(.*$", "", out[n])
    return out


def main(xlsx, dest):
    wb = openpyxl.load_workbook(xlsx, data_only=False)
    ws = wb["Print"]
    best_n = ws["Z39"].value if isinstance(ws["Z39"].value, int) else 9
    names = venues(wb)

    blocks, current = [], None
    for r in range(1, ws.max_row + 1):
        b = ws.cell(r, 2).value
        if isinstance(b, str) and b.strip().lower().replace(" table", "") in TABLES:
            current = {"table": TABLES[b.strip().lower().replace(" table", "")], "rows": []}
            blocks.append(current)
            continue
        if current and isinstance(b, str) and b.strip() and ws.cell(r, 3).value:
            pts = [ws.cell(r, c).value for c in range(FIRST_RACE_COL, LAST_RACE_COL + 1)]
            current["rows"].append((f"{b.strip()} {str(ws.cell(r, 3).value).strip()}", pts))

    num = lambda v: isinstance(v, (int, float))
    last_race = max((i + 1 for blk in blocks for _, pts in blk["rows"] for i, v in enumerate(pts) if num(v)), default=0)

    with open(dest, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["table", "runner", "race", "venue", "race_points", "running_total", "races_run"])
        for blk in blocks:
            for name, pts in blk["rows"]:
                if not any(num(v) for v in pts[:last_race]):
                    continue  # not scored yet
                got = []
                for i in range(last_race):
                    v = pts[i]
                    if num(v):
                        got.append(v)
                    total = sum(sorted(got, reverse=True)[:best_n])
                    w.writerow([blk["table"], name, i + 1, names.get(i + 1, ""),
                                v if num(v) else "", total, len(got)])
    print(f"Wrote {dest}: {len(blocks)} tables, races 1-{last_race}, best {best_n} scores count")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], Path(__file__).with_name("data") / "gp_running_totals.csv")
