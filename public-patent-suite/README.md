# Public Patent Suite

Four independent, clean-room Skills for research over patents that are publicly
available and independently verifiable. The suite does not accept private
案件、未公开正文、未公开权利要求、企业机密 or user-provided claim drafts.

## Skills

- `public-patent-search-family`: discover public patent records and normalize family identity.
- `published-claims-analysis`: atomize only published claims with stable public locators.
- `prior-art-risk-comparison`: compare published features against public prior-art records.
- `patent-disclosure-drafting`: prepare a human-gated drafting handoff; it never drafts before approval.

The sample data is a skeleton only. `US6285999B1` is used as a public-record
identifier and the PageRank fixture is a small synthetic citation graph. Neither
fixture contains a patent full text or a claim draft.

The completed sample chain is under `fixtures/public-sample/`: question brief,
source registry, evidence ledger, literature matrix, visual brief, report,
family ledger, published-claim atoms, feature matrix, and risk table. Every
claim, feature, and conclusion row carries a source ID, locator, access timestamp,
and verification status.

The four patent Skills do not claim to contain a figure renderer. Visualization
and report production are explicit cross-suite handoffs to
`scientific-visualization`, `scientific-plot-rendering`, and
`figure-publication-qa`. If those Skills are unavailable, the handoff status is
`BLOCKED_DEPENDENCY`; it is never silently treated as a completed figure.

## Boundary

Every run begins with an input contract and a public-status check. Positive
confidentiality, unpublished, private-case, credential, social-account, or
publishing-queue flags are refusals. Drafting requires a separate
`APPROVED_BY_HUMAN` topic gate bound to the exact input and source packet hashes.
Model approval and synthetic fixtures are never production approval.

See [docs/installation.md](docs/installation.md) and
[references/contract-map.md](references/contract-map.md).
