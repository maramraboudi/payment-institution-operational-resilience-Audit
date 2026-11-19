import csv
import json
import tempfile
import unittest
from pathlib import Path

from audit.tools.p4_2_lab import (
    analyze_register,
    classify_incidents,
    initialize_register,
    run_failover_demo,
)


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "audit" / "tools" / "data"


class RegisterTests(unittest.TestCase):
    def test_load_and_analyze_synthetic_register(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "register.sqlite"
            count = initialize_register(DATA / "third_party_register.csv", database)
            results = analyze_register(database, DATA / "impact_tolerances.json")
        self.assertEqual(count, 8)
        by_service = {(row["critical_function"], row["service"]): row for row in results}
        self.assertTrue(
            by_service[("card_authorization", "Key management")]["critical_dependency_flag"]
        )
        self.assertEqual(
            by_service[("card_authorization", "Key management")]["top_provider_share_pct"],
            85.0,
        )
        self.assertTrue(
            by_service[("instant_payments", "Payment network")]["critical_dependency_flag"]
        )
        self.assertFalse(
            by_service[("merchant_portal", "Merchant portal")]["critical_dependency_flag"]
        )

    def test_rejects_unbalanced_function_volume(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "bad.csv"
            with (DATA / "third_party_register.csv").open(newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            rows[0]["transaction_share_pct"] = "80"
            with source.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaisesRegex(ValueError, "must total 100"):
                initialize_register(source, Path(temp_dir) / "bad.sqlite")


class IncidentTests(unittest.TestCase):
    def test_classifies_and_requires_human_confirmation(self):
        cases = json.loads((DATA / "incident_cases.json").read_text(encoding="utf-8"))
        thresholds = json.loads((DATA / "incident_thresholds.json").read_text(encoding="utf-8"))
        results = classify_incidents(cases, thresholds)
        self.assertEqual([row["classification"] for row in results], [
            "potentially_major",
            "potentially_major",
            "potentially_major",
        ])
        self.assertTrue(all(row["human_confirmation_required"] for row in results))
        self.assertEqual(
            results[1]["notification_template"]["incident_id"], "SYN-INC-002"
        )

    def test_low_impact_case_is_monitor_only(self):
        thresholds = json.loads((DATA / "incident_thresholds.json").read_text(encoding="utf-8"))
        case = {
            "incident_id": "SYN-INC-004",
            "critical_function": "merchant_portal",
            "impact_tolerance_minutes": 480,
            "duration_minutes": 5,
            "impacted_clients": 2,
            "transaction_volume_pct": 0,
            "countries_affected": 1,
            "financial_impact_eur": 0,
            "data_confidentiality_impact": False,
            "data_integrity_impact": False,
        }
        self.assertEqual(classify_incidents([case], thresholds)[0]["classification"], "non_major_monitor")


class FailoverTests(unittest.TestCase):
    def test_demo_moves_requests_to_secondary_within_tolerance(self):
        result = run_failover_demo(5)
        self.assertEqual(result["initial_request"]["node"], "node-a")
        self.assertEqual(result["recovery_request"]["node"], "node-b")
        self.assertEqual(result["result"], "PASS")
        self.assertTrue(result["within_demo_tolerance"])


if __name__ == "__main__":
    unittest.main()
