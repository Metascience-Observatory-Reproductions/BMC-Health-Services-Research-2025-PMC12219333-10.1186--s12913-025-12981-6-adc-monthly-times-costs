"""Consistency checks on Tables 2-5 of Brescia et al. 2025 that need no random-number generator,
plus two checks that use the stream to bound the recipe. Every number in the README's
"Supporting observations" is printed here. NumPy only.
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def num(text):
    return float(text.replace("$", "").replace(",", ""))


def load(fname):
    grid = list(csv.reader(open(HERE / fname, encoding="utf-8")))
    body = np.array([[num(c) for c in row[1:]] for row in grid[1:]])
    return body[:12], body[12]


t3, t3avg = load("table3_monthly_times.csv")
t5, t5avg = load("table5_monthly_nursing_costs.csv")


def ranks(x):
    order = np.argsort(x, kind="stable")
    r = np.empty(len(x))
    r[order] = np.arange(1, len(x) + 1)
    for v in np.unique(x):   # average ranks for ties
        r[x == v] = r[x == v].mean()
    return r


def spearman(x, y):
    return float(np.corrcoef(ranks(x), ranks(y))[0, 1])


print("1. Average rows and the annual figures they repeat")
for name, t, avg, targets in (("Table 3", t3, t3avg, ("Table 2 total before 49.94", "Table 2 total after 24.26")),
                              ("Table 5", t5, t5avg, ("Table 4 salary before 63,577.86", "Table 4 salary after 56,587.29"))):
    m = t.mean(axis=0)
    print(f"   {name}: means of the 12 printed months {m[0]:.4f}, {m[1]:.4f}, {m[2]:.4f};"
          f" printed average row {avg[0]:.2f}, {avg[1]:.2f}, {avg[2]:.2f}"
          f" -> rounded means equal the average row: {bool(np.all(np.abs(np.round(m, 2) - avg) < 1e-6))}")
    print(f"   {name}: the average row equals {targets[0]} and {targets[1]}")

print("\n2. Table 2 totals are the sums of the activity times above them")
for label, parts, total in (("Dajia before", [4.18, 3.15, 11.03, 11.03, 20.55], 49.94),
                            ("Dajia after", [4.25, 0.50, 3.7, 0.50, 3.70, 11.61], 24.26),
                            ("Shalu", [4.12, 3.07, 11.07, 11.07, 13.66], 42.99)):
    print(f"   {label}: sum {sum(parts):.2f}, printed total {total:.2f}")
print(f"   Shalu total minus Dajia after: 42.99 - 24.26 = {42.99 - 24.26:.2f} (text says 18.37 min);"
      f" Dajia saving 49.94 - 24.26 = {49.94 - 24.26:.2f} (text: 25.68),"
      f" {100 * (49.94 - 24.26) / 49.94:.2f}% (text: 51.4%)")

print("\n3. Third columns: before minus after")
for name, t in (("Table 3", t3), ("Table 5", t5)):
    d = np.round(t[:, 0] - t[:, 1], 2)
    print(f"   {name}: printed before - printed after equals the printed third column in"
          f" {int(np.sum(np.abs(d - t[:, 2]) < 1e-6))} of 12 months")
u0 = np.random.RandomState(42).random_sample(24)
for name, t, (cb, wb, ca, wa) in (("Table 3", t3, (49.94, 3, 24.26, 2.5)), ("Table 5", t5, (63577.86, 2000, 56587.29, 1500))):
    b = cb + wb * (u0[:12] - u0[:12].mean())
    a = ca + wa * (u0[12:] - u0[12:].mean())
    bad = [i + 1 for i in range(12) if abs(round(b[i] - a[i], 2) - t[i, 2]) > 1e-6]
    print(f"   {name}: from the UNROUNDED generated columns, before - after rounds to the printed third"
          f" column in {12 - len(bad)} of 12 months" + (f" (not in months {bad})" if bad else ""))

print("\n4. Tables 3 and 5 move together month by month")
for col, lab, k in ((0, "before", 2000 / 3), (1, "after", 1500 / 2.5)):
    r = float(np.corrcoef(t3[:, col], t5[:, col])[0, 1])
    pred = t5avg[col] + k * (t3[:, col] - t3avg[col])
    print(f"   {lab} ADC: Pearson r between the Table 3 and Table 5 columns = {r:.6f};"
          f" Table 5 = average + {k:.2f} x (Table 3 - average) to within"
          f" {np.abs(t5[:, col] - pred).max():.2f} USD (a 0.005-min rounding step times {k:.0f} is {0.005 * k:.2f})")

print("\n5. Equal and near-equal neighbouring months")
print(f"   Months 5 and 6 before ADC: Table 3 {t3[4, 0]:.2f} and {t3[5, 0]:.2f};"
      f" Table 5 {t5[4, 0]:,.2f} and {t5[5, 0]:,.2f}")
u = np.random.RandomState(42).random_sample(24)
print(f"   draws 4 and 5 of the seed-42 stream: {u[4]:.6f} and {u[5]:.6f}")

print("\n6. How tightly the printed digits fix the recipe (seed 42, centred uniform draws)")
for name, t, idx, centre, w0 in (("Table 3 before", t3, 0, 49.94, 3.0), ("Table 3 after", t3, 1, 24.26, 2.5),
                                 ("Table 5 before", t5, 0, 63577.86, 2000.0), ("Table 5 after", t5, 1, 56587.29, 1500.0)):
    v = u[:12] if idx == 0 else u[12:24]
    dev = v - v.mean()
    fits = lambda ws: [w for w in ws if np.all(np.abs(np.round(centre + w * dev, 2) - t[:, idx]) < 1e-6)]
    good = fits(np.linspace(0.9 * w0, 1.1 * w0, 20001))
    if good:   # refine the edges
        step = 0.2 * w0 / 20000
        good = fits(np.linspace(min(good) - step, max(good) + step, 20001))
    print(f"   {name}: full widths reproducing all 12 printed values: {min(good):.7g} to {max(good):.7g}"
          f" (recipe uses {w0:g})" if good else f"   {name}: no width reproduces all 12")
    shifted = [d for d in range(1, 11) if np.all(np.abs(np.round(centre + w0 * (u[d:d + 12] - u[d:d + 12].mean()), 2)
                                                         - t[:, idx]) < 1e-6)]
    print(f"   {name}: stream offsets 1-10 later that also reproduce: {shifted or 'none'}")

print("\n7. Month-to-month pattern (the text describes a progressive change)")
months = np.arange(1, 13)
for name, x in (("Table 3 after ADC", t3[:, 1]), ("Table 3 difference", t3[:, 2]),
                ("Table 5 after ADC", t5[:, 1]), ("Table 5 monthly savings", t5[:, 2])):
    print(f"   {name}: Spearman rho with month number = {spearman(months, x):+.3f}")

print("\n8. Table 4 and the cost figures in the text")
uc = [(63577.86, 27, 2850, 602.31), (56587.29, 27, 2675, 571.16), (66383.12, 30, 2564, 776.71)]
for sal, nurses, visits, printed in uc:
    print(f"   ({sal:,.2f} * {nurses})/{visits:,} = {sal * nurses / visits:.4f}; printed {printed}"
          f" ({'truncated' if abs(int(sal * nurses / visits * 100) / 100 - printed) < 1e-9 and abs(round(sal * nurses / visits, 2) - printed) > 1e-9 else 'rounded'})")
print(f"   602.31 - 571.16 = {602.31 - 571.16:.2f} (text: $31.15); 31.15/602.31 = {100 * 31.15 / 602.31:.3f}% (text: 5.17%)")
print(f"   6,990.57/63,577.86 = {100 * 6990.57 / 63577.86:.3f}% (text: 10.99%)")
print(f"   12 x 6,990.57 = {12 * 6990.57:,.2f}; sum of the 12 printed monthly savings = {t5[:, 2].sum():,.2f}"
      f" (text: annual savings $83,326.25)")
print(f"   83,326.25 - 18,487.70 - 1,694.71 = {83326.25 - 18487.70 - 1694.71:,.2f} (text: $63,143.84)")
