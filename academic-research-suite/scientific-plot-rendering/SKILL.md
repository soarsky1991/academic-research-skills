---
name: scientific-plot-rendering
description: Render approved, lineage-bound scientific figure specifications into auditable publication formats without inventing data or conclusions.
---

# Scientific Plot Rendering

Accept a passed `visualization_spec/v1`, `data_lineage_manifest/v1`, and explicit input paths. Render only the encoded data into SVG, PDF, TIFF, and PNG; produce a `figure_manifest/v1` with SHA-256 values. Preserve the specification caption, accessibility text, and excluded-claim boundary.

Do not infer missing values, add statistical claims, fabricate a figure, or claim publication readiness. If a requested format or renderer is unavailable, return `NOT_VERIFIED` for that format. Use [the local contract snapshot](references/contracts/skill-contracts.md) for portable handoff boundaries.
