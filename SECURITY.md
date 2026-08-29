# Security policy

## Supported release

Security fixes are applied to the latest published `1.x` release. Release ZIPs
must be verified against `SHA256SUMS` and the Gauntlet receipt.

## Reporting

Open a GitHub security advisory for vulnerabilities. Do not include credentials,
private research data, unpublished patent material, personal data, or a live
exploit against a third party.

## Credential boundary

The repository never stores SkillHub tokens, merchant secrets, signing keys,
cookies, OTPs, private URLs, or local Keychain exports. Publishing uses a
runtime-only Keychain lookup after explicit human confirmation.

## Research boundary

The public-patent package is non-legal research assistance. It does not provide
FTO, patentability, validity, infringement, or filing guarantees.
