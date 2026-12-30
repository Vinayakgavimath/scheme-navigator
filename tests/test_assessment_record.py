import copy
import unittest

from scheme_navigator.assessment import assess_selected, scheme_details
from scheme_navigator.assessment_record import (
    AssessmentRecordError,
    create_assessment_record,
    replay_assessment,
    serialize_assessment_record,
)


class AssessmentRecordTests(unittest.TestCase):
    def test_each_active_scheme_has_a_reproducible_selected_assessment(self):
        profile = {"activity": "small manufacturer"}

        for scheme_id in (
            "IN-CENTRAL-001",
            "IN-CENTRAL-002",
            "IN-CENTRAL-003",
            "KA-STATE-001",
            "KA-STATE-002",
        ):
            with self.subTest(scheme_id=scheme_id):
                result = assess_selected(profile, scheme_id)
                self.assertEqual(result["scheme_id"], scheme_id)
                self.assertTrue(result["conditions"])
                self.assertIn(
                    result["outcome"],
                    (
                        "Potential match",
                        "Not a match on known criteria",
                        "More information needed",
                    ),
                )

    def test_selected_assessment_and_scheme_details_are_isolated(self):
        profile = {"manufacturing": True, "udyam": True}

        result = assess_selected(profile, "IN-CENTRAL-003")
        details = scheme_details("IN-CENTRAL-003")

        self.assertEqual(result["scheme_id"], "IN-CENTRAL-003")
        self.assertEqual(len(result["conditions"]), 2)
        self.assertEqual(details["scheme"]["id"], result["scheme_id"])
        self.assertTrue(details["sources"])
        with self.assertRaisesRegex(ValueError, "not active or discoverable"):
            assess_selected(profile, "IN-CENTRAL-004")

    def test_minimized_assessment_record_replays_same_rule_results(self):
        profile = {
            "activity": "private business description not needed for this assessment",
            "manufacturing": True,
            "udyam": True,
        }
        result = assess_selected(profile, "IN-CENTRAL-003")
        record = create_assessment_record(
            profile,
            result,
            evaluated_at="2026-12-30T00:00:00+00:00",
        )

        replayed = replay_assessment(record)
        serialized = serialize_assessment_record(record)

        self.assertNotIn("activity", record["profile"]["answers"])
        self.assertEqual(replayed["outcome"], result["outcome"])
        self.assertEqual(
            [condition["status"] for condition in replayed["conditions"]],
            [condition["status"] for condition in result["conditions"]],
        )
        self.assertIn("record_sha256", record)
        self.assertIn('"catalog_version": "1.3.0"', serialized)
        self.assertNotIn("SRC-IPR", serialized)
        self.assertTrue(all(
            reference["source_version_id"]
            for condition in result["conditions"]
            for reference in condition["source_references"]
        ))

    def test_tampered_assessment_export_is_rejected(self):
        profile = {"manufacturing": True, "udyam": True}
        result = assess_selected(profile, "IN-CENTRAL-003")
        record = create_assessment_record(profile, result)
        changed = copy.deepcopy(record)
        changed["assessment"]["outcome"] = "More information needed"

        with self.assertRaisesRegex(AssessmentRecordError, "hash does not match"):
            serialize_assessment_record(changed)


if __name__ == "__main__":
    unittest.main()
