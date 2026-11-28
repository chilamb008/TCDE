#!/usr/bin/env python3
"""
TCED v1.1 — Standalone Reproducible Analysis Script
=====================================================
Reads the three canonical, frozen TCED v1.1 files (resources.csv,
institutions.csv, relationships.csv) and produces every descriptive
statistic, publication-ready table, and publication-ready figure
required for the manuscript's Results section.

This script:
  - NEVER modifies the input CSV files.
  - Validates dataset integrity before running any analysis.
  - Is fully modular: each analysis step is its own function.
  - Exports every table (CSV) and figure (PNG + PDF) to output/.
  - Prints a validation report and a final success/failure summary.

Usage:
    python3 analysis.py
"""

import os
import sys
import hashlib
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------
DATA_DIR = "."
OUTPUT_DIR = "output"
TABLES_DIR = os.path.join(OUTPUT_DIR, "tables")
FIGURES_DIR = os.path.join(OUTPUT_DIR, "figures")

EXPECTED = {
    "resources.csv": ("22d5134bf947bd602ae340b456b5bf6c", 38),
    "institutions.csv": ("d114169ea90f0620f6e4961e063aae8d", 18),
    "relationships.csv": ("6438cd7af406d33a8b0489059d9ee202", 5),
}

CATEGORY_LABELS = {"1": "Corpus", "2": "Treebank", "3": "Morphological Analyzer", "4": "Tokenizer",
    "5": "POS Tagger", "6": "NER model/dataset", "7": "OCR", "8": "Speech Corpus", "9": "ASR",
    "10": "TTS", "11": "Lexicon/Dictionary", "12": "WordNet/Ontology", "13": "Embedding/LLM",
    "14": "Benchmark/Evaluation Set", "15": "Software Library/Toolkit", "99": "Uncategorized"}
LICENSE_LABELS = {"0": "Unstated", "1": "Permissive Open", "2": "Copyleft", "3": "Proprietary",
    "4": "Research-only/Restricted", "5": "Public Domain", "6": "Mixed", "9": "UNKNOWN"}
MAINT_LABELS = {"0": "Inactive >36mo", "1": "13-36mo", "2": "Active <=12mo",
    "3": "Active, multi-contributor <6mo", "9": "UNKNOWN"}
STD_LABELS = {"0": "No standard", "1": "One standard", "2": "Multiple standards",
    "3": "Extends intl. standard"}
DOC_LABELS = {"0": "No documentation", "1": "README only", "2": "README+install+example",
    "3": "Comprehensive/API reference", "9": "UNKNOWN"}
INST_TYPE_LABELS = {"0": "University", "1": "Government", "2": "Nonprofit/Foundation",
    "3": "Corporate", "4": "Individual", "9": "Unknown"}
REL_TYPE_LABELS = {"1": "Depends on", "2": "Derived from", "3": "Compatible with",
    "4": "Uses same standard", "5": "Extends", "6": "Benchmarks against"}

OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#E69F00", "#56B4E9", "#CC79A7", "#F0E442"]


# ---------------------------------------------------------------------------
# STEP 0: VALIDATION
# ---------------------------------------------------------------------------
def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def validate_and_load():
    """Validate canonical file identity and integrity before any analysis runs."""
    report_lines = ["TCED v1.1 — Dataset Validation Report", "=" * 50]
    all_ok = True

    for fname, (expected_md5, expected_rows) in EXPECTED.items():
        path = os.path.join(DATA_DIR, fname)
        if not os.path.exists(path):
            report_lines.append(f"[FAIL] {fname}: FILE NOT FOUND")
            all_ok = False
            continue
        actual_md5 = md5_of(path)
        df = pd.read_csv(path, dtype=str)
        row_ok = len(df) == expected_rows
        hash_ok = actual_md5 == expected_md5
        status = "OK" if (row_ok and hash_ok) else "MISMATCH"
        if not (row_ok and hash_ok):
            all_ok = False
        report_lines.append(
            f"[{status}] {fname}: rows={len(df)} (expected {expected_rows}), "
            f"md5={actual_md5} (expected {expected_md5})"
        )

    if not all_ok:
        report_lines.append("\nVALIDATION FAILED — analysis aborted to prevent using an altered dataset.")
        print("\n".join(report_lines))
        sys.exit(1)

    resources = pd.read_csv(os.path.join(DATA_DIR, "resources.csv"), dtype=str)
    institutions = pd.read_csv(os.path.join(DATA_DIR, "institutions.csv"), dtype=str)
    relationships = pd.read_csv(os.path.join(DATA_DIR, "relationships.csv"), dtype=str)

    # Structural integrity checks
    res_ids = resources["resource_id"].tolist()
    dupes = [x for x in set(res_ids) if res_ids.count(x) > 1]
    inst_ids = set(institutions["institution_id"])
    orphan_inst = resources[~resources["institution_id"].isin(inst_ids)]["resource_id"].tolist()
    res_id_set = set(res_ids)
    orphan_edges = relationships[
        ~relationships["source_resource"].isin(res_id_set)
        | ~relationships["target_resource"].isin(res_id_set)
    ]["edge_id"].tolist()
    bool_fields = ["repository_present", "hub_present", "api_documented", "package_documented"]
    bool_violations = []
    for f in bool_fields:
        bad = resources[~resources[f].isin(["0", "1"])]
        for rid in bad["resource_id"]:
            bool_violations.append((rid, f))

    report_lines.append("\nStructural integrity checks:")
    report_lines.append(f"  Duplicate resource_id: {dupes or 'None'}")
    report_lines.append(f"  Orphaned institution FKs: {orphan_inst or 'None'}")
    report_lines.append(f"  Orphaned relationship FKs: {orphan_edges or 'None'}")
    report_lines.append(f"  Boolean field violations: {bool_violations or 'None'}")

    if dupes or orphan_inst or orphan_edges or bool_violations:
        report_lines.append("\nWARNING: structural issues found (see above). Analysis will proceed,"
                             " but these should be resolved before the dataset is cited externally.")
    else:
        report_lines.append("\nAll structural integrity checks passed. Dataset is clean.")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, "validation_report.txt"), "w") as f:
        f.write("\n".join(report_lines))
    print("\n".join(report_lines))

    return resources, institutions, relationships


# ---------------------------------------------------------------------------
# ANALYSIS MODULES
# ---------------------------------------------------------------------------
def analyze_dataset_overview(resources, institutions, relationships):
    N = len(resources)
    overview = pd.DataFrame({
        "metric": ["Total resources", "Total institutions", "Total relationships",
                   "Verification confidence: not verified (0)",
                   "Verification confidence: single source (1)",
                   "Verification confidence: multiple sources (2)"],
        "value": [
            N, len(institutions), len(relationships),
            (resources["verification_confidence"] == "0").sum(),
            (resources["verification_confidence"] == "1").sum(),
            (resources["verification_confidence"] == "2").sum(),
        ]
    })
    overview.to_csv(os.path.join(TABLES_DIR, "table1_dataset_overview.csv"), index=False)
    return overview


def analyze_categories(resources):
    N = len(resources)
    counts = resources["category"].map(CATEGORY_LABELS).value_counts()
    table = pd.DataFrame({"count": counts, "percent": (counts / N * 100).round(1)})
    table.to_csv(os.path.join(TABLES_DIR, "table2_category_distribution.csv"))

    fig, ax = plt.subplots(figsize=(8, 5))
    counts.sort_values().plot(kind="barh", ax=ax, color=OKABE_ITO[0])
    ax.set_xlabel("Count"); ax.set_title("Figure 1. Resource Category Distribution")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig1_category.png"), dpi=300)
    fig.savefig(os.path.join(FIGURES_DIR, "fig1_category.pdf"))
    plt.close(fig)
    return table


def analyze_availability(resources):
    N = len(resources)
    fields = ["repository_present", "hub_present", "api_documented", "package_documented"]
    table = pd.DataFrame({
        "field": fields,
        "yes_1": [int((resources[f] == "1").sum()) for f in fields],
        "no_0": [int((resources[f] == "0").sum()) for f in fields],
        "percent_yes": [round((resources[f] == "1").sum() / N * 100, 1) for f in fields],
    })
    table.to_csv(os.path.join(TABLES_DIR, "table4_availability.csv"), index=False)

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.bar(table["field"], table["yes_1"], color=OKABE_ITO[2])
    ax.set_ylabel("Count (Yes)"); ax.set_title("Figure 2. Repository/Hub/API/Package Availability")
    plt.xticks(rotation=20, ha="right")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig2_availability.png"), dpi=300)
    fig.savefig(os.path.join(FIGURES_DIR, "fig2_availability.pdf"))
    plt.close(fig)
    return table


def analyze_licensing(resources):
    N = len(resources)
    counts = resources["license_code"].map(LICENSE_LABELS).value_counts()
    table = pd.DataFrame({"count": counts, "percent_of_N": (counts / N * 100).round(1)})
    table.to_csv(os.path.join(TABLES_DIR, "table5_license_distribution.csv"))

    fig, ax = plt.subplots(figsize=(8, 5))
    counts.sort_values().plot(kind="barh", ax=ax, color=OKABE_ITO[1])
    ax.set_xlabel("Count"); ax.set_title("Figure 3. License Distribution")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig3_license.png"), dpi=300)
    fig.savefig(os.path.join(FIGURES_DIR, "fig3_license.pdf"))
    plt.close(fig)

    known = resources[resources["license_code"] != "9"]
    open_lic = known[known["license_code"].isin(["1", "2", "5"])]
    license_rate = len(open_lic) / len(known) * 100 if len(known) else float("nan")
    return table, license_rate, len(known)


def analyze_documentation(resources):
    N = len(resources)
    counts = resources["documentation_score"].map(DOC_LABELS).value_counts()
    table = pd.DataFrame({"count": counts, "percent": (counts / N * 100).round(1)})
    table.to_csv(os.path.join(TABLES_DIR, "table6_documentation.csv"))

    fig, ax = plt.subplots(figsize=(7, 5))
    counts.plot(kind="bar", ax=ax, color=OKABE_ITO[4])
    ax.set_ylabel("Count"); ax.set_title("Figure 4. Documentation Score Distribution")
    plt.xticks(rotation=25, ha="right")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig4_documentation.png"), dpi=300)
    fig.savefig(os.path.join(FIGURES_DIR, "fig4_documentation.pdf"))
    plt.close(fig)
    return table


def analyze_maintenance(resources):
    N = len(resources)
    counts = resources["maintenance_status"].map(MAINT_LABELS).value_counts()
    table = pd.DataFrame({"count": counts, "percent_of_N": (counts / N * 100).round(1)})
    table.to_csv(os.path.join(TABLES_DIR, "table7_maintenance.csv"))

    fig, ax = plt.subplots(figsize=(7, 5))
    counts.plot(kind="bar", ax=ax, color=OKABE_ITO[3])
    ax.set_ylabel("Count"); ax.set_title("Figure 5. Maintenance Status Distribution")
    plt.xticks(rotation=25, ha="right")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig5_maintenance.png"), dpi=300)
    fig.savefig(os.path.join(FIGURES_DIR, "fig5_maintenance.pdf"))
    plt.close(fig)

    known = resources[resources["maintenance_status"] != "9"]
    active = known[known["maintenance_status"].isin(["2", "3"])]
    active_rate = len(active) / len(known) * 100 if len(known) else float("nan")
    return table, active_rate, len(known)


def analyze_standardization(resources):
    N = len(resources)
    counts = resources["standard_format_used"].map(STD_LABELS).value_counts()
    table = pd.DataFrame({"count": counts, "percent": (counts / N * 100).round(1)})
    table.to_csv(os.path.join(TABLES_DIR, "table8_standardization.csv"))

    fig, ax = plt.subplots(figsize=(7, 5))
    counts.plot(kind="bar", ax=ax, color=OKABE_ITO[5])
    ax.set_ylabel("Count"); ax.set_title("Figure 6. Standardization Distribution")
    plt.xticks(rotation=15, ha="right")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig6_standardization.png"), dpi=300)
    fig.savefig(os.path.join(FIGURES_DIR, "fig6_standardization.pdf"))
    plt.close(fig)
    return table


def analyze_institutions(resources, institutions):
    N = len(resources)
    res_per_inst = resources["institution_id"].value_counts()
    inst_lookup = dict(zip(institutions["institution_id"], institutions["institution_name"]))
    table3 = pd.DataFrame({
        "institution_id": res_per_inst.index,
        "institution_name": [inst_lookup.get(i, "UNKNOWN") for i in res_per_inst.index],
        "resource_count": res_per_inst.values,
    }).sort_values("resource_count", ascending=False)
    table3.to_csv(os.path.join(TABLES_DIR, "table3_institutions.csv"), index=False)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(table3["institution_name"][::-1], table3["resource_count"][::-1], color=OKABE_ITO[0])
    ax.set_xlabel("Resource count"); ax.set_title("Figure 7. Institution Resource Counts")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig7_institutions.png"), dpi=300)
    fig.savefig(os.path.join(FIGURES_DIR, "fig7_institutions.pdf"))
    plt.close(fig)

    inst_type_counts = institutions["institution_type"].map(INST_TYPE_LABELS).value_counts()
    inst_type_counts.to_csv(os.path.join(TABLES_DIR, "table3b_institution_types.csv"))

    merged = resources.merge(institutions, on="institution_id", how="left")
    cross_cat = merged.groupby("institution_name")["category"].nunique().sort_values(ascending=False)
    cross_cat.to_csv(os.path.join(TABLES_DIR, "table3c_cross_category.csv"))

    return table3, inst_type_counts, cross_cat


def analyze_relationships(resources, relationships):
    N = len(resources)
    rel_type_counts = relationships["relationship_type"].map(REL_TYPE_LABELS).value_counts()
    rel_type_counts.to_csv(os.path.join(TABLES_DIR, "table9a_relationship_types.csv"))

    n_edges = len(relationships)
    max_edges = N * (N - 1)
    density = n_edges / max_edges
    connected = set(relationships["source_resource"]) | set(relationships["target_resource"])
    depends_on_sources = set(relationships[relationships["relationship_type"] == "1"]["source_resource"])

    res_to_inst = dict(zip(resources["resource_id"], resources["institution_id"]))
    same_inst, cross_inst = 0, 0
    for _, row in relationships.iterrows():
        si, ti = res_to_inst.get(row["source_resource"]), res_to_inst.get(row["target_resource"])
        if si and ti:
            if si == ti:
                same_inst += 1
            else:
                cross_inst += 1

    table9b = pd.DataFrame({
        "metric": ["Total edges", "Max possible edges", "Network density (%)",
                   "Resources with >=1 relationship", "Resources with 0 relationships",
                   "Edges within same institution", "Edges crossing institutions",
                   "Resource Reuse Rate (%, Depends-on only)"],
        "value": [n_edges, max_edges, round(density * 100, 3),
                  len(connected), N - len(connected),
                  same_inst, cross_inst, round(len(depends_on_sources) / N * 100, 1)]
    })
    table9b.to_csv(os.path.join(TABLES_DIR, "table9b_network_summary.csv"), index=False)

    # Network figure using networkx — isolated nodes explicitly noted, not hidden
    G = nx.DiGraph()
    G.add_nodes_from(resources["resource_id"])
    for _, row in relationships.iterrows():
        G.add_edge(row["source_resource"], row["target_resource"],
                    label=REL_TYPE_LABELS.get(row["relationship_type"], "?"))

    fig, ax = plt.subplots(figsize=(9, 7))
    connected_subgraph = G.subgraph(connected)
    pos = nx.spring_layout(connected_subgraph, seed=42)
    nx.draw_networkx_nodes(connected_subgraph, pos, node_color=OKABE_ITO[0], node_size=600, ax=ax)
    nx.draw_networkx_labels(connected_subgraph, pos, font_size=7, ax=ax)
    nx.draw_networkx_edges(connected_subgraph, pos, arrows=True, ax=ax)
    ax.set_title(f"Figure 8. Relationship Network (connected subgraph only)\n"
                 f"{len(connected)} of {N} resources shown; {N-len(connected)} isolated resources omitted")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig8_network.png"), dpi=300)
    fig.savefig(os.path.join(FIGURES_DIR, "fig8_network.pdf"))
    plt.close(fig)

    return rel_type_counts, table9b


def compute_six_indicators(resources, license_rate, license_n, active_rate, maint_n, relationships):
    N = len(resources)
    depends_on_sources = set(relationships[relationships["relationship_type"] == "1"]["source_resource"])
    indicators = pd.DataFrame({
        "Indicator": ["Repository Coverage", "License Rate", "Standardization Rate",
                      "Active Maintenance Rate", "Resource Reuse Rate", "Network Density"],
        "Numerator": [
            (resources["repository_present"] == "1").sum(),
            round(license_rate / 100 * license_n) if not np.isnan(license_rate) else np.nan,
            (resources["standard_format_used"] != "0").sum(),
            round(active_rate / 100 * maint_n) if not np.isnan(active_rate) else np.nan,
            len(depends_on_sources),
            len(relationships),
        ],
        "Denominator": [N, license_n, N, maint_n, N, N * (N - 1)],
    })
    indicators["Rate (%)"] = (indicators["Numerator"] / indicators["Denominator"] * 100).round(1)
    indicators.to_csv(os.path.join(TABLES_DIR, "summary_six_indicators.csv"), index=False)
    return indicators


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    os.makedirs(TABLES_DIR, exist_ok=True)
    os.makedirs(FIGURES_DIR, exist_ok=True)

    print("Step 0: Validating dataset...\n")
    resources, institutions, relationships = validate_and_load()

    print("\nStep 1: Dataset overview...")
    analyze_dataset_overview(resources, institutions, relationships)

    print("Step 2: Category distribution...")
    analyze_categories(resources)

    print("Step 3: Repository/hub/API/package availability...")
    analyze_availability(resources)

    print("Step 4: License analysis...")
    _, license_rate, license_n = analyze_licensing(resources)

    print("Step 5: Documentation analysis...")
    analyze_documentation(resources)

    print("Step 6: Maintenance analysis...")
    _, active_rate, maint_n = analyze_maintenance(resources)

    print("Step 7: Standardization analysis...")
    analyze_standardization(resources)

    print("Step 8: Relationship/network analysis...")
    analyze_relationships(resources, relationships)

    print("Step 9: Institution analysis...")
    analyze_institutions(resources, institutions)

    print("Step 10: Computing consolidated six-indicator summary...")
    indicators = compute_six_indicators(resources, license_rate, license_n,
                                         active_rate, maint_n, relationships)
    print("\n" + indicators.to_string(index=False))

    # Final verification: confirm every expected output file exists
    expected_tables = [
        "table1_dataset_overview.csv", "table2_category_distribution.csv",
        "table3_institutions.csv", "table3b_institution_types.csv", "table3c_cross_category.csv",
        "table4_availability.csv", "table5_license_distribution.csv", "table6_documentation.csv",
        "table7_maintenance.csv", "table8_standardization.csv", "table9a_relationship_types.csv",
        "table9b_network_summary.csv", "summary_six_indicators.csv",
    ]
    expected_figures = [f"fig{i}_{name}.{ext}" for i, name in enumerate(
        ["category", "availability", "license", "documentation", "maintenance",
         "standardization", "institutions", "network"], start=1) for ext in ("png", "pdf")]

    missing_tables = [t for t in expected_tables if not os.path.exists(os.path.join(TABLES_DIR, t))]
    missing_figures = [f for f in expected_figures if not os.path.exists(os.path.join(FIGURES_DIR, f))]

    print("\n" + "=" * 60)
    if not missing_tables and not missing_figures:
        print("SUCCESS: all tables and figures generated with zero errors.")
    else:
        print("WARNING: missing outputs detected:")
        print("  Missing tables:", missing_tables or "None")
        print("  Missing figures:", missing_figures or "None")
    print("=" * 60)


if __name__ == "__main__":
    main()
