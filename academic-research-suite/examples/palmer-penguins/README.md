# Palmer Penguins: offline reproducibility example

This directory contains a fixed snapshot of the complete public Palmer Penguins CSV, made available under **CC0-1.0**. `penguins.csv` has 345 rows including its header; [source_snapshot.json](source_snapshot.json) records the official URL, access date, row count, and SHA-256. The original five-row input remains only as a minimal offline-analysis example.

`analyze_subset.py` uses only the Python standard library for the small offline check. The publication-figure golden path is `scientific-plot-rendering/scripts/render_palmer_publication_figures.py`, which requires an isolated venv documented in `scientific-plot-rendering/references/runtime.md`; it renders four figures and preserves actual provenance in a manifest and QA receipt.

| Artifact | Purpose |
| --- | --- |
| `question_brief.md`, `source_packet.json`, `sources.jsonl` | declared scope and CC0 public-data provenance |
| `input_subset.csv`, `analyze_subset.py`, `analysis_results.json` | fixed input, deterministic analysis, actual result |
| `penguins.csv`, `source_snapshot.json` | full CC0 source snapshot and provenance lock |
| `publication_figures/` | golden SVG, PDF, TIFF, PNG, lineage, manifest, and QA receipt |
| `evidence_ledger.jsonl`, `evidence_semantics_gate.jsonl` | claim-level evidence and semantic limits |
| `visualization_brief.md`, `report.md` | bounded communication drafts |

The data source reference is the Palmer Penguins project, DOI `10.5281/zenodo.3960218`; the original project also documents the CC0 release. Re-check the license and upstream source before redistributing an updated snapshot.
