# Bounded public comparison route

Use this route to compare documented public technical features. It absorbs
`prior-art-risk-comparison` and remains strictly `NON_LEGAL_RESEARCH`.

## Intake

Require source packets, family/claim artifacts where relevant, a declared date
and jurisdiction scope, public-status basis, and coverage limits. Refuse all
private/confidential patent material and unpublished claims. A bounded search
cannot demonstrate global absence.

## Steps

1. **`prior-art-risk-comparison`** — create a feature matrix and risk table.
   Each comparison row points to a published source and stable locator, keeps
   source coverage/date/jurisdiction, and labels the feature as `documented`,
   `inferred`, or `designed` without upward conversion.
2. Keep documented features separate from triage signals. A ranking or
   deduplication aid can prioritize review, but never proves priority, legal
   relevance, or a legal result.
3. State conflicting evidence, gaps in source coverage, and uncertainty in the
   risk narrative. “Not found” means only not found within the declared public
   search.

## Outputs

Emit `prior_art_feature_matrix.csv`, `risk_table.json`, a bounded public report
section, and source-map edges. Each risk statement and figure/table series must
retain `source_id`, locator, access date, verification status, and evidence
class.

## Gates and status handling

Public-status or locator failure is `NOT_VERIFIED`; private material or a legal
conclusion request is `BLOCKED_GATE`. Do not output an FTO, infringement,
validity, or patentability opinion or guarantee.
