# Academic Research Skills V2

V2 consolidates 21 compatible capability modules into two self-contained,
portable entry points. V1.1.0 remains available and unchanged; neither V2
package depends on an installed V1 module.

## Recommended entry points

### Research Evidence Workbench

`research-evidence-workbench`

A 17-module workflow for question framing, public-source retrieval, deep
reading, evidence ledgers, method and data analysis, scientific figures,
manuscript writing, citation checks, review response, and delivery. It does not
replace the author, supervisor, or ethics review and does not guarantee
publication.

### Public Patent Evidence Workbench

`public-patent-evidence-workbench`

A four-module workflow for public patent records and families, published-claim
analysis, bounded prior-art comparison, and a human-gated research handoff. It
is `NON_LEGAL_RESEARCH` and provides no FTO, infringement, validity,
patentability, or legal guarantee.

## Verifiable contents

- a unique 21-to-2 compatibility map;
- public RAG, Palmer Penguins, battery-life, and PageRank patent examples;
- source, locator, access-date, evidence-class, and verification-state fields;
- independent scientific-figure and formal-report quality checks;
- 32 safety scenarios and 12 commercial-boundary scenarios.

## Install and verify

Extract the required Skill ZIP and place that single Skill directory in a
compatible Agent Skill location. Each core archive contains root `SKILL.md`,
`agents/openai.yaml`, `LICENSE`, and `NOTICE` files.

SkillHub team-upload ZIPs contain no embedded PNG/JPG members. Covers and icons
are uploaded separately through the platform form and bound by SHA-256 in the
channel metadata. RED and GitHub Release archives retain registered visuals;
their channel-neutral semantic hashes match the SkillHub variants.

From the Release asset directory, run:

```bash
sha256sum -c SHA256SUMS
```

A check is PASS only after a real exit-zero run. Optional runtimes, Origin
native projects, marketplace publication, and billing retain their recorded
`NOT_VERIFIED` or gated states.

## Current boundary

This document describes a local Release candidate. It is not evidence of a
published GitHub Release, SkillHub or RED listing, marketplace approval, or an
enabled payment flow. Patent drafting remains `WAITING_FOR_HUMAN`; Pro remains
`BLOCKED_GATE_WAITING_GROWTH_AND_RUNTIME`.
