# SkillHub candidate release

The standard core Skills keep portable OpenAI-compatible frontmatter. SkillHub
currently requires `slug`, `version`, and `displayName`; the channel builder
adds those fields only to derived SkillHub staging copies.

Every derived package must pass:

```bash
skillhub --skip-self-upgrade publish channel-packages/skillhub/<skill-id> --dry-run --json
```

No token is needed for dry-run. Live publish is blocked until a package-bound
confirmation card is approved and a rotated `skh_` token is available from
Keychain.
