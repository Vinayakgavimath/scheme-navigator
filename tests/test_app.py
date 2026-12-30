import os
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from scheme_navigator.explanations import Explanation, FollowUpAnswer


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


class AppSmokeTests(unittest.TestCase):
    def _complete_pmmy_assessment(self, app):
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
            item for item in app.button
            if item.label == "Run preliminary assessment"
        ).click().run()
        self.assertEqual(len(app.exception), 0)

    def test_explicit_ai_action_renders_validated_mocked_response(self):
        response = {
            "summary": (
                "This explanation reflects only the deterministic result and "
                "recorded context."
            ),
            "why_relevant": (
                "The selected route is associated with the support area recorded "
                "for this assessment."
            ),
            "benefit_ids": ["BEN-ZED-BASE"],
            "document_ids": ["DOC-ZED-UDYAM"],
            "application_step_ids": ["STEP-ZED-PLEDGE"],
            "source_ids": [
                "SRC-ZED-SUBSIDY",
                "SRC-ZED-FAQ",
                "SRC-ZED-LEVELS",
            ],
        }

        class FakeProvider:
            def explain(self, context):
                self.context = context
                return response

            def answer_follow_up(self, context, question):
                raise AssertionError("This test submits no follow-up question.")

        fake_provider = FakeProvider()
        with patch(
            "scheme_navigator.ui.GroqChatCompletionProvider.from_environment",
            return_value=fake_provider,
        ) as provider_factory:
            with patch("scheme_navigator.groq_provider.urlopen") as mocked_urlopen:
                app = AppTest.from_file(str(APP_PATH)).run()
                next(
                    item for item in app.text_input
                    if item.label == "What does the business make or sell?"
                ).set_value("synthetic garment maker")
                next(
                    item for item in app.selectbox
                    if item.label == "What kind of support are you exploring?"
                ).set_value("Certification support")
                next(
                    item for item in app.button
                    if item.label == "Save profile and find relevant schemes"
                ).click().run()
                next(
                    item for item in app.selectbox
                    if item.label == "Scheme to review"
                ).set_value("IN-CENTRAL-003")
                next(
                    item for item in app.button
                    if item.label == "Open scheme details"
                ).click().run()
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
                provider_factory.assert_not_called()
                next(
                    item for item in app.checkbox
                    if item.label.startswith("I confirm I selected a Groq Free-tier model")
                ).set_value(True).run()
                next(
                    item for item in app.button
                    if item.label == "Generate AI explanation"
                ).click().run()

        self.assertEqual(len(app.exception), 0)
        provider_factory.assert_called_once()
        mocked_urlopen.assert_not_called()
        self.assertTrue(any(
            "AI-generated explanation" in item.value
            for item in app.markdown
        ))
        self.assertTrue(any(
            "Verified catalogue benefits referenced" in item.value
            for item in app.markdown
        ))
        self.assertTrue(any(
            "Overall result: Potential match" in item.value
            for item in app.markdown
        ))

    def test_startup_assessment_and_missing_key_ai_action_never_call_groq(self):
        with patch.dict(
            os.environ,
            {"GROQ_API_KEY": "", "GROQ_MODEL": ""},
        ):
            with patch("scheme_navigator.groq_provider.urlopen") as mocked_urlopen:
                app = AppTest.from_file(str(APP_PATH)).run()
                next(
                    item for item in app.text_input
                    if item.label == "What does the business make or sell?"
                ).set_value("synthetic garment maker")
                next(
                    item for item in app.selectbox
                    if item.label == "What kind of support are you exploring?"
                ).set_value("Certification support")
                next(
                    item for item in app.button
                    if item.label == "Save profile and find relevant schemes"
                ).click().run()
                next(
                    item for item in app.selectbox
                    if item.label == "Scheme to review"
                ).set_value("IN-CENTRAL-003")
                next(
                    item for item in app.button
                    if item.label == "Open scheme details"
                ).click().run()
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
                self.assertTrue(any(
                    item.label.startswith("I confirm I selected a Groq Free-tier model")
                    for item in app.checkbox
                ))
                next(
                    item for item in app.checkbox
                    if item.label.startswith("I confirm I selected a Groq Free-tier model")
                ).set_value(True).run()
                next(
                    item for item in app.button
                    if item.label == "Generate AI explanation"
                ).click().run()

                self.assertEqual(len(app.exception), 0)
                self.assertTrue(any(
                    "Deterministic fallback" in item.value
                    for item in app.markdown
                ))
                self.assertTrue(any(
                    "Overall result: Potential match" in item.value
                    for item in app.markdown
                ))
                mocked_urlopen.assert_not_called()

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
        app.session_state["latest_ai_explanation"] = Explanation(
            text="old explanation",
            source_ids=(),
            mode="deterministic_fallback",
        )
        app.session_state["latest_ai_follow_up"] = FollowUpAnswer("old follow-up")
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
        for key in (
            "latest_assessment",
            "latest_profile_for_assessment",
            "latest_ai_explanation",
            "latest_ai_follow_up",
        ):
            self.assertIsNone(app.session_state.get(key))

    def test_selecting_a_different_scheme_clears_assessment_and_ai_state(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        self._complete_pmmy_assessment(app)
        self.assertEqual(
            app.session_state["latest_assessment"]["scheme_id"],
            "IN-CENTRAL-001",
        )
        app.session_state["latest_ai_explanation"] = Explanation(
            text="previous scheme explanation",
            source_ids=(),
            mode="deterministic_fallback",
        )
        app.session_state["latest_ai_follow_up"] = FollowUpAnswer(
            "previous scheme follow-up"
        )

        next(
            item for item in app.selectbox
            if item.label == "Scheme to review"
        ).set_value("IN-CENTRAL-002").run()

        for key in (
            "latest_assessment",
            "latest_profile_for_assessment",
            "latest_ai_explanation",
            "latest_ai_follow_up",
        ):
            self.assertIsNone(app.session_state.get(key))
        self.assertFalse(app.session_state["assessment_started"])
        self.assertNotIn("Preliminary assessment", [item.value for item in app.subheader])

    def test_rerendering_the_same_scheme_preserves_valid_assessment_and_ai_state(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        self._complete_pmmy_assessment(app)
        assessment = app.session_state["latest_assessment"]
        explanation = Explanation(
            text="current explanation",
            source_ids=(),
            mode="deterministic_fallback",
        )
        follow_up = FollowUpAnswer("current follow-up")
        app.session_state["latest_ai_explanation"] = explanation
        app.session_state["latest_ai_follow_up"] = follow_up

        app.run()

        self.assertEqual(app.session_state["latest_assessment"], assessment)
        self.assertEqual(app.session_state["latest_ai_explanation"], explanation)
        self.assertEqual(app.session_state["latest_ai_follow_up"], follow_up)
        self.assertIn("Preliminary assessment", [item.value for item in app.subheader])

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
