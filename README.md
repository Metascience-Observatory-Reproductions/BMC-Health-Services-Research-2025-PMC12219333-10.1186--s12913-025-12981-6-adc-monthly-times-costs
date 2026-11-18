# Reproducing data in "Analysis of the efficiency and effectiveness of technology transformation through the introduction of ADC in the Emergency Department: a Taiwanese case study" with a random number generator

## Summary

- All 48 monthly values in Tables 3 and 5 (dispensing time and nursing cost, 12 months before
  and 12 months after the ADC) equal NumPy's `np.random.seed(42)` uniform stream, at the printed
  2-decimal precision. The 24 values of the third column of each table are before minus after.
- Recipe: 12 uniform draws for "before", then 12 for "after", each centred on its own mean and
  shifted to the annual average the paper reports elsewhere (Table 2 totals, Table 4 salaries).
  Table 5 reuses the same 24 draws as Table 3, rescaled.
- The paper presents both tables as monthly data from the hospital's information system, and
  says nothing about simulated or illustrative values.
- Because both tables come from the same draws, Table 5's nursing costs track Table 3's
  dispensing times month by month (Pearson r = 0.999996 before, 0.999991 after).

## Paper

Valerio Brescia, Yafang Tsai, Sue-Ting Chung, Cheng-Chieh Lin, Federico Chmet, Ginevra
Degregori, Ying-Chun Lai. "Analysis of the efficiency and effectiveness of technology
transformation through the introduction of ADC in the Emergency Department: a Taiwanese case
study." *BMC Health Services Research* 2025; 25: 854.
[doi:10.1186/s12913-025-12981-6](https://doi.org/10.1186/s12913-025-12981-6) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12219333).

## Tables

The study compares the Emergency Department of Dajia Hospital before and after an automated
dispensing cabinet (ADC) was introduced in October 2021, with Shalu Hospital as a comparison.

- **Table 3**, "Monthly changes in drug administration times": columns "Personnel dispensing
  time min before ADC (min)", "Personnel dispensing time min after ADC (min)" and "Distribution
  difference (min)", for Months 1-12 and an "Average time" row (49.94, 24.26, 25.68).
- **Table 5**, "Monthly changes in nursing costs (USD)": columns "Nursing cost before ADC",
  "Nursing cost after ADC" and "Monthly savings", for Months 1-12 and an average row labelled
  "Salary of ER nurse (monthly) - Average cost" ($63,577.86, $56,587.29, $6,990.57).

What the paper says about the data:

- Method: "The information for this study was downloaded from the hospital's information system
  database and reported to the National Health Insurance Bureau."
- Case study: "Data were collected over a 12-month period before and after the ADC's
  introduction in the Emergency Department of Dajia Hospital", and "For clarity and consistency,
  monthly data were averaged across the year".
- Results, introducing Table 3: "To further illustrate the temporal evolution of workflow
  efficiency, Table 3 presents the monthly changes in drug administration times before and after
  ADC implementation." After it: "Table 3 illustrates that the reduction in drug administration
  time occurred progressively, suggesting a learning curve in ADC adoption."
- Results, introducing Table 5: "Table 5 provides a monthly breakdown of nursing cost variations
  before and after ADC implementation, showing a progressive decrease rather than an abrupt
  shift". Fig. 2, "Visual representation of monthly changes in nursing costs (USD)", plots it.
- Data availability: "The data that support the findings of this study are available from the
  corresponding author upon reasonable request."

The paper contains no mention of simulation, random numbers or illustrative values.
`table3_monthly_times.csv` and `table5_monthly_nursing_costs.csv` transcribe both tables as
printed, every row.

## Finding

Each table is one run of NumPy's legacy generator, seeded with 42:

```python
import numpy as np

np.random.seed(42)
before = np.random.uniform(-1.5, 1.5, 12)          # Table 5: (-1000, 1000)
after = np.random.uniform(-1.25, 1.25, 12)         # Table 5: (-750, 750)
before = 49.94 + (before - before.mean())          # Table 5: 63577.86
after = 24.26 + (after - after.mean())             # Table 5: 56587.29
difference = before.round(2) - after.round(2)      # "Distribution difference" / "Monthly savings"
```

- **Ranges.** Table 3 spreads the before values over a 3-minute window and the after values over
  2.5 minutes; Table 5 uses windows of $2,000 and $1,500. The printed digits fix these widths
  closely (`checks.py`, section 6: 2.997554 to 3.001892 minutes for Table 3 before, 1499.993
  to 1500.001 USD for Table 5 after).
- **Centring.** Each column's mean is set exactly to an annual figure printed elsewhere: Table
  2's "Total administration time" (49.94, 24.26 min) and Table 4's "Salary of ER nurse (monthly)"
  ($63,577.86, $56,587.29), which are also the tables' average rows. After centring, only the
  widths matter, not the lower bounds.
- **Stream positions.** Before ADC is draws 0-11, after ADC is draws 12-23, with no gap. Table 5
  reseeds and uses the same 24 draws as Table 3, so its monthly costs are a rescaled copy of
  Table 3's monthly times.
- **Derived columns.** "Distribution difference (min)" and "Monthly savings" equal the rounded
  before value minus the rounded after value in 24 of 24 months. From the unrounded values,
  Table 3 Months 3 and 12 come out 0.01 different (`checks.py`, section 3), so the difference was
  taken after rounding.
- **Rounding.** All values are at 2 decimals (Table 3 drops trailing zeros, e.g. 23.8).

Run `python replay.py`. It regenerates both tables, writes `compare.csv`, and exits non-zero on
any mismatch. Its last line is:

    78 of 78 published cells in Tables 3 and 5 reproduced at the printed precision.

(48 drawn monthly values, 24 differences, and the 6 cells of the two average rows.)

## Published vs generated values

Generated values rounded to 2 decimals. Built from `compare.csv`, which also has the unrounded
values and the difference columns.

<table>
<tr><th rowspan="3">Month</th><th colspan="4">Table 3, dispensing time (min)</th><th colspan="4">Table 5, nursing cost (USD)</th></tr>
<tr><th colspan="2">before ADC</th><th colspan="2">after ADC</th><th colspan="2">before ADC</th><th colspan="2">after ADC</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>49.52</td><td>49.52</td><td>25.43</td><td>25.43</td><td>63,294.96</td><td>63,294.96</td><td>57,289.45</td><td>57,289.45</td></tr>
<tr><td>2</td><td>51.24</td><td>51.24</td><td>23.88</td><td>23.88</td><td>64,447.31</td><td>64,447.31</td><td>56,359.29</td><td>56,359.29</td></tr>
<tr><td>3</td><td>50.59</td><td>50.59</td><td>23.8</td><td>23.80</td><td>64,009.87</td><td>64,009.87</td><td>56,313.52</td><td>56,313.52</td></tr>
<tr><td>4</td><td>50.19</td><td>50.19</td><td>23.81</td><td>23.81</td><td>63,743.20</td><td>63,743.20</td><td>56,315.89</td><td>56,315.89</td></tr>
<tr><td>5</td><td>48.86</td><td>48.86</td><td>24.11</td><td>24.11</td><td>62,857.92</td><td>62,857.92</td><td>56,497.15</td><td>56,497.15</td></tr>
<tr><td>6</td><td>48.86</td><td>48.86</td><td>24.66</td><td>24.66</td><td>62,857.87</td><td>62,857.87</td><td>56,827.92</td><td>56,827.92</td></tr>
<tr><td>7</td><td>48.57</td><td>48.57</td><td>24.43</td><td>24.43</td><td>62,662.05</td><td>62,662.05</td><td>56,688.70</td><td>56,688.70</td></tr>
<tr><td>8</td><td>50.99</td><td>50.99</td><td>24.08</td><td>24.08</td><td>64,278.24</td><td>64,278.24</td><td>56,477.63</td><td>56,477.63</td></tr>
<tr><td>9</td><td>50.2</td><td>50.20</td><td>24.88</td><td>24.88</td><td>63,748.11</td><td>63,748.11</td><td>56,958.56</td><td>56,958.56</td></tr>
<tr><td>10</td><td>50.52</td><td>50.52</td><td>23.7</td><td>23.70</td><td>63,962.03</td><td>63,962.03</td><td>56,250.03</td><td>56,250.03</td></tr>
<tr><td>11</td><td>48.45</td><td>48.45</td><td>24.08</td><td>24.08</td><td>62,587.05</td><td>62,587.05</td><td>56,479.00</td><td>56,479.00</td></tr>
<tr><td>12</td><td>51.3</td><td>51.30</td><td>24.27</td><td>24.27</td><td>64,485.70</td><td>64,485.70</td><td>56,590.33</td><td>56,590.33</td></tr>
<tr><td>average</td><td>49.94</td><td>49.94</td><td>24.26</td><td>24.26</td><td>$63,577.86</td><td>63,577.86</td><td>$56,587.29</td><td>56,587.29</td></tr>
</table>

## Supporting observations (`python checks.py`)

Section numbers refer to `checks.py`'s output.

1. **The average rows repeat the annual figures** (sections 1-2). The means of the 12 printed months round to
   the printed average rows in all six columns (for example 49.9408 to 49.94, 63,577.8592 to
   63,577.86). Those averages are Table 2's totals and Table 4's monthly salaries, and Table 2's
   totals are the sums of its activity rows (49.94, 24.26 and 42.99).
2. **The two tables move together** (section 4). Table 5 equals its average plus 666.67 × (Table 3 − its
   average) before ADC to within $3.08, and plus 600 × (Table 3 − average) after ADC to within
   $2.96. Both are inside what Table 3's 0.005-minute rounding allows ($3.33 and $3.00).
3. **Months 5 and 6 before ADC are almost equal in both tables** (section 5): 48.86 and 48.86 min,
   $62,857.92 and $62,857.87, because draws 4 and 5 of the stream are 0.156019 and 0.155995.
4. **No other offset fits** (section 6). Shifting either 12-value block 1 to 10 draws later in the stream
   reproduces none of the four columns.
5. **No month-to-month trend** (section 7). The text calls the change progressive. Spearman's rho with month
   number is −0.011 for Table 3 after ADC, +0.189 for its difference column, 0.000 for Table 5
   after ADC and +0.147 for monthly savings.
6. **Other figures in the text** (sections 2 and 8).
   - The Shalu comparison: 42.99 − 24.26 = 18.73 min, where the Results say 18.37.
   - The annual saving: 12 × $6,990.57, and the sum of the 12 printed monthly savings, are both
     $83,886.84. The Results and Conclusion give $83,326.25.
   - $83,326.25 − $18,487.70 − $1,694.71 = $63,143.84, the benefit the text reports.
   - Table 4's unit costs recompute to 602.3166, 571.1614 and 776.7136 (printed 602.31, 571.16
     and 776.71); $31.15 and 5.17% follow from the printed unit costs.

## Figure 2

Fig. 2 plots Table 5's two cost columns by month. By eye, its points follow the published (and
so the generated) values; this was checked visually only.

## Not explained

- **Why the monthly values follow the generator.** The tables could be an undisclosed
  illustration of how the annual averages might split by month, or a placeholder meant to be
  replaced by the hospital's monthly records. The paper presents them as monthly data.
- **The annual saving of $83,326.25.** Neither 12 × $6,990.57 nor the sum of Table 5's monthly
  savings gives it ($83,886.84). The Limitations section says "There may be calculation errors,
  which could slightly affect the precision of the reported savings."
- **The 18.37-minute figure.** Table 2 gives 18.73; the digits may have been transposed.
- Tables 1, 2, 4 and 6 hold aggregate figures, counts and text; the screen found no generator
  match in them, and this repository makes no claim about them.

## Open checks

- Whether a preprint or the peer-review history shows Tables 3 and 5 in an earlier form
  (received 21 August 2024, accepted 29 May 2025). One web search found no earlier version.
- Whether the hospital's monthly records, which the data availability statement says are
  available on request, differ from the printed tables.
- A numerical comparison of Fig. 2 with Table 5 (only checked by eye here).

## Technical notes

- `np.random.uniform(lo, hi, n)` is `lo + (hi - lo) * random_sample(n)` on NumPy's legacy
  MT19937 (`RandomState`), one 53-bit double per value. Because each column is centred, the
  same values come from `rand` after `rng(42)` in MATLAB, or from any `lo` with the same width.
- The screen matched months 1-11 of each "before" column and reported one draw "consumed in
  between" (draw 11). That draw is Month 12 before ADC (51.30 min, $64,485.70), which the
  centred recipe reproduces with the others.
- The kit below fits each column separately as `a + b * u` (one, `56040.79 + 1500 * u`, needs
  floor()). The centred recipe gives the same values with round() throughout; the kit's `a` is
  the target average minus the width times the mean of the 12 draws.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why
  the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents
as data or results exactly from a standard random-number generator with a well-known seed. The
scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used
that language), so you do not need to trust any detection tool: run them and compare the output
with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does not
reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is still
unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 3, column 'Personnel dispensing time min after ADC (min)' | `np.random.seed(42)`, then `23.35 + 2.5 * np.random.random_sample(24)` | `rng(42)`, then `23.35 + 2.5 * rand(24, 1)` | 12–23 | 12 of 12 |
| F1B2 | Table 3, column 'Personnel dispensing time min before ADC (min)' | `np.random.seed(42)`, then `48.392 + 3 * np.random.random_sample(11)` | `rng(42)`, then `48.392 + 3 * rand(11, 1)` | 0–10 | 11 of 11 |
| F2B1 | Table 5, column 'Nursing cost after ADC' | `np.random.seed(42)`, then `56040.79 + 1500 * np.random.random_sample(24)` | `rng(42)`, then `56040.79 + 1500 * rand(24, 1)` | 12–23 | 12 of 12 |
| F2B2 | Table 5, column 'Nursing cost before ADC' | `np.random.seed(42)`, then `62545.881 + 2000.003 * np.random.random_sample(11)` | `rng(42)`, then `62545.881 + 2000.003 * rand(11, 1)` | 0–10 | 11 of 11 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `table3_monthly_times.csv` | Table 3 as printed, all rows |
| `table5_monthly_nursing_costs.csv` | Table 5 as printed, all rows |
| `replay.py` | regenerates both tables with NumPy, writes `compare.csv`, exits non-zero on any mismatch |
| `compare.csv` | every cell: table, row, column, kind, printed text, published, generated (unrounded), diff |
| `checks.py` | the supporting observations: averages, Table 3/Table 5 proportionality, recipe bounds, trends, text figures |
| `requirements.txt` | `numpy` |
| `.gitignore` | keeps `sources/` (figures, supplement and OA record from the PMC Open Access bucket) out of git |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
