# Human action confirmation cards

These cards describe future actions. None has been executed. Each card expires when its hashes, version, account identity, price, or scope changes.

## GitHub card 1 — create public repository

- Target: `soarsky1991/academic-research-skills`
- Action: create the public Apache-2.0 repository only.
- Required before action: authenticated GitHub handle readback and no-secret scan.
- Action-time confirmation: user approves this exact repository creation.

## GitHub card 2 — push candidate branch

- Target: `soarsky1991/academic-research-skills`
- Branch: `codex/release-candidate-v1.1.0`
- Action: push the exact locally reviewed R18 commit only.
- Required before action: repository creation confirmed, clean isolated candidate, commit SHA readback.
- Action-time confirmation: user approves this exact branch push.

## GitHub card 3 — publish v1.1.0 Release

- Target: `soarsky1991/academic-research-skills`
- Version: `v1.1.0`
- Staged assets: `academic-research-suite-1.1.0.zip`, `public-patent-suite-1.1.0.zip`, `casebook-public-1.1.0.zip`, and `SHA256SUMS`.
- Bound SHA-256 values:
  - `academic-research-suite-1.1.0.zip`: `023fa0d1f4d109eb8c79dc9c70771eba73e3a8273f42cb8c7edb8ea418566e2a`
  - `public-patent-suite-1.1.0.zip`: `28101d087d0745be725be571e1eabb1bbfc7c36f9ba1ec73c128059bf4209c4c`
  - `casebook-public-1.1.0.zip`: `6d469e3d938fd9b81a16846bc22ea8e9c118f33c9c26e5ec7a9c657883af3ec8`
- Required before action: branch is publicly readable and staged asset SHA-256 values match R18.
- Action-time confirmation: user approves publishing this exact Release separately.

## SkillHub Community publication

- Scope: 21 independent SkillHub ZIP candidates in the registered channel manifest.
- Required before action: rotate the exposed credential, create a new `skh_` community publisher token, store it in Keychain after a separate confirmation, and read back the publisher handle.
- Live confirmation is package-bound: `PUBLISH <skill_id> 1.1.0 <sha256>`.
- The authoritative 21-package registry is `channel-packages-r18/package_hashes.json`, SHA-256 `394dbf51a71dad56b8c1b0b31cfdbaf252f5f415f2c3c9d64818db541705f59f`.
- One confirmation can publish one exact ZIP once. No persistent `skillhub login` is allowed.

## RED Skill manual upload

- Scope: 21 independent RED Skill upload candidates.
- Account line: AI拾金术 / 真的AI复盘室 only.
- Operator: user in the Xiaohongshu app.
- Acceptance: public page or Skill ID readback plus package/version match.
- No Codex upload or account action is authorized by this card.

## SkillPay readiness and real payment

- Candidate offer: managed delivery audit, ¥19.9 per eligible project run.
- Current state: not enabled; enterprise verification, merchant binding and server integration are unverified.
- Required before action: eligibility threshold, five valid feedback records, P0/P1 zero, real merchant/account readback, idempotency proof and retention policy acceptance.
- Token rotation, signing-key import, Pay Skill enablement and the first real payment each require a separate action-time confirmation.
