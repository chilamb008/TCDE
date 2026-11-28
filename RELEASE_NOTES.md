# Release Notes

## v1.1 (current)

- Canonical dataset frozen at 38 resources, 18 institutions, 5
  relationships, with MD5 checksums recorded in `README.md` and
  `REPRODUCIBILITY.md`.
- `analysis.py` / `TCED_Analysis.ipynb` validate checksums and row counts
  before running and abort on any mismatch.
- Nine analysis modules produce 13 tables and 8 figures (PNG + PDF,
  Okabe-Ito colorblind-safe palette).
- Six locked ecosystem indicators computed: Repository Coverage, License
  Rate, Standardization Rate, Active Maintenance Rate, Resource Reuse
  Rate, Network Density.
- Structural integrity checks (duplicate IDs, orphaned foreign keys,
  Boolean-field violations) confirmed clean — see
  `output/validation_report.txt`.

## v1.0

- TODO: v1.0 history not provided in this conversation — to be completed
  by the author if a prior version exists, rather than inferred here.
