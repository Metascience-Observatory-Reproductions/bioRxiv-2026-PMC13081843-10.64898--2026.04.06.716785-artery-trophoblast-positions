# Reproducing data in "3D imaging of the pregnant uterus reveals an extensively invasive mouse placenta and early CXCL12-CXCR4 requirement" with a random number generator

**Summary**

- **5,542 of the 5,810 numeric cells** of the sheet `Fig_3C+D_Extended_4B` (supplementary file `media-6.xlsx`) equal `a + b × z`, where `z` are the standard-normal draws of NumPy's legacy generator seeded with 42. The largest difference is 4.4e-15 (`python replay.py`).
- `a` is one constant per treatment group and region (artery or trophoblast), `b` one constant per column. Draws outside [0, 1] are absent from the sheet. The groups take consecutive stretches of one stream: artery draws 0–199, trophoblast draws 0–392.
- The paper presents the sheet's positions as measurements: arteries and trophoblasts "quantified in tissue sections by measuring their relative distance from the placental border (0) to myometrium (1)". It does not say that any values were generated.
- For the artery region, `a` equals the mean of the group's first column to within 1e-15 in 7 of 8 groups, and that first column (200 cells in all) is not reproduced.
- 268 cells are not reproduced (see *Not explained*).

## Paper

Zwierzynski J. B., Moufarrej M. N., Red-Horse K. "3D imaging of the pregnant uterus reveals an
extensively invasive mouse placenta and early CXCL12-CXCR4 requirement." *bioRxiv* 2026 (preprint,
posted 9 April 2026). [doi:10.64898/2026.04.06.716785](https://doi.org/10.64898/2026.04.06.716785) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13081843).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`media-6.xlsx` is the paper's "Supplement 6"; the article lists it without a caption. Its sheet
`Fig_3C+D_Extended_4B` (178 rows × 94 columns, transcribed in the csv of this repository) has one
header row of group names (Wild Type, Heterozygous, Knockout, Vehicle Control and four AMD groups).
Rows 2–36 are labelled `artery` and rows 37–178 `trophoblast`; each column holds numbers between 0 and 1.

What the paper says about such values:
- Results: "Artery and trophoblast localizations were quantified in tissue sections by measuring their relative distance from the placental border (0) to myometrium (1) (Extended Data 4a)."
- Figure 3 legend, panel c: "Trophoblast and artery positions relative to the placenta-myometrium distance."
- Extended Data Fig 4, panel a: "Schematic for 2D quantification of relative position of arteries and trophoblasts within the uterine wall."
- Methods: "Spatial distributions of arteries and trophoblasts were modeled using Kernel Density Estimates."
- Data Availability: "Any additional information required to reanalyze the data reported or replicate experiments performed in this paper is available from the lead contact upon request."
- Code Availability: "All computational analyses were performed using Python 3.12.2 and are available on GitHub at https://github.com/james-b-z/CXCL12-placenta"

The legends give the number of implantation sites per group (9, 11, 18, 6, 10, 14, 13 and 11). The
sheet has 9, 11, 18, 6, 11, 14, 13 and 11 columns per group, so a column plausibly corresponds to an
implantation site. The article contains no sentence saying that values were simulated, generated or resampled.

## Finding

```python
import numpy as np
z = np.random.RandomState(42).standard_normal(393)       # artery uses z[0:200], trophoblast z[0:393]
# for each group, region, column (a: per group and region; b: per column; stretch: per group and region)
x = a + b * z[start:stop]
x = x[(x >= 0) & (x <= 1)]                                # other draws do not appear in the sheet
column[first_row:first_row + len(x)] = x                  # filled from the first row of the region
```

- **Reproduced:** 1,901 artery cells and 3,641 trophoblast cells. Per group (cells): Wild Type 1,393; Heterozygous 986; Knockout 453; Vehicle Control 254; AMD E4.5–11.5 146; AMD E4.5–6.5 871; AMD E6.5–8.5 757; AMD E8.5–11.5 682.
- **Same draws in every column of a group.** Columns of a group use the same stream positions with different `b`, so their values are affine images of one another (for Wild Type, 116 trophoblast positions are used by all 9 columns). Column lengths differ because the number of draws inside [0, 1] depends on `b`.
- **Stretches.** Artery: Wild Type 0–30, Heterozygous 31–60, Knockout 61–83, AMD E4.5–11.5 84–91, Vehicle Control 92–115, AMD E4.5–6.5 116–150, AMD E6.5–8.5 151–179, AMD E8.5–11.5 180–199. The stretch length equals the number of values in the group's first column (31, 30, 23, 8, 24, 35, 29, 20). Trophoblast: consecutive stretches 0–146, 147–220, 221–229, 230–263, 264–269, 270–306, 307–343, 344–392, in that group order for Wild Type, Heterozygous, Knockout, Vehicle Control and the four AMD groups.
- **Rule applied from scratch** (stretch, `a`, `b`, keep [0, 1], fill from the top): 171 of 175 column-regions are reproduced completely, same cells in the same order.
- **Twelve cells** (columns L, W, BF, BT) hold the draw reduced by 0.1 or a multiple of it, when the draw was above 1.
- `a` and `b` were fitted to the sheet; they are listed with every run of cells in `recipe.csv`. With them, every cell agrees to within 4.4e-15.

Run `python replay.py` (NumPy only). It regenerates all cells of `recipe.csv`, writes `compare.csv` and exits non-zero on any mismatch. Its last line is:

    5542 of 5542 cells reproduced.

## Published vs generated values

First cells of five columns (full table, 5,542 pairs, in `compare.csv`; `pos.` is the stream position; values shown to 10 decimals). Artery row 6 of Knockout [W] is one of the twelve cells above 1 reduced by 0.1.

<table>
<tr><th rowspan="2">region, sheet row</th><th colspan="3">Wild Type [C]</th><th colspan="3">Heterozygous [L]</th><th colspan="3">Knockout [W]</th><th colspan="3">AMD E4.5–6.5 [BF]</th><th colspan="3">AMD E8.5–11.5 [CG]</th></tr>
<tr><th>pos.</th><th>published</th><th>generated</th><th>pos.</th><th>published</th><th>generated</th><th>pos.</th><th>published</th><th>generated</th><th>pos.</th><th>published</th><th>generated</th><th>pos.</th><th>published</th><th>generated</th></tr>
<tr><td>artery 2</td><td>0</td><td>0.6070738713</td><td>0.6070738713</td><td>31</td><td>0.9476375635</td><td>0.9476375635</td><td>61</td><td>0.8368328123</td><td>0.8368328123</td><td>116</td><td>0.7491661264</td><td>0.7491661264</td><td>180</td><td>0.5987674930</td><td>0.5987674930</td></tr>
<tr><td>artery 3</td><td>1</td><td>0.4103457680</td><td>0.4103457680</td><td>32</td><td>0.5188165075</td><td>0.5188165075</td><td>62</td><td>0.7166325652</td><td>0.7166325652</td><td>117</td><td>0.5319836421</td><td>0.5319836421</td><td>181</td><td>0.1686203810</td><td>0.1686203810</td></tr>
<tr><td>artery 6</td><td>4</td><td>0.3806375544</td><td>0.3806375544</td><td>35</td><td>0.1766155072</td><td>0.1766155072</td><td>65</td><td>0.9381377687</td><td>0.9381377687</td><td>120</td><td>0.9073163968</td><td>0.9073163968</td><td>184</td><td>0.3524465192</td><td>0.3524465192</td></tr>
<tr><td>trophoblast 37</td><td>0</td><td>0.2491654762</td><td>0.2491654762</td><td>147</td><td>0.0046965568</td><td>0.0046965568</td><td>221</td><td>0.0124702959</td><td>0.0124702959</td><td>270</td><td>0.1730635501</td><td>0.1730635501</td><td>344</td><td>0.1428451350</td><td>0.1428451350</td></tr>
<tr><td>trophoblast 38</td><td>1</td><td>0.1772437858</td><td>0.1772437858</td><td>148</td><td>0.2757969393</td><td>0.2757969393</td><td>222</td><td>0.0533831543</td><td>0.0533831543</td><td>272</td><td>0.1558324917</td><td>0.1558324917</td><td>345</td><td>0.2327795712</td><td>0.2327795712</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Coverage.** The sheet has 5,810 numeric cells; 5,542 are reproduced. In the trophoblast region 3,641 of 3,674 are reproduced; in the artery region 1,901 of 2,136.
2. **`a` is the mean of each group's first column.** In the artery region, `a` equals the mean of the group's first-column values: Wild Type 0.453182613160, Heterozygous 0.522642057260, Knockout 0.861071800790, AMD E4.5–11.5 0.910155044802, E4.5–6.5 0.755814285714, E6.5–8.5 0.537162817241, E8.5–11.5 0.417270000000 (differences at most 2.2e-16). Vehicle Control does not follow this: `a` = 0.419879619925, the first-column mean 0.367160705022.
3. **Consecutive, non-overlapping stretches** with no gaps between groups (artery 0–199, trophoblast 0–392); each region restarts at position 0.
4. **Draws left out.** 632 draws fall outside [0, 1] and do not appear; in 3 column-regions (J, CO, CP) a valid draw is also absent (check 5).
5. **Shifted cells.** The twelve reduced cells (check 6) are stored with 13–14 decimals; most other cells have 15–17.
6. **Column counts** match the legends' implantation-site counts for 7 of 8 groups (AMD E4.5–11.5: 11 columns, legend 10).
7. **Overlap statistic** (check 8). The Methods compute a Bhattacharyya coefficient from kernel density estimates. With a Gaussian KDE (Scott bandwidth, authors' settings unknown) on all columns of a group, the coefficient is 0.825 for Wild Type, 0.848 Heterozygous, 0.006 Knockout, 0.820 Vehicle, 0.000 AMD E4.5–11.5, 0.042 E4.5–6.5, 0.476 E6.5–8.5, 0.901 E8.5–11.5. The text reports an overlap of "approximately 60%" for Cxcl12 +/+ and +/KO, "absent" for knockout and "1–6%" for the early AMD window. Knockout and early-window values agree with the text under this method; the 60% does not. Restricting to the first column gives 0.895, 0.929, 0.000, 0.900, 0.000, 0.203, 0.659 and 0.971.
8. **Other sheets.** `screen/scan_other_sheets.py` finds no seed-42 run in the other 13 sheets (normal or uniform stream, windows of 6 cells along columns and rows; `screen/other_sheets_scan.txt`). The original screen tested 776 sequences from `media-6.xlsx` and reported only this sheet (`screen/run_meta_original_screen.json`).

## Technical notes

- The generator is `numpy_legacy:normal:even`: `np.random.RandomState(42).standard_normal(n)`, which uses the legacy polar (Box–Muller) method and a cached second value. Positions count normal draws from 0, without an offset.
- The tolerance in `replay.py` is 1e-12; it is a tolerance on floating-point arithmetic, since the sheet stores full double precision.

## Not explained

- **268 cells are not reproduced.** 200 are the artery cells of each group's first column (B 31, K 30, V 23, AN 24, AT 8, BE 35, BS 29, CF 20); 27 are the Vehicle Control trophoblast cells in AN; 6 are Knockout trophoblast cells in AL (rows 37–42); 8 are artery cells in AO (rows 22–29); 27 are artery cells in CB (rows 2–28). Check 10: 75 of them repeat the value of a reproduced cell (AN 49 in the same row of another column, AO 8, CB 18); AT's 8 values repeat within the column.
- **Possible readings, none checked.** The first-column artery values may be measurements, with the other columns generated around their mean; or the sheet may be an expansion of group summaries for plotting. The paper describes neither.
- **Absent draws.** The draw at position 142 (trophoblast column J) and at position 188 (artery columns CO and CP) lies inside [0, 1] but has no cell; AO has 8 extra cells that are not draws.
- **Why `a` takes its values** for trophoblast (e.g. 0.1929044782 for Wild Type) and why Vehicle Control differs is not known.

## Open checks

- The authors' code (GitHub link above) was not downloaded; it may show how the sheet was written.
- The figures (Fig 3c, Extended Data Fig 4b) were not compared with these cells.
- No earlier version (thesis, other preprint) was searched for.
- The bootstrap and KDE settings are unknown, so check 7 cannot confirm the reported percentages.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match; it does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Heterozygous' | `np.random.seed(42)`, then `np.random.normal(0.1989956486, 0.1471453813, 189)` | — | 147–188 | 42 of 42 |
| F1B2 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Heterozygous' | `np.random.seed(42)`, then `np.random.normal(0.19899564865, 0.16654181793, 189)` | — | 148–188 | 41 of 41 |
| F1B3 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E8.5-11.5)' | `np.random.seed(42)`, then `np.random.normal(0.2030972653, 0.1279134405, 382)` | — | 344–381 | 38 of 38 |
| F1B4 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E6.5-8.5)' | `np.random.seed(42)`, then `np.random.normal(0.1457734973, 0.0856938915, 344)` | — | 307–343 | 37 of 37 |
| F1B5 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.1929044782, 0.1132663478, 147)` | — | 111–146 | 36 of 36 |
| F1B6 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.1929044782, 0.1032268306, 74)` | — | 38–73 | 36 of 36 |
| F1B7 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E8.5-11.5)' | `np.random.seed(42)`, then `np.random.normal(0.2030972653, 0.1424374302, 382)` | — | 347–381 | 35 of 35 |
| F1B8 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E8.5-11.5)' | `np.random.seed(42)`, then `np.random.normal(0.2030972653, 0.1447747576, 382)` | — | 348–381 | 34 of 34 |
| F1B9 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.19290447824, 0.10708818336, 142)` | — | 111–141 | 31 of 31 |
| F1B10 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Heterozygous' | `np.random.seed(42)`, then `np.random.normal(0.1989956486, 0.1341029498, 221)` | — | 190–220 | 31 of 31 |
| F1B11 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.1929044782, 0.1132663478, 110)` | — | 80–109 | 30 of 30 |
| F1B12 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Heterozygous' | `np.random.seed(42)`, then `np.random.normal(0.52264205726, 0.26410739064, 61)` | — | 32–60 | 29 of 29 |
| F1B13 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E6.5-8.5)' | `np.random.seed(42)`, then `np.random.normal(0.5371628172, 0.2420026002, 179)` | — | 151–178 | 28 of 28 |
| F1B14 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E8.5-11.5)' | `np.random.seed(42)`, then `np.random.normal(0.20309726531, 0.22242984445, 382)` | — | 356–381 | 26 of 26 |
| F1B15 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Vehicle Control' | `np.random.seed(42)`, then `np.random.normal(0.1904028525, 0.1182213682, 262)` | — | 237–261 | 25 of 25 |
| F1B16 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.1929044782, 0.1132663478, 74)` | — | 50–73 | 24 of 24 |
| F1B17 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.1929044782, 0.1032268306, 37)` | — | 14–36 | 23 of 23 |
| F1B18 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Heterozygous' | `np.random.seed(42)`, then `np.random.normal(0.5226420573, 0.2834323217, 61)` | — | 38–60 | 23 of 23 |
| F1B19 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.1929044782, 0.1132663478, 37)` | — | 15–36 | 22 of 22 |
| F1B20 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Heterozygous' | `np.random.seed(42)`, then `np.random.normal(0.1989956486, 0.206806145, 182)` | — | 161–181 | 21 of 21 |
| F1B21 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E4.5-6.5)' | `np.random.seed(42)`, then `np.random.normal(0.0837654108, 0.0619578119, 307)` | — | 286–306 | 21 of 21 |
| F1B22 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E8.5-11.5)' | `np.random.seed(42)`, then `np.random.normal(0.41727, 0.2703076396, 200)` | — | 180–199 | 20 of 20 |
| F1B23 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.1929044782, 0.1281969118, 130)` | — | 111–129 | 19 of 19 |
| F1B24 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E8.5-11.5)' | `np.random.seed(42)`, then `np.random.normal(0.2030972653, 0.2558268809, 379)` | — | 360–378 | 19 of 19 |
| F1B25 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Vehicle Control' | `np.random.seed(42)`, then `np.random.normal(0.4198796199, 0.2824834802, 110)` | — | 92–109 | 18 of 18 |
| F1B26 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E6.5-8.5)' | `np.random.seed(42)`, then `np.random.normal(0.1457734973, 0.1204388693, 325)` | — | 307–324 | 18 of 18 |
| F1B27 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E6.5-8.5)' | `np.random.seed(42)`, then `np.random.normal(0.1457734973, 0.1204388693, 344)` | — | 325–343 | 18 of 18 |
| F1B28 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E6.5-8.5)' | `np.random.seed(42)`, then `np.random.normal(0.1457734973, 0.1490138869, 344)` | — | 326–343 | 18 of 18 |
| F1B29 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Vehicle Control' | `np.random.seed(42)`, then `np.random.normal(0.1904028525, 0.133805094, 254)` | — | 237–253 | 17 of 17 |
| F1B30 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E6.5-8.5)' | `np.random.seed(42)`, then `np.random.normal(0.1457734973, 0.1713877829, 324)` | — | 307–323 | 17 of 17 |
| F1B31 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.4531826132, 0.3098185489, 31)` | — | 15–30 | 16 of 16 |
| F1B32 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Heterozygous' | `np.random.seed(42)`, then `np.random.normal(0.1989956486, 0.1471453813, 221)` | — | 205–220 | 16 of 16 |
| F1B33 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.1929044782, 0.2265326956, 95)` | — | 80–94 | 15 of 15 |
| F1B34 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E4.5-6.5)' | `np.random.seed(42)`, then `np.random.normal(0.7558142857, 0.1828189772, 151)` | — | 136–150 | 15 of 15 |
| F1B35 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E4.5-6.5)' | `np.random.seed(42)`, then `np.random.normal(0.0837654108, 0.0564660967, 285)` | — | 270–284 | 15 of 15 |
| F1B36 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E6.5-8.5)' | `np.random.seed(42)`, then `np.random.normal(0.1457734973, 0.2002120919, 322)` | — | 307–321 | 15 of 15 |
| F1B37 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Heterozygous' | `np.random.seed(42)`, then `np.random.normal(0.1989956486, 0.1471453813, 204)` | — | 190–203 | 14 of 14 |
| F1B38 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Vehicle Control' | `np.random.seed(42)`, then `np.random.normal(0.4198796199, 0.2893733212, 110)` | — | 96–109 | 14 of 14 |
| F1B39 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'AMD injected (E4.5-6.5)' | `np.random.seed(42)`, then `np.random.normal(0.0837654108, 0.1077390023, 300)` | — | 286–299 | 14 of 14 |
| F1B40 | media-6.xlsx [Fig_3C+D_Extended_4B], column 'Wild Type' | `np.random.seed(42)`, then `np.random.normal(0.1929044782, 0.2265326956, 13)` | — | 0–12 | 13 of 13 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `bioRxiv-2026-PMC13081843-10.64898--2026.04.06.716785-artery-trophoblast-positions.csv` | the sheet `Fig_3C+D_Extended_4B`, transcribed; columns named `<header> [<Excel letter>]` |
| `recipe.csv` | per run of cells: column, group, region, `a`, `b`, first sheet row, first stream position, number of cells, shift in steps of 0.1 |
| `replay.py` | regenerates the cells (NumPy only), writes `compare.csv`, exits non-zero on a mismatch |
| `compare.csv` | published, generated and difference for each of the 5,542 cells |
| `checks.py` | the supporting observations |
| `screen/` | scan of the other sheets (`scan_other_sheets.py`, its output) and the original screen's metadata |
| `requirements.txt`, `.gitignore` | `numpy`; `sources/` is not committed |
| `sources/` | the supplementary workbook as downloaded (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "Grant support: K.R.-H, NIH/NHLBI (R01-HL128503 and R01-HL171326), Stanford Dunlevie Maternal-Fetal Medicine Center Seed Grant, they are an HHMI investigator; J.B.Z, NIGMS, NIH (T32GM007276) and NSF-GRFP (DGE-1656518); M.N.M. is a Stanford Science Fellow and is supported with K.R.-H in part by grant number GV673607342 from Coefficient Giving."
