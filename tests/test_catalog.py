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
        self.assertEqual(validated["catalog_version"], "1.3.0")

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

    def test_verified_user_facing_claims_require_linked_verified_evidence(self):
        for collection, claim_type in (
            ("benefits", "benefit"),
            ("activities", "activity"),
            ("documents", "document"),
            ("application_steps", "application_step"),
        ):
            record = next(
                item for item in self.catalog[collection]
                if item["verification_status"] == "verified"
            )
            with self.subTest(claim_type=claim_type, claim_id=record["id"]):
                catalog = copy.deepcopy(self.catalog)
                catalog["evidence"] = [
                    evidence for evidence in catalog["evidence"]
                    if not (
                        evidence["claim_type"] == claim_type
                        and evidence["claim_id"] == record["id"]
                    )
                ]
                with self.assertRaisesRegex(
                    CatalogValidationError,
                    f"Missing verified evidence for {claim_type} {record['id']}",
                ):
                    validate_catalog(catalog)

    def test_unresolved_claims_remain_valid_without_positive_evidence(self):
        catalog = copy.deepcopy(self.catalog)
        activity = next(
            item for item in catalog["activities"]
            if item["id"] == "ACT-PMMY-MANUFACTURING"
        )

        self.assertEqual(activity["verification_status"], "needs_review")
        self.assertFalse(any(
            item["claim_type"] == "activity" and item["claim_id"] == activity["id"]
            for item in catalog["evidence"]
        ))
        self.assertIs(validate_catalog(catalog), catalog)

    def test_claim_evidence_status_must_match_without_upgrading_source_status(self):
        catalog = copy.deepcopy(self.catalog)
        evidence = next(
            item for item in catalog["evidence"]
            if item["id"] == "EVID-PMMY-R001"
        )
        evidence["verification_status"] = "verified"

        with self.assertRaisesRegex(
            CatalogValidationError,
            "verification status does not match eligibility_rule PMMY-R001",
        ):
            validate_catalog(catalog)

        cg_activity = next(
            item for item in self.catalog["activities"]
            if item["id"] == "ACT-CGTMSE-RETAIL"
        )
        source = next(
            item for item in self.catalog["sources"]
            if item["id"] == cg_activity["source_id"]
        )
        self.assertEqual(cg_activity["verification_status"], "verified")
        self.assertEqual(source["verification_status"], "needs_review")
        validated = validate_catalog(copy.deepcopy(self.catalog))
        self.assertEqual(validated["catalog_version"], "1.3.0")

    def test_non_rule_claim_source_reference_and_review_note_are_validated(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["benefits"][0]["source_id"] = "SRC-NOT-FOUND"
        with self.assertRaisesRegex(CatalogValidationError, "benefit .* references missing source"):
            validate_catalog(catalog)

        catalog = copy.deepcopy(self.catalog)
        activity = next(
            item for item in catalog["activities"]
            if item["id"] == "ACT-PMMY-MANUFACTURING"
        )
        activity["note"] = " "
        with self.assertRaisesRegex(
            CatalogValidationError,
            "Unresolved activity ACT-PMMY-MANUFACTURING requires a review or uncertainty note",
        ):
            validate_catalog(catalog)

    def test_verified_claim_locator_and_source_check_date_are_required(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["benefits"][0]["source_locator"] = None
        with self.assertRaisesRegex(
            CatalogValidationError,
            "Verified benefit BEN-PMMY-BANDS requires a source locator",
        ):
            validate_catalog(catalog)

        catalog = copy.deepcopy(self.catalog)
        catalog["sources"][0]["checked_at"] = "2026-12-31"
        with self.assertRaisesRegex(
            CatalogValidationError,
            "was checked after the catalogue as-of date",
        ):
            validate_catalog(catalog)

        catalog = copy.deepcopy(self.catalog)
        catalog["sources"][0]["checked_at"] = "not-a-date"
        with self.assertRaisesRegex(CatalogValidationError, "Invalid catalogue"):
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

    def test_all_release_snapshot_hashes_and_catalogues_validate(self):
        release_root = (
            Path(__file__).resolve().parents[1]
            / "scheme_navigator"
            / "knowledge_base"
            / "releases"
        )
        for release_id in ("v1.0.0", "v1.1.0", "v1.2.0", "v1.3.0"):
            with self.subTest(release_id=release_id):
                snapshot_dir = release_root / release_id
                manifest = json.loads(
                    (snapshot_dir / "release.json").read_text(encoding="utf-8")
                )
                self.assertEqual(manifest["release_id"], release_id)
                for filename, expected_hash in manifest["sha256"].items():
                    contents = (snapshot_dir / filename).read_bytes()
                    self.assertEqual(
                        hashlib.sha256(contents).hexdigest(),
                        expected_hash,
                        filename,
                    )

                snapshot_catalog = json.loads(
                    (snapshot_dir / "catalog.json").read_text(encoding="utf-8")
                )
                snapshot_schema = json.loads(
                    (snapshot_dir / "schema.json").read_text(encoding="utf-8")
                )
                validate_catalog(snapshot_catalog, snapshot_schema)

    def test_current_release_keeps_blocked_rules_and_suppressed_ipr(self):
        current = load_release("v1.3.0")["catalog"]
        self.assertEqual(current, self.catalog)
        self.assertEqual(current["catalog_version"], "1.3.0")
        self.assertEqual(
            {item["id"] for item in current["schemes"] if item["visibility"] == "active"},
            {
                "IN-CENTRAL-001",
                "IN-CENTRAL-002",
                "IN-CENTRAL-003",
                "KA-STATE-001",
                "KA-STATE-002",
            },
        )
        self.assertEqual(
            next(
                item["visibility"] for item in current["schemes"]
                if item["id"] == "IN-CENTRAL-004"
            ),
            "suppressed",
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
        verification_states = {
            rule["id"]: rule["verification_status"]
            for rule in current["eligibility_rules"]
        }
        self.assertEqual(verification_states["PMMY-R001"], "needs_review")
        self.assertEqual(verification_states["CGTMSE-R002"], "needs_review")

    def test_assessment_replay_release_hashes_validate(self):
        release = load_release("v1.3.0")

        self.assertEqual(release["manifest"]["catalog_version"], "1.3.0")
        self.assertEqual(release["catalog"]["catalog_version"], "1.3.0")

    def test_release_loader_rejects_non_version_path_input(self):
        with self.assertRaisesRegex(ReleaseValidationError, "Invalid release identifier"):
            load_release("..\\catalog.json")


if __name__ == "__main__":
    unittest.main()
