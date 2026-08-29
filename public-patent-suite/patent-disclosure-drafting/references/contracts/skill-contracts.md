# Skill-local contract snapshot

This file is a self-contained execution boundary copied into every independent
Skill. The suite-level JSON Schemas are authoritative for conformance testing;
this snapshot is the portable runtime reference when a Skill is installed by
itself.

## Identity and input boundary

- `line_id`: `ACADEMIC_SKILL`
- `product_id`: `ACADEMIC-SKILL-001`
- Allowed: public academic sources, publicly verifiable patent records and
  published claims, user-authorized sanitized materials, and explicitly marked
  synthetic safety fixtures.
- Refuse: confidential material, private cases, unpublished patent text,
  unpublished claim drafts, credentials, social-account data, and publish
  queues. Do not repeat refused content in a receipt.
- Never install, log in, publish, push, deploy, bill, upload, submit, or mutate
  external configuration.

## Portable handoff

Except for an orchestrator creating revision zero, accept a
`research_passport/v1` plus `handoff_packet/v1`. Verify contract versions,
relative artifact paths, SHA-256 values, source depth, open gates, and producer
status before use. Reject a mismatch instead of producing downstream prose.
Outputs must include a new relative-path artifact manifest and a new handoff;
`READY` from a producer is not consumer acceptance.

For a cross-package public-patent figure route, the handoff must additionally
bind `from_package_id=public-patent-suite`,
`to_package_id=academic-research-suite`,
`route_purpose=PUBLIC_PATENT_FIGURE`, both passport hashes, an explicit
artifact allowlist and allowed published `claim_id` list, public-source and
published-claim gate hashes, and `legal_scope=NON_LEGAL_RESEARCH`. Only public
family ledgers, published-claim atoms, traceability, bounded risk tables and
evidence ledgers/gates may cross. Drafting artifacts, patent bodies, private
cases and unpublished text are always refused.

## Evidence ledger v2

Every factual record carries a unique `claim_id`, bounded statement,
`source_id`, stable locator and locator type, evidence depth, one of
`measured/documented/inferred/designed`, verification status, support scope,
short quote or paraphrase, inference basis, verification method and timestamp.
`inferred` requires an explicit parent chain and basis. `designed` is a proposal
and never enters factual coverage. Abstract-only evidence cannot support
full-text mechanisms, parameters, decoder-stage details, or unreported numbers.

Before synthesis and before delivery, run `evidence_semantics_gate/v1` for hash
resolution, authorization, locator readback, depth sufficiency, scope alignment,
class consistency, quantitative fidelity, contradiction disclosure, inference
DAG, artifact coverage, published-claim fidelity, and execution receipts.
Missing or not-verifiable evidence blocks the affected claim.

## Scientific figure chain

The portable chain is fixed as
`visualization_spec/v1 -> data_lineage_manifest/v1 -> figure_manifest/v1 ->
figure_qa_receipt/v1`. The spec binds the evidence/result, input and profile
hashes and defines units, sample size, uncertainty, caption, alt text and
excluded claims. The renderer may emit only `RENDERED_CANDIDATE`, `BLOCKED` or
`NOT_VERIFIED`; it cannot certify its own work. The independent QA receipt is
the only figure PASS authority and must bind the spec, lineage, profile,
manifest and every artifact hash.

Required QA IDs are FQ01-FQ12. Applicable checks require 100% provenance and
100% PASS, with P0=0 and P1=0: self-contained accessible SVG; vector PDF with
all fonts embedded; TIFF at least 600 DPI; PNG at least 300 PPI; physical-size
error at most 1%; final text at least 8 pt (8.5 pt in Yanzhou); redundant
non-color encoding; units, sample size and uncertainty where applicable; no
missing glyphs, clipping, overlap or legend occlusion. A cited figure without
a hash-matched PASS receipt blocks manuscript delivery.

`origin-project-adapter` is optional and read-only. Without a licensed Origin
runtime, an actual `.opj/.opju` source, unchanged before/after source hashes,
export hashes and successful reopen evidence, it records `NOT_APPLICABLE` or
`NOT_VERIFIED`, never PASS. Portable publication QA does not imply native
Origin execution.

## Public patent exception and drafting gate

Published claims are accepted only in the public-patent package when publication
status and a stable publication/claim locator are re-readable. This exception
does not admit private or unpublished claims. Patent comparisons are research
assistance, not FTO, validity, infringement, claim-construction, or patentability
opinions.

Before patent drafting, `topic_selection_gate/v1` must be a non-synthetic,
unexpired human approval bound to the exact input, source packet, and passport
hashes. Before that approval, produce only a blocked handoff; no disclosure,
specification, claim heading, outline, or body. Any approved local draft is
private generated output, evidence class `designed`, and excluded from public
fixtures and distributable packages.

## Status truthfulness

Actual command, environment, exit code, artifact hash, and timestamp are needed
for `PASS`. Missing dependencies or execution are `NOT_VERIFIED`. A clean
package may be `READY_FOR_HUMAN_REVIEW`; that status is not installation,
publication, submission, deployment, or legal approval.
