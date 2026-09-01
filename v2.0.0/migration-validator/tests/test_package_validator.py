from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from package_validator import validate  # noqa: E402


class PackageValidatorTests(unittest.TestCase):
    def test_validator_accepts_a_minimal_closed_package_fixture(self) -> None:
        result = self.validate_fixture({"schema_version": "closed-fixture/v1"})
        self.assertEqual("PASS", result["status"])
        self.assertLess(result["file_count"], 200)
        self.assertLess(result["size"], 10 * 1024 * 1024)

    def validate_fixture(self, payload: dict) -> dict:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "README.md").write_text("fixture\n")
            (root / "package_validator.py").write_text("# fixture\n")
            (root / "tests").mkdir()
            (root / "tests" / "test_package_validator.py").write_text("# fixture\n")
            (root / "fixture.json").write_text(json.dumps(payload))
            return validate(root)

    def test_rejects_each_r7_unclosed_path_class(self) -> None:
        cases = {
            "academic_logo": {"path": "research-evidence-workbench/assets/logo-academic.png"},
            "academic_cover": {"path": "research-evidence-workbench/assets/cover-academic-1080.png"},
            "patent_logo": {"path": "public-patent-evidence-workbench/assets/logo-patent.png"},
            "patent_cover": {"path": "public-patent-evidence-workbench/assets/cover-patent-1080.png"},
            "commercial_preflight": {"artifact_path": "commercialization/stress/commerce_stress_receipt.v1.json"},
            "v1_package_hashes": {"path": "channel-packages-r18/package_hashes.json"},
            "v1_catalog": {"path": "channel-packages-r18/channel_catalog.v1.json"},
            "v1_checksums": {"path": "release-assets-r18/SHA256SUMS"},
        }
        for name, payload in cases.items():
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, "unclosed path-like reference"):
                    self.validate_fixture(payload)

    def test_rejects_locator_missing_not_bundled(self) -> None:
        payload = {
            "source_repository_locator": {
                "kind": "source_repository_locator",
                "requirement": "non_required",
                "relative_path": "casebook/CASE-01-rag/case_receipt.json",
            }
        }
        with self.assertRaisesRegex(ValueError, "invalid source-repository locator"):
            self.validate_fixture(payload)


if __name__ == "__main__":
    unittest.main()
