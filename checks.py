"""Consistency checks on sheet Fig_3C+D_Extended_4B (media-6.xlsx). Run: python checks.py

Uses the transcribed sheet (the csv next to this file), recipe.csv and NumPy's legacy generator.
Each check prints its own numbers; the README quotes them.
"""

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = next(HERE.glob("bioRxiv-*.csv"))
z = np.random.RandomState(42).standard_normal(393)

# ---------------------------------------------------------------- load
with open(DATA, newline="", encoding="utf-8") as f:
    rd = csv.reader(f)
    header = next(rd)
    rows = list(rd)
COLS = []                                # (letter, group) in sheet order
for name in header[2:]:
    COLS.append((name[name.rindex("[") + 1:-1], name[:name.rindex("[")].strip()))
GROUPS = list(dict.fromkeys(g for _, g in COLS))
REGION = {int(r[0]): r[1] for r in rows}
VAL = {}                                  # (sheet_row, letter) -> float
for r in rows:
    for (letter, _), t in zip(COLS, r[2:]):
        if t != "":
            VAL[(int(r[0]), letter)] = float(t)
GROUP_OF = dict(COLS)
RANGE = {"artery": range(2, 37), "trophoblast": range(37, 179)}

cell_map = {}                             # (row, letter) -> (position, shift, a, b)
with open(HERE / "recipe.csv", newline="", encoding="utf-8") as f:
    for run in csv.DictReader(f):
        for j in range(int(run["n_cells"])):
            cell_map[(int(run["first_sheet_row"]) + j, run["column"])] = (
                int(run["first_position"]) + j, int(run["shift_steps"]), float(run["a"]), float(run["b"]), run["region"])

print("=== 1. Coverage of the sheet")
print(f"numeric cells in the sheet: {len(VAL)}; reproduced by recipe.csv: {len(cell_map)}; not reproduced: {len(VAL) - len(cell_map)}")
tab = defaultdict(lambda: [0, 0])
for (row, letter), v in VAL.items():
    key = (REGION[row], GROUP_OF[letter])
    tab[key][1] += 1
    tab[key][0] += (row, letter) in cell_map
for reg in ("artery", "trophoblast"):
    print(f"  {reg}: " + "; ".join(f"{g} {tab[(reg, g)][0]}/{tab[(reg, g)][1]}" for g in GROUPS))

# who is not reproduced
first_col = {g: next(l for l, gg in COLS if gg == g) for g in GROUPS}
unrep = [k for k in VAL if k not in cell_map]
cnt_first_art = [k for k in unrep if k[1] == first_col[GROUP_OF[k[1]]] and REGION[k[0]] == "artery"]
vals_seen = Counter(VAL.values())
cnt_copy = [k for k in unrep if vals_seen[VAL[k]] > 1]
print(f"  not reproduced: {len(cnt_first_art)} are artery cells in the first column of a group "
      f"({', '.join(first_col[g] for g in GROUPS)}); {len(cnt_copy)} equal the value of another cell of the sheet")
by_col = Counter(k[1] for k in unrep)
print("  not reproduced, by column: " + ", ".join(f"{c}:{n}" for c, n in sorted(by_col.items(), key=lambda t: (len(t[0]), t[0]))))

print("\n=== 2. The constant a of each group and region")
print("a is the same for every column of a group (spread of the per-column fits below 1e-15); for the artery region it equals the mean of the group's first-column values:")
a_of = {}
for k, (p, s, a, b, reg) in cell_map.items():
    a_of.setdefault((GROUP_OF[k[1]], reg), set()).add(a)
for g in GROUPS:
    v = [VAL[(r, first_col[g])] for r in RANGE["artery"] if (r, first_col[g]) in VAL]
    aa = sorted(a_of.get((g, "artery"), []))
    spread = max(aa) - min(aa) if aa else float("nan")
    print(f"  {g:26s} a_artery={aa[0]:.12f}  mean of {len(v)} first-column values={np.mean(v):.12f}  diff={aa[0] - np.mean(v):+.1e}  spread over columns={spread:.1e}")

print("\n=== 3. Stream positions used by each group (artery and trophoblast restart at position 0)")
pos = defaultdict(set)
for k, (p, s, a, b, reg) in cell_map.items():
    pos[(reg, GROUP_OF[k[1]])].add(p)
prev_end = {"artery": -1, "trophoblast": -1}
for reg in ("artery", "trophoblast"):
    order = sorted((min(pos[(reg, g)]), max(pos[(reg, g)]), g) for g in GROUPS if pos[(reg, g)])
    s = "; ".join(f"{g} {lo}-{hi}" for lo, hi, g in order)
    print(f"  {reg}: {s}")
    gaps = [(order[i][1], order[i + 1][0]) for i in range(len(order) - 1) if order[i + 1][0] != order[i][1] + 1]
    print(f"    consecutive groups, no overlap; spans between the last position of one group and the first of the next: {gaps}")
print("  number of numeric cells in each group's first column in the artery region (compare with the artery span above):")
print("   " + "; ".join(f"{g} {sum((r, first_col[g]) in VAL for r in RANGE['artery'])}" for g in GROUPS))

print("\n=== 4. The columns of a group draw the same stream positions")
for g in ("Wild Type", "Knockout", "AMD injected (E6.5-8.5)"):
    letters = [l for l, gg in COLS if gg == g]
    shared = Counter(p for k, (p, s, a, b, reg) in cell_map.items() if GROUP_OF[k[1]] == g and reg == "trophoblast")
    n_cols = len(letters)
    print(f"  {g}: trophoblast positions used by all {n_cols} columns: {sum(1 for c in shared.values() if c == n_cols)}; "
          f"by at least 2: {sum(1 for c in shared.values() if c >= 2)}; positions used at all: {len(shared)}")

print("\n=== 5. The rule applied from scratch: slice of the stream, keep 0 <= x <= 1, fill the column from its first row")
SLICES = {
    "artery": {"Wild Type": (0, 31), "Heterozygous": (31, 61), "Knockout": (61, 84), "AMD injected (E4.5-11.5)": (84, 92),
               "Vehicle Control": (92, 116), "AMD injected (E4.5-6.5)": (116, 151), "AMD injected (E6.5-8.5)": (151, 180),
               "AMD injected (E8.5-11.5)": (180, 200)},
    "trophoblast": {"Wild Type": (0, 147), "Heterozygous": (147, 221), "Knockout": (221, 230), "Vehicle Control": (230, 264),
                    "AMD injected (E4.5-11.5)": (264, 270), "AMD injected (E4.5-6.5)": (270, 307),
                    "AMD injected (E6.5-8.5)": (307, 344), "AMD injected (E8.5-11.5)": (344, 393)},
}
params = {}
shift_cols = set()
for k, (p, s, a, b, reg) in cell_map.items():
    params[(k[1], reg)] = (a, b)
    if s:
        shift_cols.add(k[1])
full_cols, deviating, dropped = 0, [], 0
for (letter, reg), (a, b) in sorted(params.items(), key=lambda t: (len(t[0][0]), t[0][0], t[0][1])):
    lo, hi = SLICES[reg][GROUP_OF[letter]]
    seq = []
    for p in range(lo, hi):
        x = a + b * z[p]
        if letter in shift_cols:          # the four columns that hold shifted cells (check 6)
            while x > 1:
                x -= 0.1
        if 0 <= x <= 1:
            seq.append((p, x))
        else:
            dropped += 1
    first = RANGE[reg][0]
    cells_here = [r for r in RANGE[reg] if (r, letter) in VAL]
    ok = sum(1 for j, r in enumerate(cells_here) if j < len(seq) and r == first + j and abs(seq[j][1] - VAL[(r, letter)]) < 1e-9)
    if ok == len(cells_here) == len(seq):
        full_cols += 1
    else:
        used = {cell_map[(r, letter)][0] for r in cells_here if (r, letter) in cell_map}
        absent = [p for p, _ in seq if p not in used]
        deviating.append(f"{letter} ({reg}): sheet has {len(cells_here)} cells, rule gives {len(seq)}; "
                         f"valid draws absent from the sheet at positions {absent}; "
                         f"cells that are not draws: {sum(1 for r in cells_here if (r, letter) not in cell_map)}")
print(f"  {full_cols} of {len(params)} column-regions are reproduced completely by the rule: same cells, same order, from the first row down.")
print(f"  draws left out because they fall outside [0, 1]: {dropped} (over all column-regions)")
print("  the other column-regions:")
for d in deviating:
    print("    " + d)

print("\n=== 6. Cells above 1 reduced by a multiple of 0.1")
shifted = sorted(((k, v) for k, v in cell_map.items() if v[1]), key=lambda t: (len(t[0][1]), t[0][1], t[0][0]))
for (row, letter), (p, s, a, b, reg) in shifted:
    x = a + b * z[p]
    txt = [r for r in rows if int(r[0]) == row][0][2 + [l for l, _ in COLS].index(letter)]
    print(f"  {letter}{row}: draw {x:.6f} -> published {VAL[(row, letter)]!r} (draw minus {s} x 0.1); printed with {len(txt.split('.')[1])} decimals")
normal_dec = Counter(len(t.split(".")[1]) for r in rows for t in r[2:] if t and (int(r[0]), None) is not None and "." in t)
print(f"  for comparison, decimals printed over the whole sheet: " + ", ".join(f"{d}: {n}" for d, n in sorted(normal_dec.items())))

print("\n=== 7. Columns per group against the figure legends (Extended Data Fig 4 / Fig 3: implantation sites)")
legend = {"Wild Type": 9, "Heterozygous": 11, "Knockout": 18, "Vehicle Control": 6, "AMD injected (E4.5-11.5)": 10,
          "AMD injected (E4.5-6.5)": 14, "AMD injected (E6.5-8.5)": 13, "AMD injected (E8.5-11.5)": 11}
for g in GROUPS:
    n = sum(1 for _, gg in COLS if gg == g)
    print(f"  {g:26s} columns in the sheet: {n:2d}   n in legend: {legend[g]}")

print("\n=== 8. Overlap of the artery and trophoblast distributions (kernel density, Bhattacharyya coefficient)")
print("  Methods: 'Spatial distributions of arteries and trophoblasts were modeled using Kernel Density Estimates ... the Bhattacharyya coefficient (BC)'.")
print("  This check uses a Gaussian KDE with Scott's bandwidth on [0, 1]; the authors' settings are not known, so only the pattern is meaningful.")
grid = np.linspace(0, 1, 2001)


def kde(v):
    v = np.asarray(v)
    h = v.std(ddof=1) * len(v) ** (-0.2)
    d = np.exp(-0.5 * ((grid[:, None] - v[None, :]) / h) ** 2).sum(1)
    return d / np.trapezoid(d, grid) if hasattr(np, "trapezoid") else d / np.trapz(d, grid)


def bc(a_vals, t_vals):
    pa, pt = kde(a_vals), kde(t_vals)
    integ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    return float(integ(np.sqrt(pa * pt), grid))


for g in GROUPS:
    letters = [l for l, gg in COLS if gg == g]
    out = []
    for label, ls in (("all columns", letters), ("first column only", letters[:1])):
        a_vals = [VAL[(r, l)] for l in ls for r in RANGE["artery"] if (r, l) in VAL]
        t_vals = [VAL[(r, l)] for l in ls for r in RANGE["trophoblast"] if (r, l) in VAL]
        out.append(f"{label}: BC={bc(a_vals, t_vals):.3f} (n artery {len(a_vals)}, n trophoblast {len(t_vals)})")
    print(f"  {g:26s} " + " | ".join(out))

print("\n=== 9. Repeated values")
rep = {v: n for v, n in vals_seen.items() if n > 1}
print(f"  {len(VAL)} numeric cells hold {len(vals_seen)} distinct values; {len(rep)} values occur more than once ({sum(rep.values())} cells).")
where = defaultdict(list)
for k, v in VAL.items():
    if v in rep:
        where[v].append(k)
both = sum(1 for v, ks in where.items() if all(k in cell_map for k in ks))
print(f"  {both} of these values are repeated only among cells that recipe.csv reproduces; "
      f"the other {len(rep) - both} involve at least one cell that is not reproduced.")

print("\n=== 10. The cells that recipe.csv does not reproduce")
by_val = defaultdict(list)
for k, v in VAL.items():
    by_val[v].append(k)
tot_copy = 0
for letter in sorted({k[1] for k in unrep}, key=lambda t: (len(t), t)):
    ks = sorted((k for k in unrep if k[1] == letter), key=lambda k: k[0])
    rr = [k[0] for k in ks]
    of_repro = [k for k in ks if any(o in cell_map for o in by_val[VAL[k]])]
    same_row = [k for k in of_repro if any(o in cell_map and o[0] == k[0] for o in by_val[VAL[k]])]
    elsewhere = [k for k in ks if len(by_val[VAL[k]]) > 1 and k not in of_repro]
    tot_copy += len(of_repro)
    print(f"  {letter} ({GROUP_OF[letter]}): {len(ks)} cells, rows {rr[0]}-{rr[-1]}; equal to a reproduced cell elsewhere: {len(of_repro)} "
          f"(same row, another column: {len(same_row)}); equal to another non-reproduced cell: {len(elsewhere)}")
print(f"  in all, {tot_copy} of the {len(unrep)} non-reproduced cells repeat the value of a cell that is reproduced.")
