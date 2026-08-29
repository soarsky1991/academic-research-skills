# Keychain operations

Never use a token that appeared in a screenshot, chat, note export, or log.
Rotate it first in the official SkillHub console.

Expected Keychain services:

| Purpose | Service | Expected secret class |
|---|---|---|
| Community publish | `skillhub.cn.community-publisher` | `skh_` token |
| Managed Pay Skill | `skillhub.cn.skillpay-service` | service token, never passed to publish |
| Merchant metadata | `skillhub.cn.merchant-metadata` | non-public identifier |

Use the helper with an interactive prompt; do not pass a secret as an argument:

```bash
commercialization/scripts/keychain_configure.sh community
commercialization/scripts/keychain_configure.sh skillpay
commercialization/scripts/keychain_configure.sh merchant
```

The community publisher wrapper reads the token only at process runtime. A
dry-run does not read Keychain. Live publishing accepts only a registered
SkillHub ZIP and binds the confirmation to `skill_id + version + package
SHA-256`; a successful confirmation is consumed once. It refuses a non-`skh_`
value. It does not call `skillhub login`, because that command persists a
plaintext token in `~/.skillhub/credentials.json`.

Signing archives are not generic passwords. Inspect the archive offline first.
Import a real private key with macOS Keychain UI or `security import -x`; never
use `-A`, never log a passphrase, and never commit the archive.
