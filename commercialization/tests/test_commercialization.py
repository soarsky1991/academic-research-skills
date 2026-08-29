import copy
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "commercialization" / "scripts" / "validate_managed_audit.py"
SPEC = importlib.util.spec_from_file_location("validate_managed_audit", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)
FIXTURE = json.loads((ROOT / "commercialization" / "fixtures" / "managed_delivery_audit.public.json").read_text())
COVER_VALIDATOR_PATH = ROOT / "marketing" / "scripts" / "validate_cover_provenance.py"
COVER_SPEC = importlib.util.spec_from_file_location("validate_cover_provenance", COVER_VALIDATOR_PATH)
COVER_MODULE = importlib.util.module_from_spec(COVER_SPEC)
assert COVER_SPEC.loader
COVER_SPEC.loader.exec_module(COVER_MODULE)
PAGE_CONTRACT_PATH = ROOT / "marketing" / "scripts" / "build_launch_page_contract.py"
PAGE_CONTRACT_SPEC = importlib.util.spec_from_file_location("build_launch_page_contract", PAGE_CONTRACT_PATH)
PAGE_CONTRACT_MODULE = importlib.util.module_from_spec(PAGE_CONTRACT_SPEC)
assert PAGE_CONTRACT_SPEC.loader
PAGE_CONTRACT_SPEC.loader.exec_module(PAGE_CONTRACT_MODULE)


class CommercializationTests(unittest.TestCase):
    def test_marketplace_covers_have_machine_readable_public_provenance(self):
        self.assertEqual(COVER_MODULE.validate(ROOT), [])

    def test_canva_launch_page_contract_is_complete_and_asset_bound(self):
        contract = json.loads((ROOT / "marketing" / "launch_page_contract.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(PAGE_CONTRACT_MODULE.validate(contract), [])
        self.assertEqual(len(contract["pages"]), 12)
        self.assertTrue(all(page["verification_status"] == "CONTRACT_FROZEN" for page in contract["pages"]))

    def test_public_canva_status_has_no_workflow_identifier_or_url(self):
        status = json.loads((ROOT / "marketing" / "canva-status.v1.json").read_text(encoding="utf-8"))
        self.assertIsNone(status["generation_job_id"])
        self.assertIsNone(status["rejected_candidate"]["design_id"])
        serialized = json.dumps(status, ensure_ascii=False).lower()
        for forbidden in ("edit_url", "share_url", "view_url", "canva.com/d/"):
            self.assertNotIn(forbidden, serialized)

    def test_publish_wrapper_uses_portable_kebab_case_regex(self):
        wrapper = (ROOT / "commercialization" / "scripts" / "skillhub_keychain_publish.sh").read_text(encoding="utf-8")
        self.assertIn("^[a-z0-9]+(-[a-z0-9]+)*$", wrapper)
        self.assertNotIn("[a-z0-9-]##", wrapper)

    def test_public_fixture_passes(self):
        self.assertEqual(MODULE.validate(FIXTURE), [])

    def test_confidential_material_is_rejected(self):
        payload = copy.deepcopy(FIXTURE)
        payload["authorization"]["contains_company_confidential"] = True
        self.assertIn("contains_company_confidential", MODULE.validate(payload))

    def test_private_patent_is_rejected(self):
        payload = copy.deepcopy(FIXTURE)
        payload["authorization"]["contains_private_patent"] = True
        self.assertIn("contains_private_patent", MODULE.validate(payload))

    def test_limits_are_enforced(self):
        payload = copy.deepcopy(FIXTURE)
        payload["limits"]["source_count"] = 31
        self.assertIn("source_count", MODULE.validate(payload))

    def test_path_traversal_is_rejected(self):
        payload = copy.deepcopy(FIXTURE)
        payload["artifact_manifest"][0]["relative_path"] = "../secret.txt"
        self.assertIn("artifact_path", MODULE.validate(payload))

    def test_price_drift_is_rejected(self):
        payload = copy.deepcopy(FIXTURE)
        payload["payment"]["price_cny"] = 29.9
        self.assertIn("price_cny", MODULE.validate(payload))

    def test_cancelled_or_failed_payment_is_blocked(self):
        for state in ("CANCELLED", "FAILED", "AUTHORIZED"):
            payload = copy.deepcopy(FIXTURE)
            payload["payment"]["state"] = state
            self.assertIn("payment_state", MODULE.validate(payload))

    def test_short_or_duplicate_idempotency_key_is_rejected(self):
        payload = copy.deepcopy(FIXTURE)
        payload["payment"]["idempotency_key"] = "short"
        self.assertIn("idempotency_key", MODULE.validate(payload))
        payload = copy.deepcopy(FIXTURE)
        key = payload["payment"]["idempotency_key"]
        self.assertIn("duplicate_idempotency_key", MODULE.validate(payload, {key}))

    def test_unknown_check_and_empty_manifest_are_rejected(self):
        payload = copy.deepcopy(FIXTURE)
        payload["requested_checks"].append("guarantee_publication")
        self.assertIn("requested_checks", MODULE.validate(payload))
        payload = copy.deepcopy(FIXTURE)
        payload["artifact_manifest"] = []
        self.assertIn("artifact_manifest", MODULE.validate(payload))

    def test_missing_project_title_is_rejected(self):
        payload = copy.deepcopy(FIXTURE)
        del payload["project"]["title"]
        errors = MODULE.validate(payload)
        self.assertIn("project_fields", errors)
        self.assertIn("project_title", errors)

    def test_public_patent_requires_boundary_check(self):
        payload = copy.deepcopy(FIXTURE)
        payload["mode"] = "public_patent"
        self.assertIn("public_patent_boundary", MODULE.validate(payload))


if __name__ == "__main__":
    unittest.main()
