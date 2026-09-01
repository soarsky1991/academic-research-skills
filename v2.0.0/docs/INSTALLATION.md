# Install and verify V2 locally

V2.0.0 consists of two independent folders. Install only the one matching the
work: `research-evidence-workbench` for research, or
`public-patent-evidence-workbench` for public-patent research.

For installation, extract the selected Skill ZIP and place its one top-level
Skill directory in a compatible Agent Skill location. Confirm that the
extracted directory contains `SKILL.md`, `agents/openai.yaml`, `LICENSE`, and
`NOTICE`. No repository checkout, builder, or test suite is required to use
that installed Skill.

For an offline verification of the migration-and-case-preview ZIP, extract that
archive into a new temporary directory and run its bundled, hermetic checks:

```sh
cd academic-skill-v2-migration-and-cases
python3 package_validator.py
python3 -m unittest discover -s tests -v
```

These checks validate only files included in that archive. Building a new
candidate from a source repository is an optional repository-maintainer step,
not an installation step, and is intentionally outside this package.

Do not install from a ZIP with absolute paths, duplicate members, symlinks, or
unexpected nested `SKILL.md` files. No V2 build or uninstall operation touches
the frozen V1.1.0 packages.
