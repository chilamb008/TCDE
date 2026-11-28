# Contributing to TCED

Thank you for your interest in contributing to the Tamil Computing
Ecosystem Dataset.

## Reporting a new resource, institution, or relationship

This dataset is versioned and its canonical files are checksum-locked
(see `REPRODUCIBILITY.md`). To propose an addition or correction:

1. Open an issue describing the resource/institution/relationship,
   including a verifiable source (repository URL, hub listing, paper, or
   equivalent).
2. Do not edit `resources.csv`, `institutions.csv`, or `relationships.csv`
   directly in a pull request — the maintainer will incorporate accepted
   changes into the next versioned release (e.g. v1.2) with updated
   checksums, so that every published table/figure remains traceable to a
   specific, frozen dataset version.
3. Corrections to coded fields (license, maintenance, documentation,
   standardization) should cite the evidence for the proposed value.

## Reporting issues with the analysis pipeline

Bug reports and pull requests against `analysis.py` or
`TCED_Analysis.ipynb` are welcome. Please include:

- The exact command/cell that produced unexpected output
- The relevant lines of `output/validation_report.txt`
- Python version and `requirements.txt` versions in use

## Code style

Follow the existing structure of `analysis.py` (one function per analysis
module, deterministic output, no in-place modification of input files).

## Maintainer contact

TODO: maintainer contact details to be added by the author before release.
