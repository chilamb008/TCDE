# TCED v1.1 — Tamil Computing Ecosystem Dataset

Reproducible dataset and analysis package accompanying the manuscript
*"[Manuscript title — to be finalised by author]"*, prepared for submission
to *Language Resources and Evaluation* (Springer).

## Contents

| Path | Description |
|---|---|
| `resources.csv`, `institutions.csv`, `relationships.csv` | Canonical, checksum-verified source data (frozen; do not modify) |
| `analysis.py` | Standalone analysis script — source of truth |
| `TCED_Analysis.ipynb` | Colab-compatible notebook version of the same analysis |
| `requirements.txt` | Python dependencies |
| `output/tables/` | 13 publication-ready CSV tables |
| `output/figures/` | 8 publication-ready figures (PNG, 300 DPI + vector PDF) |
| `output/validation_report.txt` | Dataset integrity/checksum validation report |
| `manuscript/` | Manuscript files for journal submission |
| `DATA_DICTIONARY.md` | Field-level definitions for all three source CSVs |
| `REPRODUCIBILITY.md` | Step-by-step instructions to regenerate every table and figure |
| `CITATION.cff` | Machine-readable citation metadata |
| `LICENSE` | Repository license |
| `CONTRIBUTING.md` | Guidelines for contributing |
| `CODE_OF_CONDUCT.md` | Community conduct standards |
| `RELEASE_NOTES.md` | Version history |

## Canonical Dataset

| File | Rows | MD5 checksum |
|---|---|---|
| `resources.csv` | 38 | `22d5134bf947bd602ae340b456b5bf6c` |
| `institutions.csv` | 18 | `d114169ea90f0620f6e4961e063aae8d` |
| `relationships.csv` | 5 | `6438cd7af406d33a8b0489059d9ee202` |

`analysis.py` verifies these checksums automatically and refuses to run if any
file has been altered. See `REPRODUCIBILITY.md` for full run instructions.

## Six Locked Ecosystem Indicators

| Indicator | Rate |
|---|---|
| Repository Coverage | 63.2% (24/38) |
| License Rate | 65.0% (13/20, resources with determinable licence status) |
| Standardization Rate | 15.8% (6/38) |
| Active Maintenance Rate | 57.1% (12/21, resources with determinable maintenance status) |
| Resource Reuse Rate | 2.6% (1/38, "Depends on" relationships only) |
| Network Density | 0.4% (5/1,406 possible directed edges) |

## Manuscript Status

The `manuscript/` folder contains the Springer *Language Resources and
Evaluation* formatted draft. The **Results**, **Discussion**, **Data
Availability Statement**, table captions, and figure captions are complete
and derived directly from the files in this repository. The
**Introduction**, **Related Work**, **Methods** (beyond what is documented
in `REPRODUCIBILITY.md`), and **References** sections are placeholders —
no literature review or citation search has been performed as part of this
package, and those sections must be authored and verified before
submission.

## License

See `LICENSE`. Author to confirm the intended license before public release
(a placeholder is used below).

## Citation

See `CITATION.cff`.
