---
name: figure-publication-qa
description: Check rendered scientific figures against a declared publication profile, manifest hashes, and accessibility requirements without approving publication.
---

# Figure Publication QA

Accept a `figure_manifest/v1` and `publication_figure_profile/v1`. Check required formats, headers, pixel dimensions, hashes, non-empty artifacts, SVG accessibility metadata, and profile boundaries. Emit `figure_qa_receipt/v1` with actual command and exit status.

Return `NOT_VERIFIED` when a required parser or renderer is absent; do not treat a file extension as proof of valid content. A passing receipt is review evidence, not submission or publication permission. Read [the local contract snapshot](references/contracts/skill-contracts.md).
