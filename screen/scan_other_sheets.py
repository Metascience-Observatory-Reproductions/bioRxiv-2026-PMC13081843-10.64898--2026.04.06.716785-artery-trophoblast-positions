"""Look for seed-42 runs in the other 13 sheets of media-6.xlsx (needs pandas and openpyxl; not part of requirements.txt).

For every column and every row of every sheet other than Fig_3C+D_Extended_4B, every window of 6 consecutive numeric
cells is compared with every window of 6 consecutive draws of RandomState(42).standard_normal and
RandomState(42).random_sample (first 6000 draws); a hit is |correlation| > 1 - 1e-9 (an affine image).
Run from the repository root:  python screen/scan_other_sheets.py > screen/other_sheets_scan.txt
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as sw

XLSX = Path(__file__).resolve().parent.parent / "sources" / "media-6.xlsx"
W = 6
streams = {"normal, seed 42": np.random.RandomState(42).standard_normal(6000),
           "uniform, seed 42": np.random.RandomState(42).random_sample(6000)}


def prep(z):
    zw = sw(z, W)
    zc = zw - zw.mean(1, keepdims=True)
    return zc / np.linalg.norm(zc, axis=1, keepdims=True)


prepared = {k: prep(v) for k, v in streams.items()}
xl = pd.ExcelFile(XLSX)
total_hits = 0
for sheet in xl.sheet_names:
    if sheet == "Fig_3C+D_Extended_4B":
        continue
    df = xl.parse(sheet, header=None)
    hits = cells = windows = 0
    cells = int(np.isfinite(pd.to_numeric(df.stack(), errors="coerce").values.astype(float)).sum())
    for axis, frame in (("column", df), ("row", df.T)):
        for c in range(frame.shape[1]):
            col = pd.to_numeric(frame[c], errors="coerce").values.astype(float)
            for r in range(0, len(col) - W + 1):
                w = col[r:r + W]
                if not np.isfinite(w).all():
                    continue
                wc = w - w.mean()
                n = np.linalg.norm(wc)
                if n < 1e-12:
                    continue
                windows += 1
                for name, pz in prepared.items():
                    cor = np.abs(pz @ (wc / n))
                    if cor.max() > 1 - 1e-9:
                        hits += 1
                        print(f"HIT {sheet} {axis} {c} offset {r} {name} position {int(cor.argmax())}")
                        break
    total_hits += hits
    print(f"{sheet}: shape {df.shape}, numeric cells {cells}, windows tested {windows}, hits {hits}")
print(f"total hits in the other sheets: {total_hits}")
sys.exit(0)
