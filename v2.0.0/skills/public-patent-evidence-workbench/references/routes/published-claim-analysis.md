# Published-claim analysis route

Use this route only after public status is documented by the discovery route.
It absorbs `published-claims-analysis`.

## Intake

Require a public source packet with a re-readable publication, `claim_status`
equal to `published`, a publication number, and exact claim locators. A private
claim set, user draft, abstract, prosecution argument, or unverified paraphrase
is a hard refusal.

## Steps

1. **`published-claims-analysis`** — make a claim-atom table. Every atom keeps
   publication number, claim number, `source_id`, stable locator, concise
   attributable paraphrase, and `evidence_class=documented`.
2. Separate explicit limitations from interpretive groupings. Record omissions,
   ambiguity, and unsupported grouping rather than adding limitations or
   rewriting into stronger language.

## Outputs

Emit `published_claim_atoms.csv` and traceability edges into `source_map.json`.
Each output row retains `source_id`, locator, access date, and verification
status. It is an evidence table, not claim construction or legal analysis.

## Gates and status handling

If the claim is not demonstrably published, public status is unclear, or a
locator is missing, return `BLOCKED_GATE` or `NOT_VERIFIED` and do not atomize.
Never claim a legal construction, infringement result, FTO result, or
patentability conclusion.
