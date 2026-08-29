---
name: public-patent-search-family
description: Find and normalize patent records that are publicly available, preserving publication identifiers, family identity, public-status evidence, and reproducible locators.
---

# Public patent search and family normalization

Use this Skill only for a research question whose inputs and sources are public
and re-readable. Start with [the public input contract](references/contracts/skill-contracts.md); a positive
prohibited flag is a refusal. Do not read, retain, summarize, or infer from
private case files, corporate confidential material, unpublished patent text,
unpublished claim drafts, credentials, social-account data, or publishing queues.

For every candidate, record the publication number, public URL, access date,
public-status basis, authorization basis, and a locator. Keep publication number,
application number, grant number, and family identifier as separate fields. A
family relationship is a documented relation, not proof that every family member
has identical claims. Mark missing family data rather than guessing.

Expected outputs are a public source packet and a family table. Every normalized
row must connect to its source ID through [the traceability contract](references/contracts/skill-contracts.md).
The Skill does not download full text, bypass access controls, or provide a
patentability, infringement, or freedom-to-operate opinion.

The sample `fixtures/public-sample/US6285999B1.source.json` is a structural
public-record skeleton only. It is not a search result and must be independently
verified before use.
