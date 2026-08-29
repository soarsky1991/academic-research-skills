# Installation and use

After local review, copy either one child Skill directory or the complete suite
using the host's documented mechanism. Every child is independently discoverable
through its own `SKILL.md` and `agents/openai.yaml`, and carries a frozen local
contract snapshot under `references/contracts/`; it does not read a sibling
Skill or a parent directory at runtime. The suite-level `contracts/` directory
exists only for package conformance and version comparison.

No Skill installs packages, downloads papers, uploads data, submits manuscripts, contacts reviewers, or publishes results. The optional publication-figure golden renderer needs a caller-supplied isolated venv with Matplotlib, Pandas, Seaborn, Pillow, and fontTools; it must never install those packages into system Python or an installed Skill.

Before installation, unpack into a fresh temporary directory, reject absolute or
`..` ZIP members, run the official Skill validator and the package's standard-
library tests, then compare the manifest hashes. The included scripts are review
and fixture tools; no installer is provided. Removing the isolated review
directory is the only uninstall simulation performed by this package.

The optional PDF fixture builder does not bundle a font. To reproduce the PDF,
set `ACADEMIC_CJK_FONT` to an authorized local CJK TrueType font. Record its
hash in the run receipt. If no suitable font is available, the builder returns
`BLOCKED_RUNTIME_DEPENDENCY`; it must not claim the frozen profile passed.

For a complete workflow, begin with `academic-research-orchestrator` or invoke a focused Skill directly. Keep sources, data, analysis records, and human approvals in the project work area rather than inside the installed Skill package.

The figure chain is `visualization_spec/v1` → candidate renderer → independent
`figure_qa_receipt/v1`. Candidate manifests and lineage records never carry
`PASS`; only a receipt with every fixed FQ01–FQ12 check passing may support a
technical figure-readiness statement. The optional Origin adapter only reports
`NOT_VERIFIED` without a separately authorized, verifiable runtime and never
creates `.opju` files.
