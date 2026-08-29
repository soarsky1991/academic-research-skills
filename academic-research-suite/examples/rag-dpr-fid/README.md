# RAG / DPR / FiD: offline-reviewable public literature example

This directory contains source metadata and abstract-level, short paraphrases for three public papers. It contains neither paper full text nor reproduction results. All records were accessed and source-readback checked on 2026-08-28; a future user must re-check the public landing pages before relying on them.

The intended handoff is from question framing to evidence ledger, then to literature synthesis and a Chinese technical-report content draft. `report.md` follows the frozen Yanzhou A4 profile at the content level; delivery-format artifacts and their rendering receipt are maintained as separate delivery outputs.

| Artifact | Purpose |
| --- | --- |
| `question_brief.md` | bounded question, scope, exclusions |
| `source_packet.json` / `sources.jsonl` | public source identifiers and locators |
| `evidence_ledger.jsonl` | claim-level `evidence_ledger/v2` records |
| `evidence_semantics_gate.jsonl` | independent sufficiency outcomes |
| `literature_matrix.csv` | bounded method comparison, no benchmark numbers |
| `visualization_brief.md` / `report.md` | traceable communication drafts |
