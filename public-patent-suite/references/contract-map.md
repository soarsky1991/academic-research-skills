# Contract map

All four Skills share the same intake boundary but remain independently
invocable. The schemas are intentionally small and use JSON Schema vocabulary
that can be checked with standard-library tests.

| Contract | Used by | Purpose |
|---|---|---|
| `public_input.v1.schema.json` | all Skills | refuse private, unpublished, confidential, credential, social-account, and queue inputs |
| `public_source_packet.v1.schema.json` | search, claims, comparison | bind re-readable public records and authorization basis |
| `published_claim.v1.schema.json` | claims, comparison | record a published claim atom and locator without drafting |
| `topic_selection_gate.v1.schema.json` | disclosure drafting | bind human approval to exact input/source hashes |
| `traceability.v1.schema.json` | all Skills | require source-to-claim-to-output edges |
| `public_patent_figure_handoff.v1.schema.json` | visualization handoff | bind public-only patent evidence to academic figure Skills without legal conclusions |

`US6285999B1` and the PageRank graph under `fixtures/public-sample/` are
structural examples only. They do not authorize drafting and do not replace
independent public verification.

## Visualization handoff

The patent suite produces evidence and comparison records but no renderer.
`visualization` and `report` stages require a `public_patent_figure_handoff/v1`
with source/input hashes and a `handoff_packet/v1` addressed to
the academic suite's `scientific-visualization`,
`scientific-plot-rendering`, and `figure-publication-qa` Skills. Missing Skills,
any private/unpublished flag, an unverified figure manifest, or a failed figure QA receipt produces
`BLOCKED_DEPENDENCY` and prevents a completed-report claim.
