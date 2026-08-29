---
name: origin-project-adapter
description: Optionally detect whether a local Origin project adapter is available, while never fabricating or modifying Origin project files.
---

# Origin Project Adapter

This optional adapter only detects capability. On macOS it reports `NOT_VERIFIED` unless a separately authorized, verifiable Origin integration is supplied. It does not read project contents, create `.opju`, import data, launch Origin, or alter external configuration.

Its output is `origin_adapter_receipt/v1`; downstream rendering must continue through portable `visualization_spec/v1` and `figure_manifest/v1` artifacts. Read [the local contract snapshot](references/contracts/skill-contracts.md).
