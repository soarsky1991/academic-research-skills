---
name: published-claims-analysis
description: Analyze only claims that appear in a publicly verifiable patent publication, atomizing limitations with stable claim locators and no claim drafting.
---

# Published claims analysis

Accept only a public source packet that satisfies
[the public source packet contract](references/contracts/skill-contracts.md). `claim_status` must be
`published`; a user-provided draft, private claim set, or unpublished text is a
hard refusal. Do not silently treat an abstract, prosecution argument, or
invented paraphrase as a published claim.

For each claim atom, preserve the publication number, claim number, source ID,
locator, and evidence class `documented`. Distinguish explicit limitations from
interpretive groupings. Report omissions and ambiguity. Never add a limitation,
rewrite a claim into stronger language, or suggest that an atom is legally
construed.

The output is a claim-atom table plus traceability edges as defined by [the published-claim contract](references/contracts/skill-contracts.md)
and [the traceability contract](references/contracts/skill-contracts.md). It is not a legal
claim-construction opinion, patentability opinion, or infringement analysis. The
`US6285999B1` fixture is a public-record schema skeleton with a placeholder
claim atom; it is not a reproduction of the patent document.
