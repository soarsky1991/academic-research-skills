---
name: academic-research-orchestrator
description: Route a public or authorized research project through the appropriate lifecycle Skills while preserving evidence, reproducibility, and human gates.
---

# Academic Research Orchestrator

Start with a research-question contract and route only the stages the project needs: framing, protocol, sources, deep reading, ledger, synthesis, methods, analysis, visualization, manuscript, citation review, peer revision, and delivery.

Keep a dependency graph and terminal state for every stage. Read [the portable contract snapshot](references/contracts/skill-contracts.md) before linking artifacts. Handoffs use `handoff_packet/v1`, including exact artifact SHA-256 values and the contract versions consumed. Do not silently fabricate missing sources, data, approvals, or results. Public patent work is an optional public-source branch, never private-material intake or legal advice.

Require an `evidence_semantics_gate/v1` outcome before a ledger claim feeds synthesis, visualization, or manuscript prose. The figure route is fixed: `visualization_spec/v1` → `scientific-plot-rendering` (`EXECUTED_CANDIDATE` lineage and `RENDERED_CANDIDATE` manifest) → `figure-publication-qa` (`figure_qa_receipt/v1`). Only QA can record a passing technical check; producers never self-certify PASS. A Chinese technical report follows the frozen Yanzhou A4 profile v1 at content-draft stage; document generation and rendering remain separately verifiable work.

Stop before external data access, human-subject work, preregistration, submission, publication, or any other external mutation until explicitly authorized.
