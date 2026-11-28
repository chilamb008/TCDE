# Reproducibility Guide — TCED v1.1

This package reproduces every descriptive statistic, table, and figure used
in the manuscript directly and exclusively from the three frozen, canonical
CSV files. All computations are deterministic given the frozen input;
rerunning the script produces identical output every time.

## Option A — Google Colab

1. Go to colab.research.google.com and upload `TCED_Analysis.ipynb`.
2. Run the first cell — it installs dependencies automatically.
3. When prompted, upload the three canonical CSV files (`resources.csv`,
   `institutions.csv`, `relationships.csv`).
4. Run all remaining cells in order (Runtime → Run all).
5. All tables and figures are generated inline and saved to
   `output/tables/` and `output/figures/` within the Colab session. Use the
   Colab file browser (folder icon, left sidebar) to download the `output/`
   folder if needed.

## Option B — Local

1. Ensure Python 3.9+ is installed.
2. In this folder, install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Confirm the three CSV files are in the same directory as `analysis.py`.
4. Run:
   ```
   python3 analysis.py
   ```
5. Output appears in `output/tables/` (13 CSV files), `output/figures/`
   (8 figures, each as PNG at 300 DPI and as a vector PDF), and
   `output/validation_report.txt`.

## What the script does

1. Validates the three CSV files against known MD5 checksums and row
   counts; aborts if the dataset has been altered.
2. Checks structural integrity: duplicate IDs, orphaned foreign keys,
   invalid Boolean-field values.
3. Runs nine analysis modules: dataset overview, category distribution,
   repository/hub/API/package availability, licensing, documentation,
   maintenance, standardization, relationships/network, and institutions.
4. Computes the six locked ecosystem indicators: Repository Coverage,
   License Rate, Standardization Rate, Active Maintenance Rate, Resource
   Reuse Rate, Network Density.
5. Exports every result as a publication-ready CSV table and, where
   applicable, a publication-ready figure (PNG + PDF, Okabe-Ito
   colorblind-safe palette).
6. Verifies its own output at the end, listing any missing expected file
   rather than silently succeeding.

## Canonical dataset checksums

| File | Rows | MD5 |
|---|---|---|
| `resources.csv` | 38 | `22d5134bf947bd602ae340b456b5bf6c` |
| `institutions.csv` | 18 | `d114169ea90f0620f6e4961e063aae8d` |
| `relationships.csv` | 5 | `6438cd7af406d33a8b0489059d9ee202` |

## Verifying this release matches the manuscript

`output/validation_report.txt` in this repository is the report generated
from the checksums above and should read "All structural integrity checks
passed. Dataset is clean." Every number cited in the manuscript's Results
section traces to a file under `output/tables/` or `output/figures/`
produced by this exact process — no number in the manuscript was computed
outside this pipeline.

## Known open item

No input file is ever written to by any part of this package, and no
imputation of UNKNOWN/placeholder values occurs at any stage — this is a
deliberate design choice documented in `DATA_DICTIONARY.md`, not a gap to
close before release.
