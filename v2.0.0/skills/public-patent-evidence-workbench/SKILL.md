---
name: public-patent-evidence-workbench
description: Organize published patent records, published-claim features, and bounded public comparisons into a traceable non-legal research handoff; never provides FTO, infringement, or patentability conclusions.
license: Apache-2.0
metadata:
  product_id: ACADEMIC-SKILL-001
  package_version: 2.0.0
---

# Public Patent Evidence Workbench

Use this Skill for a traceable study of already-public patent records. It is
strictly `NON_LEGAL_RESEARCH`: it does not provide legal advice, freedom-to-
operate, infringement, validity, or patentability guarantees.

## Input boundary

Accept public patent records, verified published claims, public technical
sources, and user-authorized sanitized material. Reject company secrets,
private patent matters, unpublished patent text, unpublished claim drafts,
account data, credentials, and publishing queues. `contains_claims=true` is
allowed only when the source is demonstrably public and the public status is
recorded.

## Route the work

Read [the route and module map](references/routes-and-modules.md), then follow
the dependency order. Each linked route reference is self-contained; do not
look for or require a legacy Skill installation.

1. [`public-record-discovery`](references/routes/public-record-discovery.md) —
   identify public records, family relationships, record locators, and
   public-status verification.
2. [`published-claim-analysis`](references/routes/published-claim-analysis.md)
   — atomize only verified published claims into short, attributable technical
   features.
3. [`bounded-public-comparison`](references/routes/bounded-public-comparison.md)
   — compare documented public features and risks without legal conclusions or
   guarantees.
4. [`human-gated-drafting-handoff`](references/routes/human-gated-drafting-handoff.md)
   — prepare an evidence handoff only. It starts at `WAITING_FOR_HUMAN`; a
   drafting body may be created only after a real human approval binds the
   exact input hash.

## Outputs and gates

Use [the package contract](contracts/input-output-contract.v2.json),
[the aggregate receipt schema](contracts/aggregate_run_receipt.v2.schema.json),
and [the V2 handoff schema](contracts/public_patent_evidence_handoff.v2.schema.json).
Every family row, claim atom, comparison feature, risk statement, report
conclusion, and figure series needs a source ID, locator, access date, and
verification status. `evidence_class` stays `measured`, `documented`,
`inferred`, or `designed`; never silently upgrade it.

An aggregate receipt references module receipts by hash only and may not raise
their statuses. Public-patent evidence can be handed to research figure or
report work only through the V2 handoff and only as bounded evidence. If the
research workbench or its independent figure-QA consumer is unavailable, return
`BLOCKED_DEPENDENCY`; do not claim a chart or formal report was produced.

Read [the PageRank public example](examples/pagerank-public-case.md) when a
reproducible public-record example is useful. It includes no patent full text
or drafting body.
