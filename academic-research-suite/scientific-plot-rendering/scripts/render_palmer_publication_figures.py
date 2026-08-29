#!/usr/bin/env python3
"""Render a full, hash-bound CC0 Palmer Penguins publication figure set."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


REQUIRED_COLUMNS = {"species", "island", "bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g", "sex", "year"}
FORMATS = ("svg", "pdf", "tiff", "png")
FIGURE_SIZE = (85 / 25.4, 65 / 25.4)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def verified_claim_scope(spec_path: Path, spec: dict) -> tuple[bool, str]:
    """Bind every plotted claim to an independently recorded ledger row and PASS gate."""
    base = spec_path.parent
    ledger_path = (base / spec.get("evidence_ledger", "")).resolve()
    gate_path = (base / spec.get("semantic_gate", "")).resolve()
    try:
        if digest(ledger_path) != spec.get("evidence_ledger_sha256") or digest(gate_path) != spec.get("semantic_gate_sha256"):
            return False, "evidence ledger or semantic gate hash binding failed"
        ledger = {row["claim_id"]: row for row in read_jsonl(ledger_path)}
        gates = {row["claim_id"]: row for row in read_jsonl(gate_path)}
    except (OSError, KeyError, json.JSONDecodeError):
        return False, "evidence ledger or semantic gate cannot be read"
    for claim_id in spec.get("data_claim_ids", []):
        claim, gate = ledger.get(claim_id), gates.get(claim_id)
        if not claim or not gate:
            return False, f"claim {claim_id} is absent from the ledger or gate"
        if claim.get("evidence_class") not in {"measured", "documented"} or claim.get("verification_status") != "verified" or claim.get("support_scope") != "direct":
            return False, f"claim {claim_id} is not direct verified measured/documented evidence"
        if gate.get("status") != "PASS" or gate.get("support_scope") != "direct" or not gate.get("locator_sufficient") or not gate.get("depth_sufficient"):
            return False, f"claim {claim_id} has not passed the semantic scope gate"
    return bool(spec.get("data_claim_ids")), "all plotted claims are ledger- and gate-bound"


def add_svg_accessibility(path: Path, title: str, description: str):
    text = path.read_text(encoding="utf-8")
    start = text.find("<svg")
    end = text.find(">", start)
    path.write_text(text[:end + 1] + f"\n<title>{escape(title)}</title>\n<desc>{escape(description)}</desc>" + text[end + 1:], encoding="utf-8")


def save_all(fig, base: Path) -> list[dict]:
    artifacts = []
    for suffix in FORMATS:
        path = base.with_suffix("." + suffix)
        options = {"format": suffix, "dpi": 600, "facecolor": "white"}
        if suffix == "svg":
            options["metadata"] = {"Title": base.stem, "Description": "Full CC0 Palmer Penguins publication figure; see figure manifest for provenance."}
        elif suffix == "pdf":
            options["metadata"] = {"Title": base.stem, "Subject": "Full CC0 Palmer Penguins publication figure; see figure manifest for provenance."}
        if suffix == "tiff":
            options["pil_kwargs"] = {"compression": "tiff_lzw", "dpi": (600, 600)}
        fig.savefig(path, **options)
        if suffix == "svg":
            add_svg_accessibility(path, base.stem, "Full CC0 Palmer Penguins publication figure; see figure manifest for provenance.")
        artifacts.append({"path": path.name, "sha256": digest(path), "bytes": path.stat().st_size})
    plt.close(fig)
    return artifacts


def configure(profile: dict):
    minimum = float(profile["minimum_font_pt"])
    plt.rcParams.update({
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "path",
        "font.family": "DejaVu Sans",
        "font.size": minimum,
        "axes.titlesize": max(9, minimum),
        "axes.labelsize": minimum,
        "xtick.labelsize": minimum,
        "ytick.labelsize": minimum,
        "legend.fontsize": minimum,
        "axes.titleweight": "bold",
        "figure.dpi": 160,
    })
    sns.set_theme(style="whitegrid", context="paper")
    sns.set_palette(profile["palette"])


def scatter_regression(frame: pd.DataFrame, out: Path) -> list[dict]:
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    sns.scatterplot(data=frame, x="bill_length_mm", y="body_mass_g", hue="species", style="species", s=15, alpha=.64, ax=ax)
    sns.regplot(data=frame, x="bill_length_mm", y="body_mass_g", scatter=False, line_kws={"color": "#202020", "lw": 1.2}, ci=95, seed=20260828, ax=ax)
    ax.set(title="", xlabel="Bill length (mm)", ylabel="Body mass (g)")
    handles, labels = ax.get_legend_handles_labels()
    ax.get_legend().remove()
    fig.suptitle("OLS + 95% bootstrap CI (n=342)", y=.98, fontweight="bold", fontsize=9)
    fig.legend(handles, labels, title="Species", fontsize=8, title_fontsize=8, loc="upper center", bbox_to_anchor=(.5, .89), ncol=3, frameon=False)
    fig.subplots_adjust(left=.22, bottom=.25, right=.97, top=.68)
    return save_all(fig, out / "scatter_regression_ci")


def grouped_errorbar(frame: pd.DataFrame, out: Path) -> list[dict]:
    summary = frame.groupby("species", observed=True)["body_mass_g"].agg(["mean", "sem"]).reset_index()
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    labels = [f"{row.species}\nn={int((frame['species'] == row.species).sum())}" for row in summary.itertuples()]
    ax.errorbar(labels, summary["mean"], yerr=summary["sem"], fmt="o", capsize=3, color="#0173B2", markersize=4)
    ax.set(title="Mean +/- SEM by species (n=342)", xlabel="Species", ylabel="Body mass (g)")
    ax.tick_params(axis="x", labelrotation=0, labelsize=8)
    fig.subplots_adjust(left=.22, bottom=.29, right=.97, top=.84)
    return save_all(fig, out / "grouped_errorbar")


def multipanel(frame: pd.DataFrame, out: Path) -> list[dict]:
    grid = sns.lmplot(data=frame, x="bill_length_mm", y="flipper_length_mm", col="island", hue="species", markers=["o", "s", "^"], palette=["#0173B2", "#DE8F05", "#029E73"], height=2.1, aspect=0.86, scatter_kws={"s": 10, "alpha": 0.58}, line_kws={"lw": 1}, ci=95, seed=20260828, legend=False)
    grid.figure.set_size_inches(*FIGURE_SIZE)
    grid.set_axis_labels("", "")
    island_counts = frame.groupby("island", observed=True).size().to_dict()
    for island, ax in zip(grid.col_names, grid.axes.flat):
        ax.set_title(f"{island} (n={island_counts[island]})", fontsize=8)
    by_label = {}
    for panel in grid.axes.flat:
        handles, labels = panel.get_legend_handles_labels()
        by_label.update(zip(labels, handles))
    labels = [name for name in ("Adelie", "Chinstrap", "Gentoo") if name in by_label]
    handles = [by_label[name] for name in labels]
    grid.figure.legend(handles, labels, loc="lower center", ncol=3, bbox_to_anchor=(.5, .02), frameon=False, fontsize=8)
    grid.figure.suptitle("OLS + 95% bootstrap CI by island (n=342)", y=.99, fontweight="bold", fontsize=9)
    grid.figure.supxlabel("Bill length (mm)", fontsize=8, y=.22)
    grid.figure.supylabel("Flipper length (mm)", fontsize=8, x=.03)
    grid.figure.subplots_adjust(left=.15, right=.98, bottom=.34, top=.80, wspace=.18)
    return save_all(grid.figure, out / "multipanel_island")


def correlation_heatmap(frame: pd.DataFrame, out: Path) -> list[dict]:
    numeric = frame[["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]].dropna()
    corr = numeric.corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    sns.heatmap(corr, vmin=-1, vmax=1, center=0, cmap="vlag", annot=True, annot_kws={"fontsize": 8}, fmt=".2f", square=True, linewidths=.4, cbar_kws={"shrink": .70, "fraction": .05, "pad": .025}, ax=ax)
    short_labels = ["Bill length (mm)", "Bill depth (mm)", "Flipper length (mm)", "Body mass (g)"]
    ax.set(title="Pearson r (n=342; no interval)", xticklabels=short_labels, yticklabels=short_labels)
    ax.tick_params(axis="x", labelrotation=32, labelsize=6.5)
    ax.tick_params(axis="y", labelrotation=0)
    fig.subplots_adjust(left=.30, bottom=.31, right=.88, top=.87)
    return save_all(fig, out / "correlation_heatmap")


def main() -> int:
    root = Path(__file__).resolve().parents[2] / "examples" / "palmer-penguins"
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=root / "penguins.csv")
    parser.add_argument("--snapshot", type=Path, default=root / "source_snapshot.json")
    parser.add_argument("--spec", type=Path, default=root / "visualization_spec.json")
    parser.add_argument("--profile", type=Path, default=root / "publication_figure_profile.json")
    parser.add_argument("--out", type=Path, default=root / "publication_figures")
    args = parser.parse_args()
    snapshot, spec, profile = (json.loads(path.read_text(encoding="utf-8")) for path in (args.snapshot, args.spec, args.profile))
    if digest(args.input) != snapshot["sha256"] or spec.get("input_sha256") != digest(args.input) or spec.get("profile_sha256") != digest(args.profile):
        print("BLOCKED: source, input, or profile hash binding failed")
        return 1
    claims_ok, claims_evidence = verified_claim_scope(args.spec, spec)
    if not claims_ok:
        print(f"BLOCKED: {claims_evidence}")
        return 1
    if spec.get("semantic_gate_status") != "PASS" or spec.get("result_evidence_class") not in {"measured", "documented"} or spec.get("result_verification_status") != "verified":
        print("BLOCKED: golden rendering requires verified measured/documented results")
        return 1
    frame = pd.read_csv(args.input)
    expected_records = spec.get("dataset_scope", {}).get("record_count")
    if set(frame.columns) != REQUIRED_COLUMNS or len(frame) != expected_records:
        print(f"BLOCKED: expected the scope-bound {expected_records}-record Palmer Penguins snapshot")
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    configure(profile)
    complete = frame.dropna(subset=["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g", "species", "island"])
    expected_complete = {item["sample_size"] for item in spec.get("figure_semantics", [])}
    if expected_complete != {len(complete)}:
        print(f"BLOCKED: complete-case count {len(complete)} does not match figure semantics {sorted(expected_complete)}")
        return 1
    artifacts = scatter_regression(complete, args.out) + grouped_errorbar(complete, args.out) + multipanel(complete, args.out) + correlation_heatmap(complete, args.out)
    lineage = {"schema_version": "data_lineage_manifest/v1", "project_id": spec["project_id"], "lineage_id": "palmer-penguins-full-cc0/v1", "input_sha256": digest(args.input), "profile_sha256": digest(args.profile), "input_artifacts": [{"path": "../penguins.csv", "sha256": digest(args.input)}, {"path": "../source_snapshot.json", "sha256": digest(args.snapshot)}], "transformations": ["read fixed full CC0 snapshot", "drop rows missing plotted measurements", "fit OLS display lines and bootstrap 95% CI with fixed seed", "aggregate grouped means and standard errors", "compute Pearson correlation", "render 600 DPI vector and raster formats"], "output_artifacts": artifacts, "status": "EXECUTED_CANDIDATE"}
    lineage_path = args.out / "data_lineage_manifest.json"
    lineage_path.write_text(json.dumps(lineage, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest = {"schema_version": "figure_manifest/v1", "project_id": spec["project_id"], "figure_id": spec["figure_id"], "input_sha256": digest(args.input), "profile_sha256": digest(args.profile), "visualization_spec": "../visualization_spec.json", "visualization_spec_sha256": digest(args.spec), "data_lineage": "data_lineage_manifest.json", "data_lineage_sha256": digest(lineage_path), "formats": list(FORMATS), "artifacts": artifacts, "status": "RENDERED_CANDIDATE", "renderer": {"name": "matplotlib-pandas-seaborn", "matplotlib": matplotlib.__version__, "pdf_font_policy": "pdf.fonttype=42", "svg_font_policy": "svg.fonttype=path", "raster_dpi": 600, "minimum_font_pt": profile["minimum_font_pt"], "palette": profile["palette"], "cvd_policy": profile["cvd_policy"]}}
    (args.out / "figure_manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS: rendered {len(artifacts)} publication artifacts from {len(frame)} CC0 records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
