import unittest

from scheme_navigator.discovery import discover, filter_discovery_results


class DiscoveryTests(unittest.TestCase):
    def test_retail_loan_discovery_suggests_lending_routes_not_eligibility(self):
        results = discover({
            "activity": "retail shop",
            "state": "Other",
            "support_need": "loan",
            "manufacturing": False,
        })

        ids = {item["scheme_id"] for item in results}
        self.assertEqual(ids, {"IN-CENTRAL-001", "IN-CENTRAL-002"})
        for item in results:
            self.assertEqual(item["route_relevance"], "possible")
            self.assertNotIn("outcome", item)
            self.assertNotIn("status", item)
            self.assertNotIn("benefit_amount", item)

    def test_manufacturer_can_discover_zed_and_conditional_karnataka_routes(self):
        results = discover({
            "activity": "garment manufacturing",
            "state": "Karnataka",
            "support_need": "machinery_or_technology",
            "manufacturing": True,
            "enterprise_size": "Small",
            "enterprise_size_verified": True,
        })

        ids = {item["scheme_id"] for item in results}
        self.assertIn("IN-CENTRAL-003", ids)
        self.assertIn("KA-STATE-001", ids)
        self.assertIn("KA-STATE-002", ids)
        self.assertNotIn("IN-CENTRAL-004", ids)
        karnataka = [item for item in results if item["scheme_id"].startswith("KA-")]
        self.assertTrue(all("Unknown" not in item["route_relevance"] for item in karnataka))
        self.assertTrue(all(item["what_is_unresolved"] for item in karnataka))

    def test_unanswered_discovery_returns_needs_user_choice_not_eligibility(self):
        results = discover({
            "activity": "",
            "state": None,
            "support_need": None,
            "manufacturing": None,
        })

        self.assertEqual(len(results), 5)
        self.assertTrue(all(
            item["route_relevance"] == "needs_user_choice"
            for item in results
        ))

    def test_route_filter_only_filters_discovery_results(self):
        results = discover({"support_need": "loan"})

        filtered = filter_discovery_results(results, ["loan"])

        self.assertEqual(
            {item["scheme_id"] for item in filtered},
            {"IN-CENTRAL-001"},
        )


if __name__ == "__main__":
    unittest.main()
