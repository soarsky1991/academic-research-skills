---
name: research-evidence-ledger
description: Maintain a claim-level evidence ledger that preserves source locators, verification status, and non-upgradable evidence classes.
---

# Research Evidence Ledger

Produce `evidence_ledger/v2` records with claim ID, bounded statement, source ID, locator and locator type, evidence depth, evidence class, verification status, support scope, paraphrase, inference basis, verification method, and timestamp. Use only `measured`, `documented`, `inferred`, or `designed`.

Never upgrade an evidence class through prose confidence. Missing or weak locators block a strong claim. Run `evidence_semantics_gate/v1` before exporting ledger claims to synthesis, figures, or manuscript sections, then create a `handoff_packet/v1` with artifact hashes. Read [the portable contract snapshot](references/contracts/skill-contracts.md) first.
