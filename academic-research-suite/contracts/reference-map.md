# Academic research suite contract map

This suite is a clean-room workflow map, not a bundled corpus or a dependency installer. Each Skill accepts public, user-authorized, or synthetic test data only; it never reads private research records by default.

| Contract name | Minimum fields | Producer | Consumers |
| --- | --- | --- | --- |
| `research_question/v1` | question, scope, exclusions, decision use | question-framing | all downstream Skills |
| `protocol/v1` | hypotheses, outcomes, population, analysis plan, deviations | protocol-preregistration | methods, data, manuscript |
| `source_registry/v1` | source_id, identifier, locator, access date, public status | scholarly-search-screen | deep-read, ledger, citation |
| `evidence_ledger/v2` | claim, source locator/type/depth, class, support scope, verification method/time | evidence-ledger | synthesis, visualization, manuscript, citation |
| `evidence_semantics_gate/v1` | claim_id, locator/depth sufficiency, support scope, independent status | citation-integrity | synthesis, visualization, manuscript |
| `handoff_packet/v1` | from/to Skill, artifact paths and SHA-256, contract versions, status | orchestrator | every downstream Skill |
| `public_patent_figure_handoff/v1` | package/passport/source/input/gate hashes, artifact and claim allowlists, public-only and non-legal constants | public-patent-suite | visualization specification, rendering and figure QA |
| `analysis_record/v1` | input hashes, code version, environment, outputs, deviations | reproducibility | visualization, manuscript, delivery |
| `review_record/v1` | comment_id, decision, response, changed artifact | peer-review-revision | delivery |

Evidence classes are `measured`, `documented`, `inferred`, and `designed`. Do not promote a lower class through wording alone. A source registry entry is not proof that a claim is supported; claims must retain a locator. Each independently installed Skill carries its own `references/contracts/skill-contracts.md` snapshot for `evidence_ledger/v2` and `evidence_semantics_gate/v1` runtime boundaries.

Every handoff is an explicit `handoff_packet/v1`: a downstream Skill may consume only the listed artifacts and must preserve the terminal status. A `PASS` semantic gate means only that the stated support scope is adequate; it is not a performance, generalizability, or publication conclusion.

## Frozen report profile

Chinese technical-report content may use the frozen **Yanzhou A4 profile v1** before any generic document preset. The profile governs report structure and content constraints, not a promise that a DOCX/PDF was generated or rendered. A missing font or unavailable renderer is `NOT_VERIFIED`; do not claim frozen-profile output validation.

## Public-patent extension boundary

Public patent material may be registered as a public source only when its public status and locator are verified. A cross-suite figure route must validate `public_patent_figure_handoff/v1` and both hash-bound research passports before consuming its allowlisted artifacts and claim IDs. Published claims may be cited as public records, but no private patent text, unpublished claim draft, patent body, drafting artifact, FTO advice, validity conclusion, or filing action belongs in this suite.
