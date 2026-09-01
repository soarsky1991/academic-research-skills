# Routes and stable modules

| Route | Stable V1.1.0 module IDs | Required boundary |
| --- | --- | --- |
| [`research-lifecycle`](routes/research-lifecycle.md) | `academic-research-orchestrator`, `research-question-framing`, `research-protocol-preregistration`, `scholarly-search-screen`, `academic-paper-deep-read`, `research-evidence-ledger`, `literature-synthesis-gap-map` | Preserve the research question, source packet, selection record, evidence classes, and synthesis uncertainty. |
| [`method-analysis`](routes/method-analysis.md) | `research-methods-design`, `data-analysis-reproducibility` | Freeze the split and preprocessing boundary before fitting; record seeds, environment, hashes, and leakage findings. |
| [`evidence-figure`](routes/evidence-figure.md) | `scientific-visualization`, `scientific-plot-rendering`, `figure-publication-qa`, `origin-project-adapter` | State the data/metric source for every series; production cannot self-certify QA. Origin-native status remains optional and must not be inferred. |
| [`writing-review-delivery`](routes/writing-review-delivery.md) | `academic-manuscript-writing`, `citation-claim-integrity`, `peer-review-revision`, `research-delivery-package` | Draft only from registered evidence; preserve claim/citation mapping, response actions, and delivery hashes. |

The aggregate is self-contained and uses these identifiers as compatibility
references only. It never depends on a legacy Skill installation at runtime.
