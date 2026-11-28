# Data Dictionary — TCED v1.1

Field-level definitions for the three canonical, checksum-verified source
files. All coded values below are taken directly from the label mappings
in `analysis.py` (the source of truth); nothing here is inferred beyond
that script.

## `resources.csv` (38 rows)

| Field | Type | Description |
|---|---|---|
| `resource_id` | string | Unique identifier, e.g. `tc_0001` |
| `resource_name` | string | Human-readable resource name |
| `category` | coded int | See **Category codes** below |
| `institution_id` | string | Foreign key into `institutions.csv` (`inst_9999` = UNKNOWN/Not Verified) |
| `year` | int | Year of creation/release (`9999` = unknown) |
| `repository_present` | boolean (0/1) | Source-code repository identifiable |
| `hub_present` | boolean (0/1) | Listed on a model/dataset hub |
| `api_documented` | boolean (0/1) | Documented API access exists |
| `package_documented` | boolean (0/1) | Distributed as a documented installable package |
| `license_code` | coded int | See **License codes** below |
| `documentation_score` | coded int | See **Documentation codes** below |
| `maintenance_status` | coded int | See **Maintenance codes** below |
| `standard_format_used` | coded int | See **Standardization codes** below |
| `verification_confidence` | coded int (0/1/2) | 0 = not verified, 1 = single source, 2 = multiple sources |

### Category codes
| Code | Label |
|---|---|
| 1 | Corpus |
| 2 | Treebank |
| 3 | Morphological Analyzer |
| 4 | Tokenizer |
| 5 | POS Tagger |
| 6 | NER model/dataset |
| 7 | OCR |
| 8 | Speech Corpus |
| 9 | ASR *(a substantive taxonomy value, not a missing-data marker)* |
| 10 | TTS |
| 11 | Lexicon/Dictionary |
| 12 | WordNet/Ontology |
| 13 | Embedding/LLM |
| 14 | Benchmark/Evaluation Set |
| 15 | Software Library/Toolkit |
| 99 | Uncategorized |

### License codes
| Code | Label |
|---|---|
| 0 | Unstated |
| 1 | Permissive Open |
| 2 | Copyleft |
| 3 | Proprietary |
| 4 | Research-only/Restricted |
| 5 | Public Domain |
| 6 | Mixed |
| 9 | UNKNOWN |

### Maintenance codes
| Code | Label |
|---|---|
| 0 | Inactive >36mo |
| 1 | 13–36mo |
| 2 | Active ≤12mo |
| 3 | Active, multi-contributor <6mo |
| 9 | UNKNOWN |

### Standardization codes
| Code | Label |
|---|---|
| 0 | No standard |
| 1 | One standard |
| 2 | Multiple standards |
| 3 | Extends international standard |

### Documentation codes
| Code | Label |
|---|---|
| 0 | No documentation |
| 1 | README only |
| 2 | README + install + example |
| 3 | Comprehensive/API reference |
| 9 | UNKNOWN |

## `institutions.csv` (18 rows)

| Field | Type | Description |
|---|---|---|
| `institution_id` | string | Unique identifier, e.g. `inst_0001` (`inst_9999` = UNKNOWN/Not Verified) |
| `institution_name` | string | Institution name |
| `institution_type` | coded int | See **Institution type codes** below |
| `country` | string | Country of the institution |
| `website` | string | Institution website URL |

### Institution type codes
| Code | Label |
|---|---|
| 0 | University |
| 1 | Government |
| 2 | Nonprofit/Foundation |
| 3 | Corporate |
| 4 | Individual |
| 9 | Unknown |

## `relationships.csv` (5 rows)

| Field | Type | Description |
|---|---|---|
| `edge_id` | string | Unique identifier |
| `source_resource` | string | Foreign key into `resources.csv` |
| `target_resource` | string | Foreign key into `resources.csv` |
| `relationship_type` | coded int | See **Relationship type codes** below |
| `evidence_locator` | string | Pointer to the evidence supporting the relationship |
| `confidence` | int | Confidence rating for the relationship |

### Relationship type codes
| Code | Label |
|---|---|
| 1 | Depends on |
| 2 | Derived from |
| 3 | Compatible with |
| 4 | Uses same standard |
| 5 | Extends |
| 6 | Benchmarks against |

## Notes on missing/placeholder values

- `9`, `99`, and `9999` are used consistently as UNKNOWN/unverified/uncategorized
  markers across coded fields, **except** category code `9` (ASR), which is a
  legitimate taxonomy value — the analysis script's missing-value scan
  explicitly excludes the category column for this reason.
- No input file is modified by `analysis.py`; all UNKNOWN/placeholder values
  are preserved and reported as-is, never imputed or inferred.
