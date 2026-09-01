# Human-gated drafting handoff route

This route is an evidence handoff only. It absorbs `patent-disclosure-drafting`
and starts at `WAITING_FOR_HUMAN`.

## Intake

Require a public source packet, family ledger, published claim atoms (if used),
bounded comparison/risk records, open questions, and an exact input SHA-256.
The topic-selection gate must retain `status=WAITING_FOR_HUMAN` unless a real
human has supplied a non-synthetic approval bound to the exact source-packet
and input hashes.

## Steps

1. **`patent-disclosure-drafting`** — before approval, produce only a scope
   summary, evidence map, risks, open questions, and a blocked placeholder
   containing `BLOCKED_HUMAN_TOPIC_GATE`. The placeholder has no chapter
   headings and no drafting body.
2. Validate that any future approval has `status=APPROVED_BY_HUMAN`,
   `actor_type=human`, `synthetic_test_fixture=false`, and exact source/input
   SHA-256 bindings. Model approval, fixture approval, missing actor, or a hash
   mismatch stays blocked.
3. Handoff public evidence to a research figure/report consumer only through
   `public_patent_evidence_handoff/v2`; if that consumer or independent figure
   QA is unavailable, report `BLOCKED_DEPENDENCY` rather than a produced chart.

## Outputs

Before the gate, emit `public_patent_evidence_handoff/v2`, source-map hashes,
the blocked placeholder, and a gate receipt. Do not emit a disclosure,
specification, claims draft, legal analysis, or legal conclusion. This route
does not change the gate or submit anything externally.

## Gates and status handling

`WAITING_FOR_HUMAN` is the normal initial terminal state. Any failed input,
public-status, or hash check is `BLOCKED_GATE`; a missing downstream consumer is
`BLOCKED_DEPENDENCY`. The aggregator must never replace a real approval or
upgrade any of these states. Even after a human decision, public evidence is
only documented or designed as recorded and remains `NON_LEGAL_RESEARCH`.
