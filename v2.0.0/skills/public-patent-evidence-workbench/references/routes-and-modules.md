# Routes and stable modules

| Route | Stable V1.1.0 module ID | Required boundary |
| --- | --- | --- |
| [`public-record-discovery`](routes/public-record-discovery.md) | `public-patent-search-family` | Retain publication locator, public-status verification, family relationship source, and access date. |
| [`published-claim-analysis`](routes/published-claim-analysis.md) | `published-claims-analysis` | Atomize only verified public claims. Preserve locator and short attributable paraphrase; do not include unpublished drafts. |
| [`bounded-public-comparison`](routes/bounded-public-comparison.md) | `prior-art-risk-comparison` | Compare public technical features and state uncertainty. Do not state FTO, infringement, validity, or patentability conclusions. |
| [`human-gated-drafting-handoff`](routes/human-gated-drafting-handoff.md) | `patent-disclosure-drafting` | Start `WAITING_FOR_HUMAN`. No disclosure body, specification, or claim draft without an approval bound to the exact input hash. |

The aggregate is self-contained. Stable identifiers are compatibility references,
not a runtime dependency on legacy installation directories.
