# V2.0.0 public source staging scope

This directory is the versionable public-source view for the exact local
`v2.0.0-r8-release-candidate`. It adds V2 content under `v2.0.0/` only, so the
repository's V1 files and commit history remain unchanged.

## Included

- the two inspectable Skill source trees in `skills/`;
- public contracts, compatibility map, installation and migration documents;
- public capability-preview and channel-visual source assets with their hashes;
- separate-upload channel metadata, Apache-2.0 notices, and public READMEs;
- the R7 migration-package validator and its source test;
- this staging test, which checks the public-tree boundary.

## Deliberately excluded

- all seven channel and Release ZIP files, `SHA256SUMS`, catalogs, and build
  receipts; these are release artifacts, not Git source;
- V1 casebook inputs, V1 package trees, and `receipts-v2` historical records;
- local build output, platform handoff material, Figma or Canva identifiers,
  absolute machine paths, credentials, account identifiers, and private URLs.

The local R8 candidate is verified separately. Its migration-preview archive
hash is `fbae4ad380f81944d66d283e38ed25c408c2e9d3cf5492c98a2fdf021a0bb38f`.
This source view does not claim a GitHub Release, marketplace publication, or
payment activation.
