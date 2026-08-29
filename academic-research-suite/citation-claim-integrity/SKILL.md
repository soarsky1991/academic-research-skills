---
name: citation-claim-integrity
description: Audit whether manuscript claims, citations, figures, and tables remain connected to the exact source or analysis evidence they represent.
---

# Citation Claim Integrity

Check each externally checkable statement for a source or analysis record, exact locator, evidence class, and fit between wording and support. Check figures and tables independently; a bibliography entry alone is not traceability.

Return bounded findings: unsupported, over-broad, wrong-version, locator-missing, interpretation-labeled, or supported. Record the resulting per-claim `evidence_semantics_gate/v1` status, including locator and evidence-depth sufficiency. For a rendered figure, audit the spec/input/profile/artifact hash closure and require an independent `figure_qa_receipt/v1`; do not upgrade a rendering candidate to PASS. Do not silently repair a citation by inventing a locator. The downstream handoff must retain both the ledger/v2 record and its semantic-gate result.
