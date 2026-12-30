import unittest

from scheme_navigator.engine import evaluate, normalize_tristate_answer, validate_profile


class EngineTests(unittest.TestCase):
    def base(self):
        return {
            "activity": "retail shop",
            "enterprise_size": "Micro",
            "enterprise_size_verified": True,
            "udyam": None,
            "manufacturing": False,
            "income_generating": True,
            "state": "Karnataka",
            "loan_amount_lakh": 3,
            "prior_tarun_repaid": None,
            "participating_lender": False,
            "industrial_activity": False,
            "investment_stage": "Existing operations only",
            "qualifying_new_assets": False,
            "zone_confirmed": None,
            "guidelines_verified": None,
        }

    def karnataka_result(self, profile, scheme_id):
        return next(item for item in evaluate(profile) if item["scheme"]["id"] == scheme_id)

    def scenario3_profile(self):
        return {
            "activity": "small manufacturing unit expanding capacity",
            "enterprise_size": "Small",
            "enterprise_size_verified": True,
            "manufacturing": True,
            "state": "Karnataka",
            "investment_stage": "Expansion / modernisation with additional new assets",
        }

    def test_retail_does_not_match_zed(self):
        zed = next(item for item in evaluate(self.base()) if item["scheme"]["id"] == "IN-CENTRAL-003")
        self.assertEqual(zed["status"], "Not a match on known criteria")

    def test_cgtmse_is_not_direct_lending(self):
        cgtmse = next(item for item in evaluate(self.base()) if item["scheme"]["id"] == "IN-CENTRAL-002")
        self.assertTrue(any("lender-mediated" in reason for reason in cgtmse["reasons"]))

    def test_verified_medium_is_not_a_cgtmse_micro_or_small_enterprise(self):
        profile = self.base()
        profile["enterprise_size"] = "Medium"
        cgtmse = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-002")
        self.assertEqual(cgtmse["checks"]["Micro or small enterprise"], "Not satisfied")

    def test_pmmy_activity_remains_unknown_without_a_supported_activity_classifier(self):
        profile = self.base()
        pmmy = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-001")
        self.assertEqual(pmmy["checks"]["Income-generating eligible activity"], "Unknown")
        profile["income_generating"] = False
        pmmy = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-001")
        self.assertEqual(pmmy["checks"]["Income-generating eligible activity"], "Unknown")

    def test_pmmy_tarun_plus_boundary_and_prior_repayment(self):
        profile = self.base()
        profile.update({"loan_amount_lakh": 10, "prior_tarun_repaid": True})
        pmmy = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-001")
        self.assertNotIn("Tarun Plus prior Tarun repayment", pmmy["checks"])
        self.assertNotIn("Tarun Plus maximum loan amount", pmmy["checks"])

        profile["loan_amount_lakh"] = 10.01
        for answer, expected in (
            (True, "Satisfied"),
            (False, "Not satisfied"),
            (None, "Unknown"),
        ):
            with self.subTest(prior_tarun_repaid=answer):
                profile["prior_tarun_repaid"] = answer
                pmmy = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-001")
                self.assertEqual(pmmy["checks"]["Tarun Plus prior Tarun repayment"], expected)

        profile.update({"loan_amount_lakh": 20, "prior_tarun_repaid": True})
        pmmy = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-001")
        self.assertEqual(pmmy["checks"]["Tarun Plus maximum loan amount"], "Satisfied")

        profile["loan_amount_lakh"] = 20.01
        pmmy = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-001")
        self.assertEqual(
            pmmy["checks"]["Tarun Plus maximum loan amount"],
            "Not satisfied",
        )

    def test_zed_requires_manufacturing_and_udyam(self):
        profile = self.base()
        profile.update({"manufacturing": True, "udyam": True})
        zed = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-003")
        self.assertEqual(zed["checks"]["Manufacturing business"], "Satisfied")
        self.assertEqual(zed["checks"]["Valid Udyam registration"], "Satisfied")

        profile["manufacturing"] = False
        zed = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-003")
        self.assertEqual(zed["checks"]["Manufacturing business"], "Not satisfied")

        profile.update({"manufacturing": True, "udyam": False})
        zed = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-003")
        self.assertEqual(zed["checks"]["Valid Udyam registration"], "Not satisfied")

        profile["udyam"] = None
        zed = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-003")
        self.assertEqual(zed["checks"]["Valid Udyam registration"], "Unknown")

    def test_cgtmse_lender_answer_does_not_establish_mli_or_facility_eligibility(self):
        profile = self.base()
        profile["participating_lender"] = True
        cgtmse = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-002")

        self.assertEqual(
            cgtmse["checks"]["Participating lender and eligible credit facility"],
            "Unknown",
        )
        self.assertTrue(any("lender-mediated" in reason for reason in cgtmse["reasons"]))
        self.assertFalse(any("coverage" in label.lower() or "accepted" in label.lower()
                             for label in cgtmse["checks"]))

    def test_missing_critical_data_stays_unknown(self):
        profile = self.base()
        profile["enterprise_size"] = None
        profile["participating_lender"] = None
        cgtmse = next(item for item in evaluate(profile) if item["scheme"]["id"] == "IN-CENTRAL-002")
        self.assertEqual(cgtmse["status"], "More information needed")

    def test_verified_udyam_small_does_not_resolve_karnataka_policy_classification(self):
        profile = self.scenario3_profile()
        micro = self.karnataka_result(profile, "KA-STATE-001")
        small = self.karnataka_result(profile, "KA-STATE-002")
        self.assertEqual(micro["checks"]["Enterprise classification"], "Unknown")
        self.assertEqual(small["checks"]["Enterprise classification"], "Unknown")
        self.assertEqual(small["status"], "More information needed")

    def test_unverified_or_assumed_small_classification_stays_unknown(self):
        for value, verified in (
            ("Small", False),
            ("Small", None),
            ("Small (assumed; verify Udyam)", True),
        ):
            with self.subTest(value=value, verified=verified):
                profile = self.scenario3_profile()
                profile["enterprise_size"] = value
                profile["enterprise_size_verified"] = verified
                for scheme_id in ("KA-STATE-001", "KA-STATE-002"):
                    result = self.karnataka_result(profile, scheme_id)
                    self.assertEqual(result["checks"]["Enterprise classification"], "Unknown")

    def test_missing_activity_evidence_stays_unknown(self):
        profile = self.scenario3_profile()
        profile["industrial_activity"] = None
        result = self.karnataka_result(profile, "KA-STATE-002")
        self.assertEqual(result["checks"]["Eligible industrial activity"], "Unknown")

    def test_manufacturing_alone_does_not_establish_eligible_industrial_activity(self):
        profile = self.scenario3_profile()
        result = self.karnataka_result(profile, "KA-STATE-002")
        self.assertEqual(result["checks"]["Eligible industrial activity"], "Unknown")
        self.assertIn(
            "blocked",
            result["check_details"]["Eligible industrial activity"],
        )

    def test_missing_qualifying_asset_evidence_stays_unknown(self):
        profile = self.scenario3_profile()
        profile["qualifying_new_assets"] = None
        result = self.karnataka_result(profile, "KA-STATE-002")
        self.assertEqual(result["checks"]["Qualifying new fixed-asset investment"], "Unknown")

    def test_karnataka_claims_remain_unknown_even_when_legacy_booleans_are_set(self):
        profile = self.scenario3_profile()
        profile.update({
            "industrial_activity": False,
            "qualifying_new_assets": False,
            "zone_confirmed": True,
            "guidelines_verified": True,
        })
        result = self.karnataka_result(profile, "KA-STATE-002")
        self.assertEqual(result["checks"]["Enterprise classification"], "Unknown")
        self.assertEqual(result["checks"]["Eligible industrial activity"], "Unknown")
        self.assertEqual(result["checks"]["Qualifying new fixed-asset investment"], "Unknown")
        self.assertEqual(result["checks"]["Official taluk and policy zone confirmed"], "Unknown")
        self.assertEqual(result["checks"]["Investment timing and operative guideline conditions verified"], "Unknown")

    def test_explicit_negative_verified_zed_conditions_remain_not_satisfied(self):
        profile = self.base()
        profile["manufacturing"] = False
        zed = next(
            item for item in evaluate(profile)
            if item["scheme"]["id"] == "IN-CENTRAL-003"
        )
        self.assertEqual(zed["checks"]["Manufacturing business"], "Not satisfied")

    def test_no_not_sure_and_not_provided_remain_distinguishable(self):
        self.assertEqual(normalize_tristate_answer("No"), (True, False))
        self.assertEqual(normalize_tristate_answer("Not sure"), (True, None))
        self.assertEqual(normalize_tristate_answer("Not provided"), (False, None))
        with self.assertRaises(ValueError):
            normalize_tristate_answer(None)

        for field, check_name in (
            ("industrial_activity", "Eligible industrial activity"),
            ("zone_confirmed", "Official taluk and policy zone confirmed"),
            ("guidelines_verified", "Investment timing and operative guideline conditions verified"),
        ):
            with self.subTest(field=field):
                profile = self.scenario3_profile()
                profile[field] = None
                unsure = self.karnataka_result(profile, "KA-STATE-002")
                del profile[field]
                not_provided = self.karnataka_result(profile, "KA-STATE-002")
                self.assertEqual(unsure["checks"][check_name], "Unknown")
                self.assertEqual(not_provided["checks"][check_name], "Unknown")
                unsure_condition = next(
                    item for item in unsure["conditions"] if item["label"] == check_name
                )
                missing_condition = next(
                    item for item in not_provided["conditions"] if item["label"] == check_name
                )
                self.assertEqual(
                    unsure_condition["input_facts"][0]["answer_state"],
                    "not_sure",
                )
                self.assertEqual(
                    missing_condition["input_facts"][0]["answer_state"],
                    "not_provided",
                )

    def test_zone_is_not_inferred_from_city_or_taluk(self):
        profile = self.scenario3_profile()
        profile.update({"district": "Bengaluru Urban", "taluk": "Bengaluru"})
        result = self.karnataka_result(profile, "KA-STATE-002")
        self.assertEqual(result["checks"]["Official taluk and policy zone confirmed"], "Unknown")
        zone_condition = next(
            item for item in result["conditions"]
            if item["label"] == "Official taluk and policy zone confirmed"
        )
        self.assertEqual(zone_condition["input_facts"][0]["answer_state"], "not_provided")

    def test_micro_karnataka_subsidy_not_automatically_eligible(self):
        result = self.karnataka_result(self.base(), "KA-STATE-001")
        self.assertEqual(result["status"], "More information needed")

    def test_profile_requires_activity(self):
        self.assertTrue(validate_profile({"activity": ""}))


if __name__ == "__main__":
    unittest.main()
