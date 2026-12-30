import copy
import hashlib
import json
import unittest
from pathlib import Path

from scheme_navigator.catalog import (
    CatalogValidationError,
    active_runtime_schemes,
    load_catalog,
    validate_catalog,
)
from scheme_navigator.engine import SCHEMES, evaluate
from scheme_navigator.release import ReleaseValidationError, load_release


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.catalog = load_catalog()

    def test_valid_catalog_passes_schema_and_reference_validation(self):
        validated = validate_catalog(copy.deepcopy(self.catalog))
        self.assertEqual(validated["catalog_version"], "1.2.0")

    def test_invalid_scheme_record_is_rejected(self):
        catalog = copy.deepcopy(self.catalog)
        del catalog["schemes"][0]["name"]
        with self.assertRaisesRegex(CatalogValidationError, "Invalid catalogue"):
            validate_catalog(catalog)

    def test_missing_source_reference_is_rejected(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["eligibility_rules"][0]["source_id"] = "SRC-NOT-FOUND"
        with self.assertRaisesRegex(CatalogValidationError, "references missing source"):
            validate_catalog(catalog)

    def test_missing_eligibility_evidence_is_rejected(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["evidence"] = [
            item for item in catalog["evidence"]
            if item["claim_id"] != catalog["eligibility_rules"][0]["id"]
        ]
        with self.assertRaisesRegex(CatalogValidationError, "Missing eligibility evidence"):
            validate_catalog(catalog)

    def test_duplicate_scheme_ids_are_rejected(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["schemes"].append(copy.deepcopy(catalog["schemes"][0]))
        with self.assertRaisesRegex(CatalogValidationError, "Duplicate schemes IDs"):
            validate_catalog(catalog)

    def test_suppressed_scheme_is_not_visible_at_runtime(self):
        visible = active_runtime_schemes(self.catalog)
        self.assertEqual(len(visible), 5)
        self.assertNotIn("IN-CENTRAL-004", {item["id"] for item in visible})
        self.assertNotIn("IN-CENTRAL-004", {item["scheme"]["id"] for item in evaluate({})})

    def test_runtime_catalogue_loads_active_schemes_from_json(self):
        loaded_ids = {item["id"] for item in SCHEMES}
        self.assertEqual(len(SCHEMES), 5)
        self.assertEqual(loaded_ids, {item["id"] for item in active_runtime_schemes(self.catalog)})

    def test_v1_catalogue_snapshot_hashes_match_release_manifest(self):
        snapshot_dir = (
            Path(__file__).resolve().parents[1]
            / "scheme_navigator"
            / "knowledge_base"
            / "releases"
            / "v1.0.0"
        )
        manifest = json.loads((snapshot_dir / "release.json").read_text(encoding="utf-8"))

        self.assertEqual(manifest["release_id"], "v1.0.0")
        for filename, expected_hash in manifest["sha256"].items():
            contents = (snapshot_dir / filename).read_bytes()
            self.assertEqual(hashlib.sha256(contents).hexdigest(), expected_hash, filename)

        snapshot_catalog = json.loads((snapshot_dir / "catalog.json").read_text(encoding="utf-8"))
        snapshot_schema = json.loads((snapshot_dir / "schema.json").read_text(encoding="utf-8"))
        validate_catalog(snapshot_catalog, snapshot_schema)

    def test_current_release_is_valid_and_does_not_rewrite_scheme_facts(self):
        baseline = load_release("v1.0.0")["catalog"]
        current = load_release("v1.2.0")["catalog"]
        for collection in ("benefits", "activities", "documents", "application_steps", "sources"):
            self.assertEqual(current[collection], baseline[collection])
        current_evidence = {item["id"]: item for item in current["evidence"]}
        for item in baseline["evidence"]:
            self.assertEqual(current_evidence[item["id"]], item)
        self.assertEqual(current_evidence["EVID-PMMY-R003"]["verification_status"], "needs_review")
        self.assertEqual(
            {item["id"] for item in current["schemes"] if item["visibility"] == "active"},
            {item["id"] for item in baseline["schemes"] if item["visibility"] == "active"},
        )

        blocked_rules = {
            "PMMY-R001",
            "CGTMSE-R002",
            "KA-MICRO-R001",
            "KA-MICRO-R003",
            "KA-MICRO-R004",
            "KA-MICRO-R005",
            "KA-MICRO-R006",
            "KA-SMALL-R001",
            "KA-SMALL-R003",
            "KA-SMALL-R004",
            "KA-SMALL-R005",
            "KA-SMALL-R006",
        }
        evaluation_states = {
            rule["id"]: rule["evaluation_status"]
            for rule in current["eligibility_rules"]
        }
        self.assertTrue(all(
            evaluation_states[rule_id] == "manual_review"
            for rule_id in blocked_rules
        ))

    def test_assessment_replay_release_hashes_validate(self):
        release = load_release("v1.2.0")

        self.assertEqual(release["manifest"]["catalog_version"], "1.2.0")
        self.assertEqual(release["catalog"]["catalog_version"], "1.2.0")

    def test_release_loader_rejects_non_version_path_input(self):
        with self.assertRaisesRegex(ReleaseValidationError, "Invalid release identifier"):
            load_release("..\\catalog.json")


if __name__ == "__main__":
    unittest.main()
