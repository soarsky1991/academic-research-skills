# Installation and review

After local review, copy one Skill directory or all four into the host's
supported Skills directory using the host's own documented mechanism. Each Skill
contains its own `references/contracts/skill-contracts.md` snapshot and can be
reviewed or copied independently; it does not read a sibling or parent directory
at runtime. This repository does not run an installer, write to a home directory,
fetch a repository, or alter system Python.

The static review requires Python 3 and no third-party package:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

Reviewers should validate an input contract before reading or retaining body
content. Source records must identify a public URL or publication number, access
date, public-status basis, and a locator. Published claims are allowed only when
the publication is public and the claim locator is reproducible.

The drafting Skill stops at the topic gate. A gate is usable only when it says
`APPROVED_BY_HUMAN`, names a human actor, and binds both the input-contract and
source-packet SHA-256 values. Missing, waiting, model-approved, synthetic, or
hash-mismatched gates leave drafting blocked. The package must contain no
non-empty disclosure, specification, or claim-draft body before approval.

For an installation simulation, unpack the ZIP into a fresh temporary directory,
reject absolute or `..` members, run the standard-library tests and compare the
external package manifest. Do not copy the sample's blocked placeholders into a
case workspace as if they were drafts. Removing only that isolated temporary
directory is the supported uninstall simulation.
