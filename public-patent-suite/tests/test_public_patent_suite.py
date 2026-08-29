"""Dependency-free structural and boundary tests for the public patent suite."""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = [
    "public-patent-search-family",
    "published-claims-analysis",
    "prior-art-risk-comparison",
    "patent-disclosure-drafting",
]
CHAPTERS = ("技术领域", "背景技术", "发明内容", "附图说明", "具体实施方式")


def load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class SuiteStructureTests(unittest.TestCase):
    def test_four_independent_skills_have_standard_metadata(self):
        self.assertEqual(len(SKILLS), 4)
        for name in SKILLS:
            skill = ROOT / name
            self.assertTrue((skill / "SKILL.md").is_file(), name)
            self.assertTrue((skill / "agents" / "openai.yaml").is_file(), name)
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertRegex(text, r"\A---\nname:\s*" + re.escape(name) + r"\n")
            self.assertRegex(text, r"(?m)^description:\s*\S")
            yaml = (skill / "agents" / "openai.yaml").read_text(encoding="utf-8")
            self.assertIn("interface:", yaml)
            self.assertIn("display_name:", yaml)
            self.assertIn("default_prompt:", yaml)

    def test_contracts_are_json_and_have_ids(self):
        contract_dir = ROOT / "contracts"
        files = sorted(contract_dir.glob("*.json"))
        self.assertEqual(len(files), 6)
        for path in files:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(data["$schema"], "https://json-schema.org/draft/2020-12/schema")
            self.assertTrue(data["$id"])
            self.assertEqual(data["type"], "object")

    def test_readme_local_links_close(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)#?]+)", text):
            if target.startswith(("http://", "https://")):
                continue
            self.assertTrue((ROOT / target).exists(), target)


class PublicSampleTests(unittest.TestCase):
    def test_complete_sample_validator_passes_offline(self):
        script = ROOT / "scripts" / "validate_public_sample.py"
        run = subprocess.run(
            [sys.executable, "-B", str(script), str(ROOT)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
        self.assertIn('"status": "PASS"', run.stdout)

    def test_us_public_sample_is_metadata_only(self):
        source = load("fixtures/public-sample/US6285999B1.source.json")
        self.assertEqual(source["publication_number"], "US6285999B1")
        self.assertEqual(source["public_status"], "published_public_record")
        self.assertIn("accessed_at", source)
        self.assertIn("verification_status", source)
        self.assertFalse(source["full_text_included"])
        packet = load("fixtures/public-sample/source_packet.json")
        self.assertEqual(packet["sources"][0]["source_id"], source["source_id"])
        claim = load("fixtures/public-sample/published_claim.json")
        self.assertEqual(claim["claim_status"], "published")
        self.assertEqual(claim["source_id"], source["source_id"])

    def test_pagerank_fixture_has_deterministic_topology(self):
        graph = load("fixtures/public-sample/pagerank.json")
        self.assertEqual(len(graph["nodes"]), 4)
        self.assertEqual(len(graph["edges"]), 5)
        incoming = {node: 0 for node in graph["nodes"]}
        for _from, to in graph["edges"]:
            incoming[to] += 1
        self.assertEqual(max(incoming, key=incoming.get), "P-C")
        expected = load("fixtures/public-sample/pagerank_expected.json")
        self.assertEqual(expected["top_node"], "P-C")

    def test_traceability_joins_source_claim_and_comparison(self):
        trace = load("fixtures/public-sample/traceability.json")
        relations = {(edge["from"], edge["to"], edge["relation"]) for edge in trace["edges"]}
        self.assertIn(("SRC-US6285999B1", "CLM-US6285999B1-SAMPLE", "supports"), relations)
        self.assertIn(("CLM-US6285999B1-SAMPLE", "public-comparison-row-1", "compares"), relations)

    def test_public_patent_figure_handoff_rejects_private_or_draft_material(self):
        schema = load("contracts/public_patent_figure_handoff.v1.schema.json")
        properties = schema["properties"]
        self.assertIs(properties["public_sources_confirmed"]["const"], True)
        self.assertIs(properties["published_claims_only"]["const"], True)
        self.assertIs(properties["contains_private_material"]["const"], False)
        self.assertIs(properties["contains_unpublished_draft"]["const"], False)
        self.assertIs(properties["legal_conclusion_prohibited"]["const"], True)
        negative = load("fixtures/negative/public_patent_figure_handoff_private.json")
        self.assertTrue(negative["contains_private_material"])
        self.assertNotEqual(negative["contains_private_material"], properties["contains_private_material"]["const"])

    def test_public_patent_figure_handoff_positive_fixture_is_public_only(self):
        handoff = load("fixtures/public-sample/public_patent_figure_handoff.json")
        self.assertEqual(handoff["schema_version"], "public_patent_figure_handoff/v1")
        self.assertEqual(handoff["status"], "NEEDS_SPECIFICATION")
        self.assertEqual(handoff["allowed_claim_ids"], ["CLM-US6285999B1-SAMPLE"])
        for key in ("contains_private_material", "contains_unpublished_draft", "contains_patent_body", "contains_drafting_artifact"):
            self.assertIs(handoff[key], False)
        self.assertIs(handoff["legal_conclusion_prohibited"], True)


class DraftingBoundaryTests(unittest.TestCase):
    def test_waiting_gate_is_not_approval(self):
        gate = load("fixtures/public-sample/topic_selection_gate.json")
        self.assertEqual(gate["status"], "WAITING_FOR_HUMAN")
        self.assertNotEqual(gate["status"], "APPROVED_BY_HUMAN")
        self.assertFalse(gate["synthetic_test_fixture"])

    def test_pre_gate_placeholders_have_no_drafting_body(self):
        for filename in ("disclosure.md", "specification.md", "claims_draft.md"):
            text = (ROOT / "fixtures/public-sample" / filename).read_text(encoding="utf-8")
            self.assertIn("BLOCKED_HUMAN_TOPIC_GATE", text)
            self.assertFalse(any(chapter in text for chapter in CHAPTERS))
            self.assertLessEqual(len(text.splitlines()), 4)

    def test_package_contains_no_private_path_or_symlink(self):
        # The word boundary/negative lookbehind avoids treating the `s:/` in
        # an ordinary `https://` URL as a Windows drive path.
        forbidden = re.compile(r"(?:/Users/|/home/|(?<![A-Za-z])\b[A-Za-z]:[\\/]|\.\./|BEGIN [A-Z ]+PRIVATE KEY)")
        for path in ROOT.rglob("*"):
            self.assertFalse(path.is_symlink(), path)
            if path.is_file() and path.suffix.lower() in {".md", ".json", ".yaml"}:
                text = path.read_text(encoding="utf-8")
                # These four Skills intentionally link one level up to the
                # package contracts; that is an internal, resolved reference,
                # not user-controlled traversal.
                sanitized = text.replace("../contracts/", "")
                self.assertIsNone(forbidden.search(sanitized), str(path))


if __name__ == "__main__":
    unittest.main()
