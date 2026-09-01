# ACADEMIC-SKILL-001 V2 distribution source

This directory is the local source of truth for the V2.0.0 two-entrypoint
distribution. It does not replace or mutate the frozen V1.1.0 module packages.

- `research-evidence-workbench` is the 17-module research workflow.
- `public-patent-evidence-workbench` is the 4-module public-patent research workflow.
- `public-release/README.md` and `public-release/README_EN.md` are the public
  V2 recommended-entry copy; `public-release/RELEASE_NOTES.md` is the local
  GitHub Release candidate text.

The mapping in `contracts/v1.1.0-to-v2.0.0-capability-map.json` is normative:
every legacy module appears exactly once. Run `scripts/build_v2_distribution.py`
from this directory to create deterministic local channel and release artifacts.
The builder never publishes, logs in, or calls an external service.

The SkillHub channel ZIPs intentionally omit embedded visual binaries because
the team-upload frontend filters those members. Their channel metadata binds
the separately uploaded cover and icon by SHA-256. RED and Release ZIPs retain
the registered visuals; channel-neutral semantic hashes prove both variants
carry the same core Skill content.
