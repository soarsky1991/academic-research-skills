---
name: scientific-visualization
description: Design scientific figures and tables that map visibly to evidence or analysis records and preserve uncertainty.
---

# Scientific Visualization

Produce `visualization_spec/v1` only: question, accepted claim IDs, semantic-gate status, encodings, labels, uncertainty treatment, caption, accessibility text, and excluded claims. It is backward-compatible with `visualization_brief/v2` when the same fields are retained.

Do not render files here. Send a passed specification plus source hashes to `$scientific-plot-rendering`, then send its `figure_manifest/v1` to `$figure-publication-qa`. A figure based on planned data is a design artifact, not a result. Read the [local contract snapshot](references/contracts/skill-contracts.md) before handoff.
