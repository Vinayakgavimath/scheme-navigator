import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


class AppSmokeTests(unittest.TestCase):
    def test_app_renders_and_displays_results_after_submission(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn("Scheme Navigator", [item.value for item in app.title])

        activity = next(
            item for item in app.text_input
            if item.label == "What does the business make or sell?"
        )
        activity.set_value("small manufacturing unit")
        submit = next(item for item in app.button if item.label == "Find relevant schemes")
        submit.click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertIn("Your preliminary results", [item.value for item in app.subheader])
        self.assertGreater(len(app.get("link_button")), 0)


if __name__ == "__main__":
    unittest.main()
