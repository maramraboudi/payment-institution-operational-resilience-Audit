import tempfile
import unittest
from pathlib import Path

from audit.tools.api import create_app


class LabApiTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database = Path(self.temp_dir.name) / "register.sqlite"
        self.client = create_app(database).test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_health_is_local_lab(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["data"], "synthetic")

    def test_register_uses_pandas_analysis_results(self):
        response = self.client.get("/api/register")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["data_status"], "synthetic")
        self.assertEqual(response.json["dependencies"], 8)
        self.assertEqual(len(response.json["services"]), 5)
        self.assertTrue(
            next(
                row for row in response.json["services"]
                if row["service"] == "Key management"
            )["critical_dependency_flag"]
        )

    def test_incident_cases_keep_human_decision_gate(self):
        response = self.client.get("/api/incidents")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json["cases"]), 3)
        self.assertTrue(
            all(item["human_confirmation_required"] for item in response.json["cases"])
        )
        self.assertEqual(response.json["data_status"], "synthetic")

    def test_concentration_export_is_csv(self):
        response = self.client.get("/api/register.csv")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response.content_type)
        self.assertIn(b"hhi_0_to_10000", response.data)

    def test_summary_and_provider_register_are_synthetic(self):
        summary = self.client.get("/api/summary")
        providers = self.client.get("/api/providers")
        self.assertEqual(summary.status_code, 200)
        self.assertEqual(summary.json["data_status"], "synthetic")
        self.assertEqual(summary.json["critical_groups_flagged"], 4)
        self.assertEqual(providers.status_code, 200)
        self.assertEqual(len(providers.json["providers"]), 8)

    def test_unknown_route_returns_json_error(self):
        response = self.client.get("/not-a-route")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"], "Endpoint not found")


if __name__ == "__main__":
    unittest.main()
