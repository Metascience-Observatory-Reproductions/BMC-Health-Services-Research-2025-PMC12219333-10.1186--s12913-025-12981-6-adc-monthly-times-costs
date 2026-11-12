"""Regenerate Tables 3 and 5 of Brescia et al., BMC Health Serv Res 2025;25:854, with NumPy.

Each table is one run of NumPy's legacy Mersenne Twister seeded with 42: 12 uniform draws for the
"before ADC" column, then 12 for the "after ADC" column. Each column is centred on its own mean
and shifted to a target average (the totals of Table 2 and the salaries of Table 4). The third
column is before minus after, computed from the values rounded to 2 decimals.

Writes compare.csv (published, generated, diff for every cell) and exits non-zero unless every
published cell equals the generated value at the printed precision (2 decimals).
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def table(target_before, half_before, target_after, half_after):
    np.random.seed(42)
    before = np.random.uniform(-half_before, half_before, 12)
    after = np.random.uniform(-half_after, half_after, 12)
    before = target_before + (before - before.mean())
    after = target_after + (after - after.mean())
    return before, after


TABLES = {
    # file, label, (average before, half-width, average after, half-width)
    "Table 3": ("table3_monthly_times.csv", (49.94, 1.5, 24.26, 1.25)),
    "Table 5": ("table5_monthly_nursing_costs.csv", (63577.86, 1000, 56587.29, 750)),
}


def num(text):
    return float(text.replace("$", "").replace(",", ""))


rows, ok, n, kinds = [], 0, 0, {"drawn": [0, 0], "difference": [0, 0], "average": [0, 0]}
for label, (fname, params) in TABLES.items():
    grid = list(csv.reader(open(HERE / fname, encoding="utf-8")))
    header, body = grid[0], grid[1:]
    before, after = table(*params)
    diff = np.round(before, 2) - np.round(after, 2)   # derived from the rounded columns
    gen_cols = {1: before, 2: after, 3: diff}
    for r, cells in enumerate(body):
        for c in (1, 2, 3):
            if r < 12:
                gen = float(gen_cols[c][r])
                kind = "drawn" if c < 3 else "difference"
            else:   # the average row: mean of the unrounded generated values
                gen = float((before - after).mean() if c == 3 else gen_cols[c].mean())
                kind = "average"
            pub = num(cells[c])
            good = abs(pub - round(gen, 2)) < 1e-6
            d = pub - gen
            rows.append({"table": label, "row": cells[0], "column": header[c], "kind": kind,
                         "printed": cells[c], "published": repr(pub), "generated": repr(gen),
                         "diff": "0" if d == 0 else f"{d:.2e}"})
            kinds[kind][0] += good
            kinds[kind][1] += 1
            ok += good
            n += 1
            if not good:
                print(f"MISMATCH {label} {cells[0]} {header[c]}: published {cells[c]}, generated {gen!r}")

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]))
    w.writeheader()
    w.writerows(rows)

print(f"monthly values drawn from the stream: {kinds['drawn'][0]} of {kinds['drawn'][1]}")
print(f"before-minus-after differences (from the rounded columns): {kinds['difference'][0]} of {kinds['difference'][1]}")
print(f"average rows (means of the generated values): {kinds['average'][0]} of {kinds['average'][1]}")
print(f"{ok} of {n} published cells in Tables 3 and 5 reproduced at the printed precision.")
sys.exit(0 if ok == n else 1)
