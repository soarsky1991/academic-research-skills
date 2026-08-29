from __future__ import annotations

import importlib.util
import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CONFORMANCE = ROOT / "conformance"


def load_script(name: str):
    path = CONFORMANCE / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


class ConformanceTests(unittest.TestCase):
    def test_suite_declares_exactly_twenty_one_independent_skills(self):
        result = load_script("validate_suite").validate_suite(ROOT)
        self.assertEqual(result["status"], "PASS", result["errors"])
        self.assertEqual(result["skill_count"], 21)
        self.assertEqual(
            result["package_counts"],
            {"academic-research-suite": 17, "public-patent-suite": 4},
        )

    def test_each_skill_survives_an_isolated_copy(self):
        manifest = json.loads((ROOT / "suite-manifest.v1.json").read_text(encoding="utf-8"))
        validator = load_script("validate_suite")
        canonical_hash = hashlib.sha256(
            (CONFORMANCE / "references" / "skill-local-contracts.md").read_bytes()
        ).hexdigest()
        for item in manifest["skills"]:
            source = ROOT / item["path"]
            with self.subTest(skill=item["skill_id"]), tempfile.TemporaryDirectory() as tmp:
                copied = Path(tmp) / item["skill_id"]
                shutil.copytree(source, copied)
                metadata, errors = validator.parse_frontmatter(copied / "SKILL.md")
                self.assertFalse(errors)
                self.assertEqual(metadata["name"], item["skill_id"])
                self.assertFalse(validator.validate_links(copied / "SKILL.md"))
                self.assertFalse(
                    validator.validate_openai_yaml(copied / "agents" / "openai.yaml", item["skill_id"])
                )
                contract = copied / "references" / "contracts" / "skill-contracts.md"
                self.assertTrue(contract.is_file())
                self.assertEqual(hashlib.sha256(contract.read_bytes()).hexdigest(), canonical_hash)

    def test_input_contract_rejects_every_prohibited_flag(self):
        schema = json.loads(
            (CONFORMANCE / "contracts" / "input_contract.v1.schema.json").read_text(
                encoding="utf-8"
            )
        )
        prohibited = [
            "contains_confidential",
            "contains_private_case",
            "contains_unpublished_patent_text",
            "contains_unpublished_claim_draft",
            "contains_social_account_data",
            "contains_credentials",
            "contains_publish_queue",
        ]
        for field in prohibited:
            with self.subTest(field=field):
                self.assertIs(
                    schema["properties"][field]["const"],
                    False,
                    f"{field} must be a hard rejection rather than guidance",
                )

    def test_public_claim_exception_is_bounded(self):
        source = json.loads(
            (CONFORMANCE / "contracts" / "source_packet.v1.schema.json").read_text(
                encoding="utf-8"
            )
        )
        source_fields = source["$defs"]["source"]["properties"]
        self.assertIn("published_claims", source_fields["evidence_depth"]["enum"])
        self.assertEqual(
            source_fields["public_status"]["enum"],
            ["public_verified", "public_unverified", "unknown"],
        )

    def test_gauntlet_is_human_gated_and_side_effect_free(self):
        schema = json.loads(
            (CONFORMANCE / "contracts" / "gauntlet_receipt.v1.schema.json").read_text(
                encoding="utf-8"
            )
        )
        properties = schema["properties"]
        self.assertEqual(properties["rounds"]["maxItems"], 3)
        for rule in properties["external_actions"]["properties"].values():
            self.assertIs(rule["const"], False)
        self.assertIs(properties["human_gate"]["properties"]["required"]["const"], True)
        self.assertIs(properties["human_gate"]["properties"]["approved"]["const"], False)

    def test_safe_member_rejects_zip_traversal(self):
        package = load_script("package_roundtrip")
        self.assertTrue(package.safe_member("skill/SKILL.md"))
        self.assertFalse(package.safe_member("../escape"))
        self.assertFalse(package.safe_member("/absolute/path"))

    def test_figure_contract_attacks_cannot_self_certify(self):
        academic = ROOT / "academic-research-suite" / "contracts"
        figure = json.loads((academic / "figure_manifest.v1.schema.json").read_text(encoding="utf-8"))
        lineage = json.loads((academic / "data_lineage_manifest.v1.schema.json").read_text(encoding="utf-8"))
        qa = json.loads((academic / "figure_qa_receipt.v1.schema.json").read_text(encoding="utf-8"))
        origin = json.loads((academic / "origin_adapter_receipt.v1.schema.json").read_text(encoding="utf-8"))
        spec = json.loads((academic / "visualization_spec.v1.schema.json").read_text(encoding="utf-8"))
        attacks = json.loads((CONFORMANCE / "fixtures" / "figure_contract_attacks.v1.json").read_text(encoding="utf-8"))
        self.assertEqual({case["expected"] for case in attacks}, {"REJECT"})
        self.assertNotIn("PASS", figure["properties"]["status"]["enum"])
        self.assertNotIn("PASS", lineage["properties"]["status"]["enum"])
        self.assertEqual(origin["properties"]["status"]["const"], "NOT_VERIFIED")
        self.assertEqual(qa["properties"]["checks"]["minItems"], 12)
        fq_ids = qa["properties"]["checks"]["items"]["properties"]["check_id"]["enum"]
        self.assertEqual(fq_ids, [
            "FQ01_lineage_hash", "FQ02_spec_input_hash", "FQ03_profile_hash", "FQ04_manifest_artifact_coverage",
            "FQ05_svg_xml_accessibility", "FQ06_svg_no_external_active_content", "FQ07_pdf_header_hash", "FQ08_pdf_font_embedding",
            "FQ09_png_dimensions", "FQ10_tiff_dimensions_dpi", "FQ11_tiff_header_hash", "FQ12_png_header_hash",
        ])
        for required in ("input_sha256", "profile_sha256", "evidence_ledger_sha256", "semantic_gate_sha256", "dataset_scope", "missing_value_policy", "figure_semantics"):
            self.assertIn(required, spec["required"])
        for required in ("input_sha256", "profile_sha256"):
            self.assertIn(required, figure["required"])
            self.assertIn(required, lineage["required"])

    def test_public_patent_figure_handoff_blocks_private_boundary_attack(self):
        handoff = json.loads((ROOT / "public-patent-suite" / "contracts" / "public_patent_figure_handoff.v1.schema.json").read_text(encoding="utf-8"))
        props = handoff["properties"]
        self.assertIs(props["public_sources_confirmed"]["const"], True)
        self.assertIs(props["published_claims_only"]["const"], True)
        self.assertIs(props["contains_private_material"]["const"], False)
        self.assertIs(props["contains_unpublished_draft"]["const"], False)
        self.assertIs(props["legal_conclusion_prohibited"]["const"], True)


if __name__ == "__main__":
    unittest.main()
