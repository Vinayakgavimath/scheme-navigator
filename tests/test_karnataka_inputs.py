import unittest

from scheme_navigator.engine import evaluate
from scheme_navigator.profile import normalize_profile


class KarnatakaInputTests(unittest.TestCase):
    def profile_with_site_project_assets(self):
        return normalize_profile({
            "contract_version": "1.1",
            "answers": {
                "activity": self.answer("Small garment manufacturer expanding production"),
                "enterprise_size": self.answer("Small"),
                "enterprise_size_verified": self.answer(True),
                "state": self.answer("Karnataka"),
                "manufacturing": self.answer(True),
            },
            "evidence": [],
            "entities": {
                "business_facts": {},
                "sites": [{
                    "id": "site-1",
                    "facts": {
                        "district": self.answer("Bengaluru Urban"),
                        "taluk": self.answer("Bengaluru"),
                    },
                    "activities": [{
                        "id": "activity-1",
                        "facts": {
                            "description": self.answer("Garment production"),
                            "code": self.answer(""),
                        },
                    }],
                }],
                "projects": [{
                    "id": "project-1",
                    "site_id": "site-1",
                    "facts": {"project_type": self.answer("Expansion")},
                    "milestones": [{
                        "id": "production",
                        "facts": {"date": self.answer("2026-03-01")},
                    }],
                    "assets": [{
                        "id": "asset-1",
                        "facts": {
                            "status": self.answer("Planned"),
                            "new_or_additional": self.answer(True),
                        },
                    }],
                }],
                "lenders": [],
                "facilities": [],
            },
        })

    @staticmethod
    def answer(value):
        return {
            "value": value,
            "answer_state": "provided",
            "assertion_kind": "self_reported",
            "evidence_ids": [],
            "verification_status": "unverified",
        }

    def result(self, profile):
        return next(
            item for item in evaluate(profile)
            if item["scheme_id"] == "KA-STATE-002"
        )

    def test_structured_site_and_project_facts_do_not_resolve_disputed_rules(self):
        result = self.result(self.profile_with_site_project_assets())

        self.assertEqual(result["checks"]["Karnataka location"], "Satisfied")
        for label in (
            "Enterprise classification",
            "Eligible industrial activity",
            "Official taluk and policy zone confirmed",
            "Qualifying new fixed-asset investment",
            "Investment timing and operative guideline conditions verified",
        ):
            self.assertEqual(result["checks"][label], "Unknown", label)
        self.assertNotIn("estimated_subsidy", result)

    def test_user_confirmation_of_a_zone_or_asset_does_not_override_blocked_rules(self):
        profile = self.profile_with_site_project_assets().to_legacy_values()
        profile.update({
            "zone_confirmed": True,
            "industrial_activity": True,
            "qualifying_new_assets": True,
            "guidelines_verified": True,
        })

        result = self.result(profile)

        self.assertEqual(
            result["checks"]["Official taluk and policy zone confirmed"],
            "Unknown",
        )
        self.assertEqual(result["checks"]["Eligible industrial activity"], "Unknown")
        self.assertEqual(
            result["checks"]["Qualifying new fixed-asset investment"],
            "Unknown",
        )


if __name__ == "__main__":
    unittest.main()
