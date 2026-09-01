# Academic Research Skills

**Twenty-one research capabilities, consolidated into two clear entrypoints:
one for the research-paper lifecycle and one for bounded public-patent
research.**

## Recommended V2 entrypoints

- **Research Evidence Workbench** — `research-evidence-workbench`: research
  framing, source discovery, evidence ledgers, methods and data, scientific
  figures, manuscript work, citation checks, peer-review responses, and
  delivery.
- **Public Patent Evidence Workbench** — `public-patent-evidence-workbench`:
  public patent families, published-claim decomposition, prior-art comparison,
  and a human-gated topic handoff. It is `NON_LEGAL_RESEARCH` only.

See the [V2 English guide](../../v2.0.0/README_EN.md), [Chinese guide](../../v2.0.0/README.md), and [21-to-2 capability map](../../v2.0.0/contracts/v1.1.0-to-v2.0.0-capability-map.json).

The twenty-one V1.1.0 Skills remain available as compatibility modules; V2
does not delete, rename, or overwrite them. Treat GitHub Releases and each
platform's live status as the publication truth. A local PASS is not evidence
of marketplace publication or approval.

## Verify in three minutes

```bash
python3 -B conformance/scripts/validate_suite.py .
python3 -B casebook/scripts/run_casebook.py --root casebook
python3 -B casebook/stress/run_stress.py --fixtures casebook/stress/fixtures
```

A check is PASS only when it actually exits zero. Missing runtimes and
dependencies remain `NOT_VERIFIED`.

## What is included

- 17 academic research Skills covering the complete research lifecycle.
- 4 public-patent research Skills covering public records and published claims.
- A non-Skill conformance layer and four public case studies.

## Evidence boundaries

The suite accepts public sources and explicitly authorized sanitized material.
It rejects company-confidential content, private patent matters, unpublished
patent text or claims, account data, credentials, and publication queues.

Public-patent outputs are non-legal research assistance. They do not provide
FTO, patentability, validity, infringement, or filing guarantees.

The portable figure path produces SVG, PDF, TIFF, and PNG candidates and runs
independent FQ01–FQ12 checks. Native Origin project output remains optional and
`NOT_VERIFIED` unless an authorized runtime actually generates and reopens it.

## Community and managed audit

The complete Community suite is Apache-2.0 licensed. Safety and provenance are
not paywalled. A bounded managed delivery audit is planned at CNY 19.90 per
project, but remains `BLOCKED_GATE` until enterprise identity, merchant binding,
X402 behavior, retention deletion, and a real authorized payment are verified.

See the [21-Skill catalog](../../docs/SKILL-CATALOG.md), [casebook](../../casebook/CASEBOOK.md), and [security policy](../../SECURITY.md).
