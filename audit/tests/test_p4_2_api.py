import tempfile
import unittest
import io
from pathlib import Path

from audit.tools.api import create_app
from audit.tools.p4_2_lab import read_dependencies


class LabApiTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "register.sqlite"
        self.app = create_app(self.database)
        self.client = self.app.test_client()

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

    def test_dependency_crud_and_persistent_storage(self):
        dependency = {
            "provider_id": "P-TEST",
            "provider_name": "Synthetic Test Provider",
            "service": "Test service",
            "critical_function": "test_function",
            "criticality": "important",
            "transaction_share_pct": 5,
            "substitutability_hours": 1,
            "exit_strategy_status": "documented",
            "contract_reference": "SYN-TEST",
            "contract_start": "2026-01-01",
            "contract_expiry": "2027-01-01",
            "notice_period_days": 30,
            "home_jurisdiction": "EU",
            "subprocessor": "none",
            "data_location": "EU",
        }
        created = self.client.post("/api/dependencies", json=dependency)
        self.assertEqual(created.status_code, 201)
        dependency_id = created.json["dependency"]["dependency_id"]

        updated = self.client.put(
            f"/api/dependencies/{dependency_id}",
            json={**dependency, "provider_name": "Edited Synthetic Provider"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(
            updated.json["dependency"]["provider_name"], "Edited Synthetic Provider"
        )
        self.assertEqual(
            self.client.get("/api/dependencies?q=Edited Synthetic").json["dependencies"][0]["dependency_id"],
            dependency_id,
        )

        restarted_client = create_app(self.database).test_client()
        self.assertEqual(len(restarted_client.get("/api/dependencies").json["dependencies"]), 9)
        deleted = restarted_client.delete(f"/api/dependencies/{dependency_id}")
        self.assertEqual(deleted.status_code, 200)
        restarted_again = create_app(self.database).test_client()
        self.assertEqual(len(restarted_again.get("/api/dependencies").json["dependencies"]), 8)
        self.assertEqual(
            restarted_again.delete(f"/api/dependencies/{dependency_id}").status_code, 404
        )

    def test_dependency_validation_and_csv_import_export(self):
        invalid = self.client.post(
            "/api/dependencies",
            json={"provider_id": "P-BAD", "transaction_share_pct": -1},
        )
        self.assertEqual(invalid.status_code, 400)
        self.assertIn("provider_name is required", invalid.json["error"])

        source_csv = (
            Path(__file__).resolve().parents[1]
            / "tools"
            / "data"
            / "third_party_register.csv"
        ).read_bytes()
        imported = self.client.post(
            "/api/register/import.csv",
            data={"file": (io.BytesIO(source_csv), "synthetic.csv")},
            content_type="multipart/form-data",
        )
        self.assertEqual(imported.status_code, 200)
        self.assertEqual(imported.json["imported"], 8)
        export = self.client.get("/api/dependencies.csv")
        self.assertEqual(export.status_code, 200)
        self.assertIn(b"due_diligence_status", export.data)
        self.assertIn(b"DEP-001", export.data)
        self.assertEqual(len(read_dependencies(self.database)), 8)

    def test_csv_import_rejects_non_utf8(self):
        response = self.client.post(
            "/api/register/import.csv",
            data={"file": (io.BytesIO(b"\xff\xfe"), "bad.csv")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("UTF-8", response.json["error"])

    def test_dashboard_api_handles_an_empty_register(self):
        for dependency in read_dependencies(self.database):
            response = self.client.delete(
                f"/api/dependencies/{dependency['dependency_id']}"
            )
            self.assertEqual(response.status_code, 200)
        register = self.client.get("/api/register")
        summary = self.client.get("/api/summary")
        self.assertEqual(register.status_code, 200)
        self.assertEqual(register.json["services"], [])
        self.assertEqual(summary.json["service_groups"], 0)
        self.assertIsNone(summary.json["mean_hhi_0_to_10000"])

    def test_unknown_route_returns_json_error(self):
        response = self.client.get("/not-a-route")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"], "Endpoint not found")


if __name__ == "__main__":
    unittest.main()
