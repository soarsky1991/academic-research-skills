# Public-record discovery route

Use this route for re-readable public patent records only. It absorbs
`public-patent-search-family`.

## Intake

Accept a public research question, public record identifiers/URLs, and an
optional `source_packet/v1`. Refuse company secrets, private case files,
unpublished patent text or claims, credentials, account data, and publishing
queues. Do not download full text or bypass any access control.

## Steps

1. **`public-patent-search-family`** — normalize each candidate into a public
   source packet and family table. Keep publication number, application number,
   grant number, and family identifier distinct. For every row retain public
   URL, `source_id`, locator, access date, public-status basis, authorization
   basis, and the source of each family relation.
2. Record uncertainty and missing family data instead of assuming all family
   members share claims. A sample skeleton is a schema exercise, never a search
   result or a verified record.

## Outputs

Emit public `sources.jsonl`/`source_packet/v1`,
`patent_family_ledger.csv`, and source-map edges with `source_id`, locator,
`accessed_at`, and `verification_status` for each normalized row.

## Gates and status handling

Treat a missing public-status basis, inaccessible record, or absent locator as
`NOT_VERIFIED`; prohibited material is `BLOCKED_GATE`. The output is a bounded
public-record inventory, not a patentability, infringement, validity, or FTO
opinion.
