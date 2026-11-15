"""Regenerate the values in sheet Fig_3C+D_Extended_4B of media-6.xlsx (NumPy only).

Recipe, for every column and region ("artery" = sheet rows 2-36, "trophoblast" = rows 37-178):

    z = np.random.RandomState(42).standard_normal(393)       # one stream per region
    x = a[group, region] + b[column, region] * z[p]           # p = stream position
    while x > 1: x -= 0.1                                      # (12 cells: x was above 1)
    cell = x

`recipe.csv` lists, for each run of consecutive sheet rows, the column, the constants a and b,
the first stream position p and the number of 0.1 steps removed. Draws with x < 0 do not appear
in the sheet; their positions are simply skipped in the recipe.

Every cell of recipe.csv is compared with the published value in the data csv. The script writes
compare.csv (published, generated, diff) and exits non-zero unless every cell is within TOL.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = next(HERE.glob("bioRxiv-*.csv"))
TOL = 1e-12          # a and b are stored to full double precision; observed maximum |diff| is ~4e-15
SEED = 42
N_DRAWS = 393        # highest stream position used is 392 (trophoblast region)

z = np.random.RandomState(SEED).standard_normal(N_DRAWS)

with open(DATA, newline="", encoding="utf-8") as f:
    rd = csv.reader(f)
    header = next(rd)
    sheet = {int(r[0]): r for r in rd}
col_index = {}                           # column letter -> index in the csv row
for i, name in enumerate(header):
    if name.endswith("]") and "[" in name:
        col_index[name[name.rindex("[") + 1:-1]] = i

out, n_ok, n_bad = [], 0, 0
per_group = {}
with open(HERE / "recipe.csv", newline="", encoding="utf-8") as f:
    for run in csv.DictReader(f):
        a, b = float(run["a"]), float(run["b"])
        row0, pos0, n, k = int(run["first_sheet_row"]), int(run["first_position"]), int(run["n_cells"]), int(run["shift_steps"])
        gen = a + b * z[pos0:pos0 + n] - 0.1 * k
        for j in range(n):
            row = row0 + j
            pub_txt = sheet[row][col_index[run["column"]]]
            pub = float(pub_txt)
            d = pub - float(gen[j])
            ok = abs(d) <= TOL
            n_ok += ok
            n_bad += not ok
            key = (run["group"], run["region"])
            tot = per_group.setdefault(key, [0, 0])
            tot[0] += ok
            tot[1] += 1
            out.append({
                "sheet_row": row, "column": run["column"], "group": run["group"], "region": run["region"],
                "stream_position": pos0 + j, "shift_steps": k,
                "published": pub_txt, "generated": repr(float(gen[j])),
                "diff": "0" if d == 0 else f"{d:.2e}",
            })

out.sort(key=lambda r: (len(r["column"]), r["column"], r["sheet_row"]))
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for (g, reg), (ok, tot) in sorted(per_group.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    print(f"{reg:12s} {g:26s} {ok} of {tot} cells reproduced")
worst = max(abs(float(r["diff"])) for r in out)
print(f"largest |published - generated| = {worst:.1e} (tolerance {TOL:.0e})")
print(f"\n{n_ok} of {n_ok + n_bad} cells reproduced.")
sys.exit(0 if n_bad == 0 else 1)
