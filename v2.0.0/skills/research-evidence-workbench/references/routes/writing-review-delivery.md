# Writing, review, and delivery route

Use this route after evidence, methods, analysis, and figure handoffs are
available. It absorbs `academic-manuscript-writing`, `citation-claim-integrity`,
`peer-review-revision`, and `research-delivery-package`.

## Intake

Require ledger entries and semantic-gate results for factual claims, analysis
records for results, and an independent figure-QA receipt for any referenced
figure. A manuscript can be a draft without an external submission or approval.

## Steps

1. **`academic-manuscript-writing`** — draft auditable background, methods,
   results, interpretation, limitations, and future work. Link factual
   conclusions to ledger claims or analysis records; separate observation from
   interpretation. Reference figures only when FQ01–FQ12 are all `PASS`.
2. **`citation-claim-integrity`** — audit each checkable statement, figure, and
   table for exact source/analysis evidence, locator, evidence class, wording
   fit, spec/input/profile/artifact closure, and independent QA. Record
   `supported`, `unsupported`, `over-broad`, `wrong-version`,
   `locator-missing`, or `interpretation-labeled` rather than inventing repair.
3. **`peer-review-revision`** — record each authentic reviewer comment in
   `review_record/v1`: scope, decision, response, changed artifact, evidence
   basis, and unresolved issue. Classify factual correction, interpretation
   change, added analysis, or declined request.
4. **`research-delivery-package`** — assemble approved artifacts, semantic
   gates, manifests/hashes, candidate figures, independent QA receipts,
   manuscript, citation audit, review record, and handoff packets. For a formal
   Chinese industry/engineering report, use only frozen 砚舟 A4 portrait profile
   with page render inspection and a searchable PDF text layer.

## Outputs

Emit `report.md`, manuscript/revision materials, claim-citation audit,
review-record, file manifest, and delivery receipt. DOCX/PDF reports are
`NOT_VERIFIED` unless their actual document/render/font/text-layer checks are
recorded; never replace frozen 砚舟 with a generic preset.

## Gates and status handling

Missing evidence, unresolved semantic gate, or incomplete figure QA blocks the
related conclusion. Return `READY_FOR_HUMAN_REVIEW`, `BLOCKED_GATE`, or
`NOT_VERIFIED` honestly; never submit, publish, upload, or archive externally.
`managed_delivery_audit/v1` is a disabled Pro route: the Community path is free
and cannot call payment. Keep it `BLOCKED_GATE` until verified enterprise,
merchant, retention, idempotency, and authorized payment gates independently
pass.
