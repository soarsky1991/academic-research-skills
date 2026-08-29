---
name: prior-art-risk-comparison
description: Compare documented features against publicly verifiable patent records and report evidence-bounded prior-art and uncertainty risks without legal conclusions.
---

# Prior-art and risk comparison

Begin with [the public input contract](references/contracts/skill-contracts.md) and [the source-packet contract](references/contracts/skill-contracts.md). Refuse any private case,
confidential disclosure, unpublished patent body, unpublished claim draft,
credential, social-account, or queue data. Scope the comparison by date,
jurisdiction, public-status basis, and source coverage. “Not found” means not
found in the bounded public search; it never means absent from the world.

Represent each feature as `documented`, `inferred`, or `designed`, and keep these
classes separate. A comparison row must point to a published source and a stable
locator. Use the synthetic PageRank graph in `fixtures/public-sample/pagerank.json`
only to demonstrate ranking and deduplication mechanics; PageRank is a triage
signal, not proof of priority or legal relevance.

The public `US6285999B1` record skeleton can be used to exercise publication and
claim-source joins. The result is a risk table with coverage, date, locator, and
uncertainty fields. It is not an FTO, validity, infringement, or patentability
opinion and must not be represented as one.
