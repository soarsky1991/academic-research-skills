# Method and analysis route

Use this route only after a question and data authority/scope have been
declared. It absorbs `research-methods-design` and
`data-analysis-reproducibility`.

## Intake

Accept `research_question/v1`, an optional protocol, authorized input IDs or
hashes, and the intended analysis type. Do not access personal, restricted, or
unapproved data to complete a template.

## Steps

1. **`research-methods-design`** — create a methods specification covering
   design type, unit, sampling, measurements, procedure, confounders, validity
   threats, feasibility limits, and ethics/consent escalation. Mark all
   proposed choices `designed` until observations exist.
2. **`data-analysis-reproducibility`** — create `analysis_record/v1` with
   authorized input identifiers/hashes, split and preprocessing boundary,
   transformations, code/environment versions, seed, outputs, validation
   checks, exploratory/confirmatory designation, and protocol deviations.
   Fit preprocessing only on the training portion; record leakage findings
   rather than silently correcting them.

## Outputs

Emit a method specification, an analysis record, data-lineage manifest,
leakage/deviation audit, result registry, and output hashes. A model metric,
table, or figure may enter another route only through its lineage and analysis
record.

## Gates and status handling

Human-subject, consent, protected-data, or unauthorized-access questions are
`BLOCKED_GATE`. Missing inputs, environment, code, seed, execution log, or
output hashes yield `NOT_VERIFIED`; a stated plan is never a reproduced result.
Keep exploratory results distinct from confirmatory results and do not convert a
sample-size target or power plan into an observation.
