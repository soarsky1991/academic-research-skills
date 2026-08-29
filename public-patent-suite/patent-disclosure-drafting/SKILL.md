---
name: patent-disclosure-drafting
description: Prepare a human-gated patent disclosure drafting handoff from public research, while refusing private or unpublished material and producing no pre-gate drafting body.
---

# Human-gated disclosure drafting

This Skill is a gatekeeper, not an automatic patent writer. First validate [the public input contract](references/contracts/skill-contracts.md)
and [the public source packet contract](references/contracts/skill-contracts.md). Before a human topic decision, return only a
scope summary, evidence map, risks, open questions, and a blocked placeholder.
The placeholder must contain `BLOCKED_HUMAN_TOPIC_GATE` and no chapter headings
or drafting body.

Drafting can begin only when [the topic-selection gate](references/contracts/skill-contracts.md)
contains `status=APPROVED_BY_HUMAN`, `actor_type=human`,
`synthetic_test_fixture=false`, and exact SHA-256 bindings for both the input
contract and source packet. `WAITING_FOR_HUMAN`, model approval, synthetic
approval, missing actor, or a hash mismatch remains blocked. Never claim that a
model or test fixture is a human approver.

Even after approval, public research supports only explicitly documented facts;
designed embodiments and proposed claim language must be labeled as designed.
Private case material, confidential invention disclosures, unpublished patent
text, unpublished claim drafts, credentials, social-account data, and publishing
queues remain refusals at every stage.

The package must not contain a non-empty disclosure, specification, or claim
draft before the gate. The sample under `fixtures/public-sample/` therefore has
only a blocked placeholder and public-record metadata.
