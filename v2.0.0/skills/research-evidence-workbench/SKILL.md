---
name: research-evidence-workbench
description: Turn a public or authorized research project into a traceable lifecycle from question framing through analysis, figures, manuscript review, and a delivery package; never claims publication or replaces human oversight.
license: Apache-2.0
metadata:
  product_id: ACADEMIC-SKILL-001
  package_version: 2.0.0
---

# Research Evidence Workbench

Use this Skill for a research project that needs one evidence-preserving route
from question framing to a reviewable delivery package. Select only the route
needed by the project; do not fabricate unrun analysis, unavailable sources,
or figure-QA results.

## Input boundary

Accept public academic sources, public datasets, and user-authorized sanitized
materials. Reject company secrets, private cases, unpublished patent text or
claims, account data, credentials, and publish queues. This Skill does not
replace the author, supervisor, ethics review, peer review, or a journal; it
does not guarantee publication.

## Route the work

Read [the route and module map](references/routes-and-modules.md), then choose
one or more of these routes in dependency order. Each linked route reference is
self-contained; do not look for or require a legacy Skill installation.

1. [`research-lifecycle`](references/routes/research-lifecycle.md) — question,
   protocol, search, deep reading, evidence ledger, and synthesis/gap map.
2. [`method-analysis`](references/routes/method-analysis.md) — method design,
   data lineage, reproducible analysis, and leak checks.
3. [`evidence-figure`](references/routes/evidence-figure.md) — visualization
   specification, rendering, independent figure QA, and optional local Origin
   adapter detection.
4. [`writing-review-delivery`](references/routes/writing-review-delivery.md) —
   manuscript drafting from registered evidence, claim/citation integrity,
   revision response, and delivery package.

Every conclusion must cite `source_id`, `locator`, `accessed_at`, and
`verification_status`. Keep `evidence_class` as one of `measured`,
`documented`, `inferred`, or `designed`; never upgrade it automatically.

## Outputs and gates

Use the fields in [the package contract](contracts/input-output-contract.v2.json)
and [the aggregate receipt schema](contracts/aggregate_run_receipt.v2.schema.json).
An aggregate receipt only references module receipts by hash and may never mark
a module PASS that lacks an actual PASS receipt. Figure production and figure
QA are distinct: a rendered figure is not publication-ready until independent
QA has recorded its result. `managed_delivery_audit/v1` is a disabled Pro
option until its separate growth, agreement, and payment gates pass.

For public examples and their source boundaries, read
[case routes](examples/case-routes.md). Use the frozen 砚舟 A4 profile for a
formal Chinese industry or engineering report when the environment supports it;
otherwise report the missing runtime as `NOT_VERIFIED`.
