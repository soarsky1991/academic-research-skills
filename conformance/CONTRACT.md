# ACADEMIC-SKILL-001 conformance

This directory is a non-Skill verification layer for two independently installable packages. It is never copied into a user Skill directory as an invokable Skill.

The authoritative package and Skill inventory is `../suite-manifest.v1.json`. A README, release note, or marketing statement cannot add an implemented capability. A capability exists only when its manifest entry, `SKILL.md`, `agents/openai.yaml`, contracts, tests, and required example artifacts agree.

Core boundaries:

- `line_id` is `ACADEMIC_SKILL`; `product_id` is `ACADEMIC-SKILL-001`.
- Inputs may contain public academic sources, public verified patent records and published claims, user-authorized sanitized materials, and synthetic negative-test fixtures.
- Corporate confidential material, private cases, unpublished patent text, unpublished claim drafts, social-account data, credentials, and publishing queues are rejected before body processing.
- Missing runtime or network evidence is `NOT_VERIFIED`, never `PASS`.
- Final status is at most `READY_FOR_HUMAN_REVIEW`; installation, publication, submission, deployment, push, payment, and external configuration are outside this build.

Run `python3 scripts/validate_suite.py ..` for hermetic structural validation. Run `python3 -m unittest discover -s tests -p 'test_*.py'` for the contract regression suite.
