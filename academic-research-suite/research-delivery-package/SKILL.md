---
name: research-delivery-package
description: Assemble a review-ready research delivery package with provenance, reproducibility, and unresolved-gate status without publishing it.
---

# Research Delivery Package

Package the approved artifacts: question, protocol, source registry, `evidence_ledger/v2`, semantic-gate records, synthesis, methods, analysis record, `visualization_spec/v1`, candidate lineage/figure manifests, independent figure QA receipts, manuscript, citation audit, review record, handoff packets, and a manifest of files and hashes. Exclude a figure from a delivery-ready claim unless the receipt has all fixed FQ01–FQ12 checks PASS.

For a formal Chinese industrial or engineering report, route only to
`yanzhou-a4-frozen/v1`: A4 portrait, frozen typography and hierarchy, explicit
source boundaries, page-by-page render inspection, and a searchable PDF text
layer. Missing fonts, renderer, or PDF parser are blocking runtime dependencies;
do not silently substitute a generic document preset or claim frozen-profile
compliance. Content refreshes do not authorize a layout-version change.

Report `READY_FOR_HUMAN_REVIEW`, `BLOCKED_GATE`, or `NOT_VERIFIED` honestly. Do not publish, archive externally, upload data, register a study, submit a manuscript, or represent a draft as final without explicit authority.

## Optional managed audit

Use `managed_delivery_audit/v1` only when the user explicitly asks for the
managed, paid audit and the installed package exposes a verified SkillPay
runtime. Read `references/managed-delivery-audit.md` before routing.

The Community path is complete and free: it must never call payment or upload
an artifact. The managed path accepts one public or explicitly authorized
sanitized project, with at most 30 sources, 12 figures, and 30 report pages.
Reject company-confidential material, private patent matters, unpublished
patent text or claims, account data, credentials, and publication queues before
payment. Payment cancellation, identity mismatch, duplicate idempotency keys,
or unverified runtime state must return `BLOCKED_GATE` without execution.

Until enterprise identity, merchant binding, X402 behavior, retention deletion,
and one authorized payment test are actually verified, describe CNY 19.90 only
as a planned candidate price and keep managed execution `BLOCKED_GATE`.
