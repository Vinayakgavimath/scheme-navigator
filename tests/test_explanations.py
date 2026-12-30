import unittest

from scheme_navigator.assessment import assess_selected
from scheme_navigator.explanations import (
    ExplanationProvider,
    explain_assessment,
    explanation_context,
)


class StaticProvider(ExplanationProvider):
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.received = None

    def explain(self, context):
        self.received = context
        if self.error:
            raise self.error
        return self.response


class ExplanationTests(unittest.TestCase):
    def setUp(self):
        self.assessment = assess_selected(
            {"manufacturing": True, "udyam": True},
            "IN-CENTRAL-003",
        )

    def test_disabled_provider_uses_deterministic_text_without_calling_provider(self):
        provider = StaticProvider()

        explanation = explain_assessment(self.assessment, provider, enabled=False)

        self.assertEqual(explanation.mode, "deterministic")
        self.assertIsNone(provider.received)
        self.assertIn(self.assessment["outcome"], explanation.text)

    def test_provider_receives_only_result_context_and_must_preserve_states(self):
        context = explanation_context(self.assessment)
        provider = StaticProvider({
            "segments": [
                {
                    "rule_id": condition["rule_id"],
                    "status": condition["status"],
                    "template_id": "plain",
                    "source_ids": condition["source_ids"],
                }
                for condition in context["conditions"]
            ]
        })

        explanation = explain_assessment(self.assessment, provider, enabled=True)

        self.assertEqual(explanation.mode, "constrained_provider")
        self.assertNotIn("profile", provider.received)
        self.assertNotIn("applicant", provider.received)
        self.assertEqual(
            {item["status"] for item in provider.received["conditions"]},
            {item["status"] for item in self.assessment["conditions"]},
        )

    def test_provider_cannot_change_status_or_add_source_citations(self):
        condition = self.assessment["conditions"][0]
        provider = StaticProvider({
            "segments": [{
                "rule_id": condition["rule_id"],
                "status": "Not satisfied",
                "template_id": "plain",
                "source_ids": ["invented-source"],
            }]
        })

        explanation = explain_assessment(self.assessment, provider, enabled=True)

        self.assertEqual(explanation.mode, "deterministic_fallback")
        self.assertIn("not an approval or guarantee", explanation.text)
        self.assertEqual(self.assessment["outcome"], "Potential match")

    def test_provider_failure_falls_back_without_changing_assessment(self):
        before = self.assessment["outcome"]
        provider = StaticProvider(error=TimeoutError("provider timed out"))

        explanation = explain_assessment(self.assessment, provider, enabled=True)

        self.assertEqual(explanation.mode, "deterministic_fallback")
        self.assertIn("provider timed out", explanation.fallback_reason)
        self.assertEqual(self.assessment["outcome"], before)


if __name__ == "__main__":
    unittest.main()
