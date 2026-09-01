from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".md", ".json", ".py", ".yaml", ".yml", ".txt", ".csv"}
FORBIDDEN = re.compile(r"(?i)(?:/Users/|/home/|[A-Z]:\\\\Users\\|api[_-]?key|client[_-]?secret|access[_-]?token|refresh[_-]?token|password|authorization\\s*:|figma[_-]?id|canva[_-]?id)")


class PublicStagingTests(unittest.TestCase):
    def test_two_skill_source_views_have_installable_entrypoints(self) -> None:
        skills = sorted((ROOT / "skills").iterdir())
        self.assertEqual(
            ["public-patent-evidence-workbench", "research-evidence-workbench"],
            [path.name for path in skills],
        )
        for skill in skills:
            self.assertTrue((skill / "SKILL.md").is_file())
            self.assertTrue((skill / "agents" / "openai.yaml").is_file())

    def test_compatibility_map_is_exactly_21_to_2(self) -> None:
        mapping = json.loads((ROOT / "contracts" / "v1.1.0-to-v2.0.0-capability-map.json").read_text())
        entries = mapping["entries"]
        self.assertEqual(21, len(entries))
        self.assertEqual(21, len({entry["legacy_module_id"] for entry in entries}))
        counts = {skill: sum(entry["aggregate_skill_id"] == skill for entry in entries) for skill in ("research-evidence-workbench", "public-patent-evidence-workbench")}
        self.assertEqual({"research-evidence-workbench": 17, "public-patent-evidence-workbench": 4}, counts)

    def test_public_tree_has_no_release_archives_or_historical_receipts(self) -> None:
        self.assertFalse(list(ROOT.rglob("*.zip")))
        self.assertFalse(list(ROOT.rglob("receipts-v2")))

    def test_public_text_has_no_secret_or_absolute_machine_path_markers(self) -> None:
        flagged = []
        for path in ROOT.rglob("*"):
            if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
                if path.name == "test_public_staging.py":
                    continue
                if FORBIDDEN.search(path.read_text(encoding="utf-8", errors="ignore")):
                    flagged.append(path.relative_to(ROOT).as_posix())
        self.assertEqual([], flagged)

    def test_required_public_licensing_and_r8_boundary_docs_exist(self) -> None:
        for relative in ("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md", "README.md", "README_EN.md", "RELEASE_NOTES.md", "R8_PUBLIC_STAGING_SCOPE.md"):
            self.assertTrue((ROOT / relative).is_file(), relative)


if __name__ == "__main__":
    unittest.main()
