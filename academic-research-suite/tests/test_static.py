"""Dependency-free static contract check for the research-skill suite."""
from pathlib import Path
import csv
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILLS = (
    "academic-research-orchestrator", "research-question-framing",
    "research-protocol-preregistration", "scholarly-search-screen",
    "academic-paper-deep-read", "research-evidence-ledger",
    "literature-synthesis-gap-map", "research-methods-design",
    "data-analysis-reproducibility", "scientific-visualization",
    "scientific-plot-rendering", "figure-publication-qa", "origin-project-adapter",
    "academic-manuscript-writing", "citation-claim-integrity",
    "peer-review-revision", "research-delivery-package",
)


class StaticSuiteTests(unittest.TestCase):
    def test_each_skill_has_standard_entry_and_metadata(self):
        for name in SKILLS:
            with self.subTest(name=name):
                entry = ROOT / name / "SKILL.md"
                metadata = ROOT / name / "agents" / "openai.yaml"
                self.assertTrue(entry.is_file())
                self.assertTrue(metadata.is_file())
                text = entry.read_text(encoding="utf-8")
                self.assertRegex(text, r"^---\nname: " + re.escape(name) + r"\ndescription: .+\n---", re.S)
                self.assertIn("default_prompt:", metadata.read_text(encoding="utf-8"))

    def test_suite_has_contracts_examples_and_docs(self):
        for relative in ("contracts/reference-map.md", "examples/rag-dpr-fid/README.md",
                         "examples/palmer-penguins/README.md", "docs/installation.md",
                         "THIRD_PARTY_NOTICES.md"):
            self.assertTrue((ROOT / relative).is_file(), relative)

    def test_figure_contracts_do_not_allow_producer_pass(self):
        contracts = ROOT / "contracts"
        schemas = {path.name: json.loads(path.read_text(encoding="utf-8")) for path in contracts.glob("*.json")}
        self.assertEqual(schemas["figure_manifest.v1.schema.json"]["properties"]["status"]["enum"], ["RENDERED_CANDIDATE", "BLOCKED", "NOT_VERIFIED"])
        self.assertEqual(schemas["data_lineage_manifest.v1.schema.json"]["properties"]["status"]["enum"], ["EXECUTED_CANDIDATE", "BLOCKED", "NOT_VERIFIED"])
        self.assertEqual(schemas["publication_figure_profile.v1.schema.json"]["properties"]["status"]["const"], "FROZEN")
        self.assertEqual(schemas["origin_adapter_receipt.v1.schema.json"]["properties"]["status"]["const"], "NOT_VERIFIED")
        spec_required = set(schemas["visualization_spec.v1.schema.json"]["required"])
        self.assertTrue({"evidence_ledger_sha256", "semantic_gate_sha256", "dataset_scope", "missing_value_policy", "figure_semantics"}.issubset(spec_required))
        profile_required = set(schemas["publication_figure_profile.v1.schema.json"]["required"])
        self.assertTrue({"minimum_font_pt", "palette", "cvd_policy", "redundant_non_color_encoding_required", "grayscale_legibility_required", "text_bbox_check_required"}.issubset(profile_required))
        for name in ("visualization_spec.v1.schema.json", "data_lineage_manifest.v1.schema.json", "figure_manifest.v1.schema.json", "figure_qa_receipt.v1.schema.json", "origin_adapter_receipt.v1.schema.json"):
            self.assertIn("input_sha256", schemas[name]["required"], name)
            self.assertIn("profile_sha256", schemas[name]["required"], name)

    def test_figure_qa_schema_has_fixed_fq01_fq12_coverage(self):
        schema = json.loads((ROOT / "contracts" / "figure_qa_receipt.v1.schema.json").read_text(encoding="utf-8"))
        allowed = schema["properties"]["checks"]["items"]["properties"]["check_id"]["enum"]
        self.assertEqual(len(allowed), 12)
        self.assertEqual(allowed[0], "FQ01_lineage_hash")
        self.assertEqual(allowed[-1], "FQ12_png_header_hash")
        self.assertNotIn("producer_self_pass", allowed)

    def test_figure_qa_rejects_profile_and_semantic_self_downgrade(self):
        validator_path = ROOT / "figure-publication-qa" / "scripts" / "validate_figure.py"
        module_spec = importlib.util.spec_from_file_location("figure_validator", validator_path)
        module = importlib.util.module_from_spec(module_spec)
        module_spec.loader.exec_module(module)
        sample = ROOT / "examples" / "palmer-penguins"
        profile = json.loads((sample / "publication_figure_profile.json").read_text(encoding="utf-8"))
        visualization = json.loads((sample / "visualization_spec.json").read_text(encoding="utf-8"))
        manifest = json.loads((sample / "publication_figures" / "figure_manifest.json").read_text(encoding="utf-8"))
        self.assertTrue(module.fixed_contract_policy(visualization, profile, manifest)[0])
        profile.update({"status": "DRAFT", "minimum_font_pt": 0, "required_formats": ["pdf"], "palette": [], "cvd_policy": "disabled", "redundant_non_color_encoding_required": False, "grayscale_legibility_required": False, "text_bbox_check_required": False})
        for item in visualization["figure_semantics"]:
            item.update({"x_unit": "unknown", "uncertainty": "unverified", "redundant_encoding": ["color"], "required_text_tokens": ["n=342"]})
        self.assertFalse(module.fixed_contract_policy(visualization, profile, manifest)[0])

    def test_figure_qa_rejects_mixed_embedded_and_base14_fonts(self):
        validator_path = ROOT / "figure-publication-qa" / "scripts" / "validate_figure.py"
        module_spec = importlib.util.spec_from_file_location("figure_font_validator", validator_path)
        module = importlib.util.module_from_spec(module_spec)
        module_spec.loader.exec_module(module)
        mixed = """name type encoding emb sub uni object ID\n----------------------------------------------\nAAAAAA+DejaVuSans TrueType WinAnsi yes yes yes 8 0\nHelvetica Type 1 WinAnsi no no no 9 0\n"""
        embedded = """name type encoding emb sub uni object ID\n----------------------------------------------\nAAAAAA+DejaVuSans TrueType WinAnsi yes yes yes 8 0\n"""
        self.assertFalse(module.pdffonts_all_embedded(mixed)[0])
        self.assertTrue(module.pdffonts_all_embedded(embedded)[0])

    def test_rag_dpr_fid_public_example_is_traceable(self):
        sample = ROOT / "examples" / "rag-dpr-fid"
        for name in ("question_brief.md", "source_packet.json", "sources.jsonl",
                     "evidence_ledger.jsonl", "evidence_semantics_gate.jsonl",
                     "literature_matrix.csv", "visualization_brief.md", "report.md"):
            self.assertTrue((sample / name).is_file(), name)
        packet = json.loads((sample / "source_packet.json").read_text(encoding="utf-8"))
        self.assertEqual(packet["mode"], "academic")
        self.assertEqual({item["source_id"] for item in packet["sources"]}, {"RAG", "DPR", "FID"})
        sources = [json.loads(line) for line in (sample / "sources.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertTrue(all(row["locator"] and row["accessed_at"] and row["verification_status"] for row in sources))
        self._assert_ledger_and_gate(sample, {"RAG_METHOD", "DPR_METHOD", "FID_METHOD"})
        with (sample / "literature_matrix.csv").open(encoding="utf-8", newline="") as handle:
            matrix = list(csv.DictReader(handle))
        self.assertEqual({row["evidence_claim_id"] for row in matrix}, {"RAG_METHOD", "DPR_METHOD", "FID_METHOD"})
        self.assertNotRegex((sample / "report.md").read_text(encoding="utf-8"), r"\b\d+(?:\.\d+)?%")
        fid = next(row for row in [json.loads(line) for line in (sample / "evidence_ledger.jsonl").read_text(encoding="utf-8").splitlines()] if row["claim_id"] == "FID_METHOD")
        self.assertNotIn("decoder", fid["statement"].lower())

    def test_e04_e05_reject_abstract_only_decoder_stage_overreach(self):
        fixture = ROOT / "tests" / "fixtures" / "fid_decoder_stage_negative.json"
        cases = json.loads(fixture.read_text(encoding="utf-8"))["cases"]
        self.assertEqual({case["case_id"] for case in cases}, {"E04", "E05"})
        for case in cases:
            with self.subTest(case=case["case_id"]):
                self.assertEqual(self._semantic_status(case["candidate_claim"], "abstract"), case["expected_status"])

    def test_palmer_penguins_example_recalculates_offline(self):
        sample = ROOT / "examples" / "palmer-penguins"
        for name in ("question_brief.md", "source_packet.json", "sources.jsonl", "input_subset.csv",
                     "analyze_subset.py", "analysis_results.json", "evidence_ledger.jsonl",
                     "evidence_semantics_gate.jsonl", "visualization_brief.md", "report.md"):
            self.assertTrue((sample / name).is_file(), name)
        completed = subprocess.run(
            [sys.executable, "-B", str(sample / "analyze_subset.py")],
            check=False, capture_output=True, text=True,
            env={**__import__("os").environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        result = json.loads((sample / "analysis_results.json").read_text(encoding="utf-8"))
        self.assertEqual(result["input_sha256"], hashlib.sha256((sample / "input_subset.csv").read_bytes()).hexdigest())
        self.assertEqual(result["species"]["Adelie"], {"count": 5, "mean_bill_length_mm": 38.98, "mean_body_mass_g": 3580.0})
        self._assert_ledger_and_gate(sample, {"PENGUINS_LICENSE", "PENGUINS_SUBSET_RESULT", "PENGUINS_FULL_DATASET_FIGURE"})
        spec = json.loads((sample / "visualization_spec.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["data_claim_ids"], ["PENGUINS_FULL_DATASET_FIGURE"])
        self.assertEqual(spec["dataset_scope"]["record_count"], 344)
        self.assertEqual({item["sample_size"] for item in spec["figure_semantics"]}, {342})
        self.assertIn("CC0-1.0", (sample / "README.md").read_text(encoding="utf-8"))

    def test_visualization_contract_is_case_portable(self):
        schema = json.loads((ROOT / "contracts" / "visualization_spec.v1.schema.json").read_text(encoding="utf-8"))
        figure_key = schema["properties"]["figure_semantics"]["items"]["properties"]["figure_key"]
        self.assertEqual(figure_key["type"], "string")
        self.assertIn("pattern", figure_key)
        self.assertNotIn("enum", figure_key)

    def _assert_ledger_and_gate(self, sample, expected_claims):
        ledger = [json.loads(line) for line in (sample / "evidence_ledger.jsonl").read_text(encoding="utf-8").splitlines()]
        required = {"schema_version", "claim_id", "statement", "source_id", "locator", "locator_type",
                    "evidence_depth", "evidence_class", "verification_status", "support_scope",
                    "quote_or_paraphrase", "inference_basis", "verification_method", "verified_at"}
        self.assertEqual({row["claim_id"] for row in ledger}, expected_claims)
        for row in ledger:
            self.assertEqual(row["schema_version"], "evidence_ledger/v2")
            self.assertTrue(required.issubset(row))
            self.assertIn(row["evidence_class"], {"measured", "documented", "inferred", "designed"})
        gates = [json.loads(line) for line in (sample / "evidence_semantics_gate.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual({row["claim_id"] for row in gates}, expected_claims)
        self.assertTrue(all(row["schema_version"] == "evidence_semantics_gate/v1" and row["status"] == "PASS" for row in gates))

    @staticmethod
    def _semantic_status(candidate_claim, evidence_depth):
        """Minimal offline E04/E05 gate for this known abstract-only failure mode."""
        if evidence_depth == "abstract" and "decoder" in candidate_claim.lower():
            return "BLOCKED"
        return "NEEDS_REVIEW"


if __name__ == "__main__":
    unittest.main()
