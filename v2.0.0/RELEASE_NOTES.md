# v2.0.0 — Two-entrypoint Community candidate

## Highlights

- Consolidates the frozen V1.1.0 capability set from 21 discoverable modules
  into two self-contained distribution Skills: one 17-module academic workflow
  and one four-module public-patent research workflow.
- Preserves every V1 module identifier in a unique capability map without
  deleting, renaming, or overwriting V1 packages.
- Adds public-case previews, evidence-linked channel assets, deterministic ZIP
  builds, package-local Apache-2.0 notices, and a Release-only checksum file.
- Keeps scientific-figure QA independent from figure production and preserves
  inherited `NOT_VERIFIED` states instead of upgrading them during aggregation.
- Keeps public-patent work bounded to `NON_LEGAL_RESEARCH` and leaves the human
  drafting gate at `WAITING_FOR_HUMAN`.

## Release assets

- `research-evidence-workbench-2.0.0.zip`
- `public-patent-evidence-workbench-2.0.0.zip`
- `v2-migration-and-case-previews-2.0.0.zip`
- `SHA256SUMS`

Run `sha256sum -c SHA256SUMS` from the directory containing these four files.
The checksum list intentionally contains only the three Release ZIP basenames.

## Known non-blocking limitations

- Native Origin project generation remains optional and `NOT_VERIFIED`.
- Fresh execution of optional analysis/document runtimes depends on the caller's
  environment; no dependencies are bundled or automatically installed.
- Human five-second recognition testing and the full Canva page-panel review
  remain human-review items.
- Pro/SkillPay configuration, marketplace publication, and real payment or
  refund flows are not part of this Release candidate.

## External actions

No GitHub Release, SkillHub submission, RED Skill upload, deployment, login,
billing activation, or payment is performed by the V2 builder.
