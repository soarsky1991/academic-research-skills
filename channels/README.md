# Channel release workpack

All channel bundles are derived from the allowlisted public staging tree. They
must never be built from the user-home Git root or the deprecated monolith.

- `skillhub`: platform-specific frontmatter adapters and dry-run receipts.
- `redskill`: manual upload bundles, order, copy, and human handoff.
- `github`: bilingual repository copy and release metadata.

Generated ZIPs are written to the gitignored `channel-packages/` directory.
Generation is not publication, upload, login, billing, or platform approval.
