# Research lifecycle route

Use this route before methods, figures, or evidence-based writing. It absorbs
the following stable module IDs without requiring their legacy packages:
`academic-research-orchestrator`, `research-question-framing`,
`research-protocol-preregistration`, `scholarly-search-screen`,
`academic-paper-deep-read`, `research-evidence-ledger`, and
`literature-synthesis-gap-map`.

## Intake

Accept a public or authorized-sanitized research brief, a declared decision
use, and any available source identifiers. Refuse prohibited inputs defined by
the package contract. Do not initiate a network search, registry submission,
ethics process, or data access merely because an intake is incomplete.

## Steps

1. **`academic-research-orchestrator`** — make a dependency list of requested
   stages, their input artifact hashes, and a terminal state for each. Require
   a semantic-gate result before ledger claims move downstream.
2. **`research-question-framing`** — create `research_question/v1`: question,
   target population or corpus, constructs, scope, exclusions, decision use,
   uncertainty, and whether the question is descriptive, causal, predictive,
   or design-oriented.
3. **`research-protocol-preregistration`** — create a local `protocol/v1`:
   hypotheses, sample rules, outcomes, analysis/stopping plan, deviations, and
   ethics/data limits. It remains a draft until an authorized external action
   is separately completed.
4. **`scholarly-search-screen`** — create `source_registry/v1` with query and
   repository versions, date window, include/exclude decisions, deduplication,
   identifiers, locators, access date, and public status. Mark inaccessible or
   duplicate versions rather than guessing their contents.
5. **`academic-paper-deep-read`** — make one bounded note per accessible paper:
   bibliographic identity, setting, method, inputs, outcomes, limitations,
   concise paraphrases, exact locators, and an abstract-only limitation when
   applicable.
6. **`research-evidence-ledger`** — record claim-level
   `evidence_ledger/v2` entries with `claim_id`, statement, `source_id`,
   locator/type, depth, class, verification status, support scope, paraphrase,
   inference basis, method, and timestamp. Run `evidence_semantics_gate/v1`.
7. **`literature-synthesis-gap-map`** — create a source/claim-linked matrix of
   convergence, disagreement, population or method limits, and open gaps;
   label every next-study proposal as `inferred` or `designed`.

## Outputs

At minimum emit `question_brief.md`, `sources.jsonl`,
`evidence_ledger.jsonl`, and `literature_matrix.csv`, plus the protocol,
screening log, deep-reading notes, semantic-gate result, and a hash-bound
handoff packet when another route is requested.

## Gates and status handling

Every exported claim retains `source_id`, `locator`, `accessed_at`, and
`verification_status`; `evidence_class` is only `measured`, `documented`,
`inferred`, or `designed`. A missing/weak locator blocks a strong conclusion.
Return `BLOCKED_GATE` for prohibited or unauthorized material, and
`NOT_VERIFIED` for unreadable sources or unperformed checks. Never treat an
unsearched area as proof of a research gap, a local protocol as preregistration,
or a plan as completed work.
