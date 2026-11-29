import csv
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from audit.tools.p4_2_lab import (
    analyze_register,
    classify_incidents,
    import_dependencies,
    initialize_register,
    read_dependencies,
    run_failover_demo,
    save_dependency,
    update_dependency,
    delete_dependency,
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

    def test_seed_is_idempotent_and_does_not_overwrite_local_changes(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "register.sqlite"
            initialize_register(DATA / "third_party_register.csv", database)
            connection = sqlite3.connect(database)
            with connection:
                connection.execute(
                    "UPDATE dependencies SET findings = ? WHERE dependency_id = ?",
                    ("Locally amended synthetic note", "DEP-001"),
                )
            connection.close()
            initialize_register(DATA / "third_party_register.csv", database)
            rows = read_dependencies(database)
        self.assertEqual(len(rows), 8)
        self.assertEqual(rows[0]["findings"], "Locally amended synthetic note")

    def test_seed_does_not_restore_a_deleted_dependency(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "register.sqlite"
            initialize_register(DATA / "third_party_register.csv", database)
            delete_dependency(database, "DEP-001")
            initialize_register(DATA / "third_party_register.csv", database)
            rows = read_dependencies(database)
        self.assertEqual(len(rows), 7)
        self.assertNotIn("DEP-001", {row["dependency_id"] for row in rows})

    def test_unbalanced_share_is_reported_for_editable_register(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "register.sqlite"
            initialize_register(DATA / "third_party_register.csv", database)
            connection = sqlite3.connect(database)
            with connection:
                connection.execute(
                    "UPDATE dependencies SET transaction_share_pct = 80 "
                    "WHERE dependency_id = 'DEP-001'"
                )
            connection.close()
            results = analyze_register(database, DATA / "impact_tolerances.json")
        key_management = next(
            row for row in results if row["service"] == "Key management"
        )
        self.assertEqual(key_management["share_validation"], "review_required")
        self.assertIsNone(key_management["hhi_0_to_10000"])
        self.assertEqual(
            key_management["hhi_validation"], "not_calculated_share_mismatch"
        )
        self.assertIn("transaction shares do not total 100%", key_management["flags"])

    def test_migrates_existing_legacy_register_without_reseeding(self):
        legacy_fields = (
            "provider_id", "provider_name", "service", "critical_function",
            "criticality", "transaction_share_pct", "substitutability_hours",
            "exit_strategy_status", "contract_reference", "contract_start",
            "contract_expiry", "notice_period_days", "home_jurisdiction",
            "subprocessor", "data_location",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "legacy.sqlite"
            with (DATA / "third_party_register.csv").open(
                newline="", encoding="utf-8"
            ) as source_file:
                row = next(csv.DictReader(source_file))
            connection = sqlite3.connect(database)
            connection.execute(
                """
                CREATE TABLE dependencies (
                    provider_id TEXT NOT NULL,
                    provider_name TEXT NOT NULL,
                    service TEXT NOT NULL,
                    critical_function TEXT NOT NULL,
                    criticality TEXT NOT NULL,
                    transaction_share_pct REAL NOT NULL,
                    substitutability_hours REAL NOT NULL,
                    exit_strategy_status TEXT NOT NULL,
                    contract_reference TEXT NOT NULL,
                    contract_start TEXT NOT NULL,
                    contract_expiry TEXT NOT NULL,
                    notice_period_days INTEGER NOT NULL,
                    home_jurisdiction TEXT NOT NULL,
                    subprocessor TEXT NOT NULL,
                    data_location TEXT NOT NULL,
                    PRIMARY KEY (provider_id, service, critical_function)
                )
                """
            )
            connection.execute(
                f"INSERT INTO dependencies ({', '.join(legacy_fields)}) "
                f"VALUES ({', '.join('?' for _ in legacy_fields)})",
                [row[field] for field in legacy_fields],
            )
            connection.commit()
            connection.close()

            initialize_register(DATA / "third_party_register.csv", database)
            records = read_dependencies(database)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["provider_name"], "MedCrypt HSM Services")
        self.assertTrue(records[0]["dependency_id"].startswith("DEP-"))
        self.assertEqual(records[0]["due_diligence_status"], "not_assessed")

    def test_dependency_create_update_import_and_delete(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "register.sqlite"
            initialize_register(DATA / "third_party_register.csv", database)
            added = save_dependency(database, {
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
            })
            updated = update_dependency(
                database, added["dependency_id"], {**added, "findings": "Reviewed"}
            )
            self.assertEqual(updated["findings"], "Reviewed")
            analysis = analyze_register(database, DATA / "impact_tolerances.json")
            new_function = next(
                row for row in analysis if row["critical_function"] == "test_function"
            )
            self.assertIn("no draft impact tolerance configured", new_function["flags"])
            self.assertEqual(import_dependencies(database, [added]), 1)
            self.assertEqual(len(read_dependencies(database)), 9)
            delete_dependency(database, added["dependency_id"])
            self.assertEqual(len(read_dependencies(database)), 8)

    def test_rejects_invalid_risk_score_and_contract_dates(self):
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
        dependency["inherent_risk_score"] = 6
        with self.assertRaisesRegex(ValueError, "between 1 and 5"):
            save_dependency(Path(":memory:"), dependency)
        dependency["inherent_risk_score"] = 4
        dependency["contract_start"] = "20260101"
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            save_dependency(Path(":memory:"), dependency)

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
            "training_priority_review",
            "training_priority_review",
            "training_priority_review",
        ])
        self.assertTrue(all(row["regulatory_classification"] == "not determined" for row in results))
        self.assertTrue(all(row["human_confirmation_required"] for row in results))
        self.assertTrue(all("not determined" in row["regulatory_notification_required"] for row in results))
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
        self.assertEqual(classify_incidents([case], thresholds)[0]["classification"], "training_monitor")

    def test_rejects_negative_incident_input(self):
        thresholds = json.loads((DATA / "incident_thresholds.json").read_text(encoding="utf-8"))
        case = {
            "incident_id": "SYN-INC-BAD",
            "critical_function": "merchant_portal",
            "impact_tolerance_minutes": 480,
            "duration_minutes": -1,
            "impacted_clients": 2,
            "transaction_volume_pct": 0,
            "countries_affected": 1,
            "financial_impact_eur": 0,
            "data_confidentiality_impact": False,
            "data_integrity_impact": False,
        }
        with self.assertRaisesRegex(ValueError, "finite and non-negative"):
            classify_incidents([case], thresholds)


class FailoverTests(unittest.TestCase):
    def test_demo_moves_requests_to_secondary_within_tolerance(self):
        result = run_failover_demo(5)
        self.assertEqual(result["initial_request"]["node"], "node-a")
        self.assertEqual(result["recovery_request"]["node"], "node-b")
        self.assertEqual(result["result"], "PASS")
        self.assertTrue(result["within_demo_tolerance"])
        self.assertGreaterEqual(result["failure_detection_ms"], 0)
        self.assertGreaterEqual(result["failover_initiation_delay_ms"], 0)
        self.assertEqual(result["downtime_ms"], result["recovery_time_ms"])
        self.assertEqual(result["rpo"], "not measured; demo has no durable or independently replicated state")
        self.assertTrue(result["request_outcomes"]["recovery_request_id_matches"])


if __name__ == "__main__":
    unittest.main()
