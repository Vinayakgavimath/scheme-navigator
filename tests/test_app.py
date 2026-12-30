import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


class AppSmokeTests(unittest.TestCase):
    def test_empty_discovery_submission_shows_input_error_without_stale_results(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        next(
            item for item in app.text_input
            if item.label == "What does the business make or sell?"
        ).set_value("   ")
        next(
            item for item in app.button
            if item.label == "Save profile and find relevant schemes"
        ).click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any("Describe the business activity." in item.value for item in app.error))
        self.assertNotIn("Potentially relevant routes", [item.value for item in app.subheader])

    def test_profile_discovery_details_and_assessment_render_without_exceptions(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn("Scheme Navigator", [item.value for item in app.title])

        next(
            item for item in app.text_input
            if item.label == "What does the business make or sell?"
        ).set_value("small garment manufacturer")
        next(
            item for item in app.selectbox
            if item.label == "What kind of support are you exploring?"
        ).set_value("Certification support")
        [
            item for item in app.selectbox
            if item.label == "Is the business mainly engaged in manufacturing?"
        ][-1].set_value("Yes")
        next(
            item for item in app.selectbox
            if item.label == "Does the business report a Udyam registration?"
        ).set_value("Yes")
        next(
            item for item in app.button
            if item.label == "Save profile and find relevant schemes"
        ).click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertIn("Potentially relevant routes", [item.value for item in app.subheader])
        next(
            item for item in app.selectbox
            if item.label == "Scheme to review"
        ).set_value("IN-CENTRAL-003")
        next(item for item in app.button if item.label == "Open scheme details").click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertIn("Scheme details", [item.value for item in app.subheader])
        next(
            item for item in app.button
            if item.label == "Start or update detailed assessment"
        ).click().run()
        [
            item for item in app.selectbox
            if item.label == "Is the business mainly engaged in manufacturing?"
        ][-1].set_value("Yes")
        next(
            item for item in app.selectbox
            if item.label == "Does the business report a valid Udyam registration?"
        ).set_value("Yes")
        next(
            item for item in app.button
            if item.label == "Run preliminary assessment"
        ).click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertIn("Preliminary assessment", [item.value for item in app.subheader])
        self.assertTrue(any(
            "not independently verified" in item.value
            for item in app.markdown
        ))
        self.assertGreater(len(app.get("download_button")), 0)
        self.assertTrue(any(
            "not a full profile backup" in item.value
            for item in app.info
        ))
        self.assertTrue(any(
            "Assessment record release: v1.3.0" in item.value
            and "evaluator" in item.value
            for item in app.caption
        ))
        self.assertEqual(
            app.get("download_button")[0].label,
            "Download minimized assessment record (not a profile backup)",
        )

    def test_karnataka_assessment_captures_site_and_project_without_estimating_subsidy(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        next(
            item for item in app.text_input
            if item.label == "What does the business make or sell?"
        ).set_value("small garment manufacturer expanding production")
        next(
            item for item in app.selectbox
            if item.label == "Where is the business located?"
        ).set_value("Karnataka")
        next(
            item for item in app.selectbox
            if item.label == "What kind of support are you exploring?"
        ).set_value("Capital support")
        next(
            item for item in app.button
            if item.label == "Save profile and find relevant schemes"
        ).click().run()
        next(
            item for item in app.selectbox
            if item.label == "Scheme to review"
        ).set_value("KA-STATE-002")
        next(item for item in app.button if item.label == "Open scheme details").click().run()
        next(
            item for item in app.button
            if item.label == "Start or update detailed assessment"
        ).click().run()
        next(
            item for item in app.selectbox
            if item.label == "Project type"
        ).set_value("Expansion")
        next(
            item for item in app.text_input
            if item.label == "Exact taluk for site 1 (optional)"
        ).set_value("Bengaluru")
        next(
            item for item in app.text_input
            if item.label == "Business activity at site 1"
        ).set_value("Garment production")
        next(
            item for item in app.button
            if item.label == "Run preliminary assessment"
        ).click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertIn("Preliminary assessment", [item.value for item in app.subheader])
        self.assertTrue(any(
            "Overall result: More information needed" in item.value
            for item in app.markdown
        ))
        self.assertTrue(any(
            "Information collected but not used to confirm eligibility"
            in item.value
            for item in app.markdown
        ))
        self.assertTrue(any(
            "They do not establish eligible industrial activity" in item.value
            for item in app.markdown
        ))
        saved = app.session_state["saved_profile"]
        self.assertEqual(saved["entities"]["sites"][0]["facts"]["taluk"]["value"], "Bengaluru")
        self.assertEqual(saved["entities"]["projects"][0]["facts"]["project_type"]["value"], "Expansion")
        self.assertFalse(any("estimated subsidy" in item.value.casefold() for item in app.markdown))
        self.assertEqual(
            next(
                item for item in app.text_input
                if item.label == "Exact taluk for site 1 (optional)"
            ).value,
            "Bengaluru",
        )
        self.assertEqual(
            next(item for item in app.selectbox if item.label == "Project type").value,
            "Expansion",
        )

        next(
            item for item in app.text_input
            if item.label == "Enabling go-ahead date (optional, YYYY-MM-DD)"
        ).set_value("2026-02-30")
        next(
            item for item in app.button
            if item.label == "Run preliminary assessment"
        ).click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any(
            "Enabling go-ahead date must use YYYY-MM-DD." in item.value
            for item in app.error
        ))
        self.assertNotIn("Preliminary assessment", [item.value for item in app.subheader])

    def test_pmmy_loan_route_keeps_activity_unknown_and_shows_amount_band(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        next(
            item for item in app.text_input
            if item.label == "What does the business make or sell?"
        ).set_value("retail shop")
        next(
            item for item in app.selectbox
            if item.label == "What kind of support are you exploring?"
        ).set_value("Business loan or working capital")
        next(
            item for item in app.button
            if item.label == "Save profile and find relevant schemes"
        ).click().run()
        discovered_ids = {
            item["scheme_id"]
            for item in app.session_state["discovery_results"]
        }
        self.assertEqual(discovered_ids, {"IN-CENTRAL-001", "IN-CENTRAL-002"})
        next(
            item for item in app.selectbox
            if item.label == "Scheme to review"
        ).set_value("IN-CENTRAL-001")
        next(item for item in app.button if item.label == "Open scheme details").click().run()
        next(
            item for item in app.button
            if item.label == "Start or update detailed assessment"
        ).click().run()
        next(
            item for item in app.number_input
            if item.label == "Expected loan amount (₹ lakh, optional)"
        ).set_value(5.0)
        next(
            item for item in app.button
            if item.label == "Run preliminary assessment"
        ).click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any(
            "Income-generating eligible activity — Unknown" in item.value
            for item in app.markdown
        ))
        self.assertTrue(any("Tarun Plus: above ₹10 lakh to ₹20 lakh" in item.value for item in app.markdown))

    def test_scenario_b_manufacturer_discovers_zed_and_karnataka_without_eligibility_inference(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        next(
            item for item in app.text_input
            if item.label == "What does the business make or sell?"
        ).set_value("garment manufacturing")
        next(
            item for item in app.selectbox
            if item.label == "Where is the business located?"
        ).set_value("Karnataka")
        next(
            item for item in app.selectbox
            if item.label == "What kind of support are you exploring?"
        ).set_value("Machinery or technology support")
        [
            item for item in app.selectbox
            if item.label == "Is the business mainly engaged in manufacturing?"
        ][-1].set_value("Yes")
        next(
            item for item in app.button
            if item.label == "Save profile and find relevant schemes"
        ).click().run()

        discovered_ids = {
            item["scheme_id"]
            for item in app.session_state["discovery_results"]
        }
        self.assertTrue({"IN-CENTRAL-003", "KA-STATE-001", "KA-STATE-002"} <= discovered_ids)
        self.assertNotIn("IN-CENTRAL-004", discovered_ids)
        next(
            item for item in app.selectbox
            if item.label == "Scheme to review"
        ).set_value("IN-CENTRAL-003")
        next(item for item in app.button if item.label == "Open scheme details").click().run()
        next(
            item for item in app.button
            if item.label == "Start or update detailed assessment"
        ).click().run()
        next(
            item for item in app.button
            if item.label == "Run preliminary assessment"
        ).click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any(
            "Manufacturing business — Satisfied" in item.value
            for item in app.markdown
        ))
        self.assertTrue(any(
            "Valid Udyam registration — Unknown" in item.value
            for item in app.markdown
        ))
        self.assertFalse(any("eligible for ZED" in item.value.casefold() for item in app.markdown))

    def test_cgtmse_assessment_does_not_infer_member_or_coverage_status(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        next(
            item for item in app.text_input
            if item.label == "What does the business make or sell?"
        ).set_value("small retail business")
        next(
            item for item in app.selectbox
            if item.label == "What kind of support are you exploring?"
        ).set_value("Credit guarantee route")
        next(
            item for item in app.button
            if item.label == "Save profile and find relevant schemes"
        ).click().run()
        next(
            item for item in app.selectbox
            if item.label == "Scheme to review"
        ).set_value("IN-CENTRAL-002")
        next(item for item in app.button if item.label == "Open scheme details").click().run()
        next(
            item for item in app.button
            if item.label == "Start or update detailed assessment"
        ).click().run()
        next(
            item for item in app.text_input
            if item.label == "Lender's legal name (optional)"
        ).set_value("Example Bank")
        next(
            item for item in app.selectbox
            if item.label == "Was the exact lender checked against a current official CGTMSE MLI list?"
        ).set_value("Yes")
        next(
            item for item in app.selectbox
            if item.label == "Facility stage"
        ).set_value("Sanctioned")
        next(
            item for item in app.button
            if item.label == "Run preliminary assessment"
        ).click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any(
            "Participating lender and eligible credit facility — Unknown" in item.value
            for item in app.markdown
        ))
        self.assertTrue(any(
            "CGTMSE components not evaluated by this MVP" in item.value
            for item in app.markdown
        ))
        self.assertTrue(any(
            "Information collected but not used to confirm eligibility"
            in item.value
            for item in app.markdown
        ))
        self.assertTrue(any(
            "eligible MLI status" in item.value
            for item in app.markdown
        ))


if __name__ == "__main__":
    unittest.main()
