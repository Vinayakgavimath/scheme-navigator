import unittest

from scheme_navigator.assessment import assess_selected


class CgtmseAssessmentTests(unittest.TestCase):
    def test_self_reported_mli_and_facility_stage_remain_unverified(self):
        profile = {
            "contract_version": "1.1",
            "answers": {
                "enterprise_size": self.answer("Small"),
                "enterprise_size_verified": self.answer(True),
                "participating_lender": self.answer(True),
            },
            "evidence": [],
            "entities": {
                "business_facts": {},
                "sites": [],
                "projects": [],
                "lenders": [{
                    "id": "lender-1",
                    "facts": {
                        "legal_name": self.answer("Example lender"),
                        "official_mli_list_check": self.answer(True),
                    },
                }],
                "facilities": [{
                    "id": "facility-1",
                    "lender_id": "lender-1",
                    "facts": {
                        "status": self.answer("Sanctioned"),
                        "guarantee_stage": self.answer("Accepted by CGTMSE"),
                    },
                }],
            },
        }

        result = assess_selected(profile, "IN-CENTRAL-002")

        self.assertEqual(
            result["checks"]["Participating lender and eligible credit facility"],
            "Unknown",
        )
        condition = next(
            item for item in result["conditions"]
            if item["rule_id"] == "CGTMSE-R002"
        )
        self.assertIn("not currently encoded or resolved", condition["reason"])
        self.assertEqual(condition["input_facts"][0]["assertion_kind"], "self_reported")
        self.assertFalse(any("guarantee_coverage" in key for key in result))

    @staticmethod
    def answer(value):
        return {
            "value": value,
            "answer_state": "provided",
            "assertion_kind": "self_reported",
            "evidence_ids": [],
            "verification_status": "unverified",
        }


if __name__ == "__main__":
    unittest.main()
