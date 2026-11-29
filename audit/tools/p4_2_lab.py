#!/usr/bin/env python3
"""Reproducible, synthetic-data lab tools for the P4.2 case study."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sqlite3
import threading
import time
import uuid
from collections import defaultdict
from contextlib import closing
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen


REGISTER_FIELDS = (
    "dependency_id",
    "provider_id",
    "provider_name",
    "provider_group",
    "service",
    "service_description",
    "critical_function",
    "criticality",
    "transaction_share_pct",
    "substitutability_hours",
    "exit_strategy_status",
    "exit_owner",
    "contract_reference",
    "contract_start",
    "contract_expiry",
    "notice_period_days",
    "home_jurisdiction",
    "subprocessor",
    "data_location",
    "data_types",
    "data_classification",
    "service_owner",
    "due_diligence_status",
    "due_diligence_review_date",
    "inherent_risk_score",
    "residual_risk_score",
    "monitoring_status",
    "last_review_date",
    "findings",
    "remediation_owner",
    "remediation_due_date",
    "evidence_references",
    "audit_rights_status",
    "subcontracting_status",
)

FIELD_DEFAULTS: dict[str, Any] = {
    "dependency_id": "",
    "provider_group": "",
    "service_description": "",
    "exit_owner": "",
    "data_types": "",
    "data_classification": "",
    "service_owner": "",
    "due_diligence_status": "not_assessed",
    "due_diligence_review_date": "",
    "inherent_risk_score": "",
    "residual_risk_score": "",
    "monitoring_status": "not_assessed",
    "last_review_date": "",
    "findings": "",
    "remediation_owner": "",
    "remediation_due_date": "",
    "evidence_references": "",
    "audit_rights_status": "not_assessed",
    "subcontracting_status": "not_assessed",
}

def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def normalize_dependency(row: dict[str, Any]) -> dict[str, Any]:
    """Validate one dependency record and return a normalized full-schema row."""
    unknown_fields = set(row) - set(REGISTER_FIELDS)
    if unknown_fields:
        raise ValueError(f"Unknown register fields: {', '.join(sorted(map(str, unknown_fields)))}")
    normalized = {
        field: str(row.get(field, FIELD_DEFAULTS.get(field, "")) or "").strip()
        for field in REGISTER_FIELDS
    }
    if not normalized["dependency_id"]:
        normalized["dependency_id"] = f"DEP-{uuid.uuid4().hex[:12].upper()}"
    for field in ("provider_id", "provider_name", "service", "critical_function"):
        if not normalized[field]:
            raise ValueError(f"{field} is required")
    if normalized["criticality"] not in {"critical", "important", "supporting"}:
        raise ValueError(f"Invalid criticality: {normalized['criticality']}")
    try:
        share = float(normalized["transaction_share_pct"])
        substitution = float(normalized["substitutability_hours"])
        notice_value = float(normalized["notice_period_days"])
    except (TypeError, ValueError) as error:
        raise ValueError("Share, substitutability, and notice period must be numeric") from error
    if not math.isfinite(notice_value) or not notice_value.is_integer():
        raise ValueError("notice_period_days must be a whole number")
    notice_days = int(notice_value)
    if not math.isfinite(share) or not 0 <= share <= 100:
        raise ValueError("transaction_share_pct must be between 0 and 100")
    if not math.isfinite(substitution) or substitution < 0:
        raise ValueError("substitutability_hours must not be negative")
    if notice_days < 0:
        raise ValueError("notice_period_days must not be negative")
    normalized["transaction_share_pct"] = share
    normalized["substitutability_hours"] = substitution
    normalized["notice_period_days"] = notice_days
    for field in ("inherent_risk_score", "residual_risk_score"):
        value = normalized[field]
        if value:
            try:
                score = float(value)
            except ValueError as error:
                raise ValueError(f"{field} must be a number from 1 to 5") from error
            if not 1 <= score <= 5:
                raise ValueError(f"{field} must be between 1 and 5")
            normalized[field] = score
        else:
            normalized[field] = None
    if normalized["exit_strategy_status"] not in {"documented", "untested", "missing"}:
        raise ValueError("exit_strategy_status must be documented, untested, or missing")
    if normalized["due_diligence_status"] not in {
        "not_assessed", "in_progress", "complete", "overdue"
    }:
        raise ValueError("Invalid due_diligence_status")
    if normalized["monitoring_status"] not in {
        "not_assessed", "active", "overdue", "issue_open"
    }:
        raise ValueError("Invalid monitoring_status")
    if normalized["audit_rights_status"] not in {
        "not_assessed", "confirmed", "limited", "missing"
    }:
        raise ValueError("Invalid audit_rights_status")
    if normalized["subcontracting_status"] not in {
        "not_assessed", "identified", "none", "review_required"
    }:
        raise ValueError("Invalid subcontracting_status")
    for field in (
        "contract_start",
        "contract_expiry",
        "due_diligence_review_date",
        "last_review_date",
        "remediation_due_date",
    ):
        value = normalized[field]
        if value:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                raise ValueError(f"{field} must use YYYY-MM-DD format")
            try:
                date.fromisoformat(value)
            except ValueError as error:
                raise ValueError(f"{field} must use YYYY-MM-DD format") from error
    if normalized["contract_start"] and normalized["contract_expiry"]:
        if normalized["contract_start"] > normalized["contract_expiry"]:
            raise ValueError("contract_start must be on or before contract_expiry")
    return normalized


def _create_register_table(connection: sqlite3.Connection) -> None:
    definitions = {
        "dependency_id": "TEXT NOT NULL DEFAULT ''",
        "provider_id": "TEXT NOT NULL",
        "provider_name": "TEXT NOT NULL",
        "provider_group": "TEXT NOT NULL DEFAULT ''",
        "service": "TEXT NOT NULL",
        "service_description": "TEXT NOT NULL DEFAULT ''",
        "critical_function": "TEXT NOT NULL",
        "criticality": "TEXT NOT NULL",
        "transaction_share_pct": "REAL NOT NULL",
        "substitutability_hours": "REAL NOT NULL",
        "exit_strategy_status": "TEXT NOT NULL",
        "exit_owner": "TEXT NOT NULL DEFAULT ''",
        "contract_reference": "TEXT NOT NULL",
        "contract_start": "TEXT NOT NULL",
        "contract_expiry": "TEXT NOT NULL",
        "notice_period_days": "INTEGER NOT NULL",
        "home_jurisdiction": "TEXT NOT NULL",
        "subprocessor": "TEXT NOT NULL",
        "data_location": "TEXT NOT NULL",
        "data_types": "TEXT NOT NULL DEFAULT ''",
        "data_classification": "TEXT NOT NULL DEFAULT ''",
        "service_owner": "TEXT NOT NULL DEFAULT ''",
        "due_diligence_status": "TEXT NOT NULL DEFAULT 'not_assessed'",
        "due_diligence_review_date": "TEXT NOT NULL DEFAULT ''",
        "inherent_risk_score": "REAL",
        "residual_risk_score": "REAL",
        "monitoring_status": "TEXT NOT NULL DEFAULT 'not_assessed'",
        "last_review_date": "TEXT NOT NULL DEFAULT ''",
        "findings": "TEXT NOT NULL DEFAULT ''",
        "remediation_owner": "TEXT NOT NULL DEFAULT ''",
        "remediation_due_date": "TEXT NOT NULL DEFAULT ''",
        "evidence_references": "TEXT NOT NULL DEFAULT ''",
        "audit_rights_status": "TEXT NOT NULL DEFAULT 'not_assessed'",
        "subcontracting_status": "TEXT NOT NULL DEFAULT 'not_assessed'",
    }
    existing = {
        row[1] for row in connection.execute("PRAGMA table_info(dependencies)").fetchall()
    }
    if existing:
        for field, definition in definitions.items():
            if field not in existing:
                connection.execute(f"ALTER TABLE dependencies ADD COLUMN {field} {definition}")
    else:
        fields = ", ".join(f"{field} {definition}" for field, definition in definitions.items())
        connection.execute(f"CREATE TABLE dependencies ({fields})")
    rows = connection.execute(
        "SELECT rowid, dependency_id FROM dependencies WHERE dependency_id IS NULL OR dependency_id = ''"
    ).fetchall()
    for rowid, _dependency_id in rows:
        connection.execute(
            "UPDATE dependencies SET dependency_id = ? WHERE rowid = ?",
            (f"DEP-{uuid.uuid4().hex[:12].upper()}", rowid),
        )
    connection.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS ux_dependencies_id ON dependencies(dependency_id)"
    )
    connection.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS ux_dependencies_business_key "
        "ON dependencies(provider_id, service, critical_function)"
    )
    connection.commit()


def initialize_register(source: Path, database: Path) -> int:
    with source.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        required_fields = {
            "provider_id", "provider_name", "service", "critical_function", "criticality",
            "transaction_share_pct", "substitutability_hours", "exit_strategy_status",
            "contract_reference", "contract_start", "contract_expiry", "notice_period_days",
            "home_jurisdiction", "subprocessor", "data_location",
        }
        if reader.fieldnames is None or not required_fields.issubset(reader.fieldnames):
            raise ValueError(f"Register CSV must contain fields: {', '.join(sorted(required_fields))}")
        rows = [normalize_dependency(row) for row in reader]

    if not rows:
        raise ValueError("Register CSV must contain at least one dependency")

    totals: dict[tuple[str, str], float] = defaultdict(float)
    business_keys: set[tuple[str, str, str]] = set()
    for row in rows:
        key = (row["provider_id"], row["service"], row["critical_function"])
        if key in business_keys:
            raise ValueError(f"Duplicate dependency: {key}")
        business_keys.add(key)
        totals[(row["critical_function"], row["service"])] += row["transaction_share_pct"]

    for (function, service), total in totals.items():
        if abs(total - 100.0) > 0.01:
            raise ValueError(
                f"Transaction shares for {function} / {service} must total 100 (got {total:g})"
            )

    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database)) as connection:
        _create_register_table(connection)
        connection.execute(
            "CREATE TABLE IF NOT EXISTS lab_metadata "
            "(key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
        seeded = connection.execute(
            "SELECT value FROM lab_metadata WHERE key = 'fixture_seeded'"
        ).fetchone()
        current_count = connection.execute(
            "SELECT COUNT(*) FROM dependencies"
        ).fetchone()[0]
        inserted_count = 0
        if seeded is None:
            if current_count == 0:
                connection.executemany(
                    f"INSERT INTO dependencies ({', '.join(REGISTER_FIELDS)}) "
                    f"VALUES ({', '.join('?' for _ in REGISTER_FIELDS)})",
                    [[row[field] for field in REGISTER_FIELDS] for row in rows],
                )
                inserted_count = len(rows)
            connection.execute(
                "INSERT INTO lab_metadata (key, value) VALUES ('fixture_seeded', 'true')"
            )
        connection.commit()
    return inserted_count


def read_dependencies(database: Path) -> list[dict[str, Any]]:
    with closing(sqlite3.connect(database)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT * FROM dependencies ORDER BY provider_id, service, critical_function"
        ).fetchall()
    return [dict(row) for row in rows]


def save_dependency(database: Path, row: dict[str, Any]) -> dict[str, Any]:
    normalized = normalize_dependency(row)
    with closing(sqlite3.connect(database)) as connection:
        _create_register_table(connection)
        fields = ", ".join(REGISTER_FIELDS)
        placeholders = ", ".join("?" for _ in REGISTER_FIELDS)
        connection.execute(
            f"INSERT INTO dependencies ({fields}) VALUES ({placeholders})",
            [normalized[field] for field in REGISTER_FIELDS],
        )
        connection.commit()
    return normalized


def update_dependency(database: Path, dependency_id: str, row: dict[str, Any]) -> dict[str, Any]:
    normalized = normalize_dependency({**row, "dependency_id": dependency_id})
    assignments = ", ".join(f"{field} = ?" for field in REGISTER_FIELDS if field != "dependency_id")
    values = [normalized[field] for field in REGISTER_FIELDS if field != "dependency_id"]
    with closing(sqlite3.connect(database)) as connection:
        cursor = connection.execute(
            f"UPDATE dependencies SET {assignments} WHERE dependency_id = ?",
            [*values, dependency_id],
        )
        if cursor.rowcount == 0:
            raise KeyError(dependency_id)
        connection.commit()
    return normalized


def delete_dependency(database: Path, dependency_id: str) -> None:
    with closing(sqlite3.connect(database)) as connection:
        cursor = connection.execute(
            "DELETE FROM dependencies WHERE dependency_id = ?", (dependency_id,)
        )
        if cursor.rowcount == 0:
            raise KeyError(dependency_id)
        connection.commit()


def import_dependencies(database: Path, rows: list[dict[str, Any]]) -> int:
    normalized_rows = [normalize_dependency(row) for row in rows]
    if not normalized_rows:
        raise ValueError("CSV must contain at least one dependency")
    with closing(sqlite3.connect(database)) as connection:
        _create_register_table(connection)
        connection.execute("BEGIN")
        for row in normalized_rows:
            fields = ", ".join(REGISTER_FIELDS)
            placeholders = ", ".join("?" for _ in REGISTER_FIELDS)
            updates = ", ".join(
                f"{field} = excluded.{field}"
                for field in REGISTER_FIELDS
                if field != "dependency_id"
            )
            connection.execute(
                f"INSERT INTO dependencies ({fields}) VALUES ({placeholders}) "
                "ON CONFLICT(provider_id, service, critical_function) "
                f"DO UPDATE SET {updates}",
                [row[field] for field in REGISTER_FIELDS],
            )
        connection.commit()
    return len(normalized_rows)


def analyze_register(database: Path, tolerances_path: Path) -> list[dict[str, Any]]:
    tolerances = read_json(tolerances_path)
    with closing(sqlite3.connect(database)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT * FROM dependencies ORDER BY critical_function, transaction_share_pct DESC"
        ).fetchall()
    if not rows:
        return []

    grouped: dict[tuple[str, str], list[sqlite3.Row]] = defaultdict(list)
    for row in rows:
        grouped[(row["critical_function"], row["service"])].append(row)

    results = []
    for (function, service), dependencies in sorted(grouped.items()):
        function_tolerance = tolerances.get(function)
        tolerance_hours = (
            function_tolerance.get("hours") if isinstance(function_tolerance, dict) else None
        )
        total_share = sum(row["transaction_share_pct"] for row in dependencies)
        top = dependencies[0]
        shares_balanced = abs(total_share - 100.0) <= 0.01
        hhi = (
            sum(row["transaction_share_pct"] ** 2 for row in dependencies)
            if shares_balanced else None
        )
        max_substitution = max(row["substitutability_hours"] for row in dependencies)
        missing_exit = any(row["exit_strategy_status"].lower() != "documented" for row in dependencies)
        is_critical = any(row["criticality"] == "critical" for row in dependencies)
        flags = []
        if is_critical and top["transaction_share_pct"] >= 80:
            flags.append("single-provider concentration >= 80%")
        if is_critical and tolerance_hours is not None and max_substitution > tolerance_hours:
            flags.append("substitutability time exceeds impact tolerance")
        if tolerance_hours is None:
            flags.append("no draft impact tolerance configured")
        if is_critical and missing_exit:
            flags.append("exit strategy missing or untested")
        if not shares_balanced:
            flags.append("transaction shares do not total 100%")
        results.append(
            {
                "critical_function": function,
                "service": service,
                "provider_count": len({row["provider_id"] for row in dependencies}),
                "top_provider": top["provider_name"],
                "top_provider_share_pct": round(top["transaction_share_pct"], 2),
                "transaction_share_total_pct": round(total_share, 2),
                "share_validation": "balanced" if shares_balanced else "review_required",
                "hhi_0_to_10000": round(hhi, 2) if hhi is not None else None,
                "hhi_validation": "valid" if shares_balanced else "not_calculated_share_mismatch",
                "impact_tolerance_hours": tolerance_hours,
                "max_substitutability_hours": max_substitution,
                "critical_dependency_flag": bool(flags),
                "flags": "; ".join(flags) if flags else "none",
            }
        )
    return results


def classify_incidents(
    cases: list[dict[str, Any]], thresholds: dict[str, Any]
) -> list[dict[str, Any]]:
    required_fields = {
        "incident_id", "critical_function", "impact_tolerance_minutes",
        "duration_minutes", "impacted_clients", "transaction_volume_pct",
        "countries_affected", "financial_impact_eur",
        "data_confidentiality_impact", "data_integrity_impact",
    }
    threshold_fields = {
        "clients", "duration_minutes", "transaction_volume_pct", "countries",
        "financial_impact_eur", "priority_signals_required",
    }
    missing_thresholds = threshold_fields - thresholds.keys()
    if missing_thresholds:
        raise ValueError(f"Missing training thresholds: {', '.join(sorted(missing_thresholds))}")
    try:
        priority_signals_required = int(thresholds["priority_signals_required"])
        if isinstance(thresholds["priority_signals_required"], bool):
            raise ValueError
        if float(thresholds["priority_signals_required"]) != priority_signals_required:
            raise ValueError
    except (TypeError, ValueError) as error:
        raise ValueError("priority_signals_required must be a positive integer") from error
    if not 1 <= priority_signals_required <= 5:
        raise ValueError("priority_signals_required must be an integer from 1 to 5")
    numeric_thresholds: dict[str, float] = {}
    for field in threshold_fields - {"priority_signals_required"}:
        try:
            value = float(thresholds[field])
        except (TypeError, ValueError) as error:
            raise ValueError(f"Training threshold {field} must be numeric") from error
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"Training threshold {field} must be a finite non-negative number")
        numeric_thresholds[field] = value

    results = []
    for case in cases:
        missing = required_fields - case.keys()
        if missing:
            raise ValueError(
                f"Incident {case.get('incident_id', '<unknown>')} is missing: "
                f"{', '.join(sorted(missing))}"
            )
        case = dict(case)
        for field in (
            "impact_tolerance_minutes", "duration_minutes", "impacted_clients",
            "transaction_volume_pct", "countries_affected", "financial_impact_eur",
        ):
            try:
                value = float(case[field])
            except (TypeError, ValueError) as error:
                raise ValueError(f"{case['incident_id']}: {field} must be numeric") from error
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{case['incident_id']}: {field} must be finite and non-negative")
            if field in {"impacted_clients", "countries_affected"} and not value.is_integer():
                raise ValueError(f"{case['incident_id']}: {field} must be a whole number")
            case[field] = int(value) if field in {"impacted_clients", "countries_affected"} else value
        if float(case["impact_tolerance_minutes"]) <= 0:
            raise ValueError(f"{case['incident_id']}: impact_tolerance_minutes must be positive")
        if float(case["transaction_volume_pct"]) > 100:
            raise ValueError(f"{case['incident_id']}: transaction_volume_pct must not exceed 100")
        if not isinstance(case["incident_id"], str) or not case["incident_id"].strip():
            raise ValueError("incident_id must be a non-empty string")
        for field in ("data_confidentiality_impact", "data_integrity_impact"):
            if not isinstance(case[field], bool):
                raise ValueError(f"{case['incident_id']}: invalid {field}")
        if not isinstance(case["critical_function"], str) or not case["critical_function"]:
            raise ValueError(f"{case['incident_id']}: invalid critical_function")
        signals = []
        if case["impacted_clients"] >= numeric_thresholds["clients"]:
            signals.append("client threshold reached")
        if case["duration_minutes"] >= numeric_thresholds["duration_minutes"]:
            signals.append("duration threshold reached")
        if case["transaction_volume_pct"] >= numeric_thresholds["transaction_volume_pct"]:
            signals.append("transaction volume threshold reached")
        if case["countries_affected"] >= numeric_thresholds["countries"]:
            signals.append("geographic spread threshold reached")
        if case["financial_impact_eur"] >= numeric_thresholds["financial_impact_eur"]:
            signals.append("financial impact threshold reached")
        if case["data_confidentiality_impact"] or case["data_integrity_impact"]:
            signals.append("confidentiality or integrity impact reported")
        tolerance_breach = (
            case["critical_function"]
            and case["duration_minutes"] > case["impact_tolerance_minutes"]
        )
        if tolerance_breach:
            signals.append("critical-function impact tolerance breached")
        priority_review = (
            len(signals) >= priority_signals_required
            or case["data_confidentiality_impact"]
            or case["data_integrity_impact"]
            or tolerance_breach
        )
        classification = "training_priority_review" if priority_review else "training_monitor"
        results.append(
            {
                **case,
                "classification": classification,
                "regulatory_classification": "not determined",
                "criteria_signals": signals,
                "human_confirmation_required": True,
                "regulatory_notification_required": (
                    "not determined; apply current DORA criteria and reporting timelines"
                ),
                "notification_template": {
                    "incident_id": case["incident_id"],
                    "initial_detection_time_utc": "[complete]",
                    "affected_services_and_functions": case["critical_function"],
                    "classification_and_reason": classification + ": " + (", ".join(signals) or "no trigger"),
                    "customers_and_geographies_affected": "[complete]",
                    "business_and_data_impact": "[complete]",
                    "containment_and_recovery_actions": "[complete]",
                    "next_update_time_utc": "[complete]",
                    "regulatory_reporting_decision_and_owner": "[complete]",
                },
            }
        )
    return results


def run_failover_demo(tolerance_seconds: float) -> dict[str, Any]:
    class Handler(BaseHTTPRequestHandler):
        node_name = ""

        def do_GET(self) -> None:
            if self.path != "/health":
                self.send_error(404)
                return
            body = json.dumps({"node": self.node_name, "healthy": True}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self) -> None:
            if self.path != "/payment":
                self.send_error(404)
                return
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length))
            body = json.dumps(
                {"node": self.node_name, "accepted": True, "test_id": payload["test_id"]}
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, _format: str, *_args: Any) -> None:
            return

    def start_node(name: str) -> tuple[ThreadingHTTPServer, threading.Thread, str]:
        handler = type(f"{name.title()}Handler", (Handler,), {"node_name": name})
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        return server, thread, f"http://127.0.0.1:{server.server_port}"

    primary, primary_thread, primary_url = start_node("node-a")
    secondary, secondary_thread, secondary_url = start_node("node-b")
    nodes = (("node-a", primary_url), ("node-b", secondary_url))

    probe_timeout_seconds = 0.25

    def healthy(url: str) -> bool:
        try:
            with urlopen(f"{url}/health", timeout=probe_timeout_seconds) as response:
                return response.status == 200
        except (URLError, TimeoutError, OSError):
            return False

    request_attempts: list[dict[str, Any]] = []

    def submit(
        test_id: str, started_at: float, unavailable: set[str] | None = None
    ) -> tuple[dict[str, Any], float]:
        unavailable = unavailable or set()
        for name, url in nodes:
            if name in unavailable:
                request_attempts.append(
                    {
                        "test_id": test_id,
                        "node": name,
                        "outcome": "skipped_after_failure_detection",
                        "elapsed_ms": round((time.perf_counter() - started_at) * 1000, 3),
                    }
                )
                continue
            if healthy(url):
                request = Request(
                    f"{url}/payment",
                    data=json.dumps({"test_id": test_id}).encode(),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(request, timeout=2.0) as response:
                    result = json.loads(response.read())
                    request_attempts.append(
                        {
                            "test_id": test_id,
                            "node": name,
                            "outcome": "accepted" if result.get("accepted") else "rejected",
                            "elapsed_ms": round((time.perf_counter() - started_at) * 1000, 3),
                        }
                    )
                    return result, time.perf_counter()
            request_attempts.append(
                {
                    "test_id": test_id,
                    "node": name,
                    "outcome": "health_check_failed",
                    "elapsed_ms": round((time.perf_counter() - started_at) * 1000, 3),
                }
            )
        raise RuntimeError("No demo node is healthy")

    try:
        initial, _initial_at = submit("SYNTHETIC-001", time.perf_counter())
        failure_started = time.perf_counter()
        primary.shutdown()
        primary.server_close()
        primary_thread.join(timeout=2)
        injection_duration_ms = round((time.perf_counter() - failure_started) * 1000, 3)
        while healthy(primary_url):
            if time.perf_counter() - failure_started > 2.0:
                raise TimeoutError("Primary node failure was not detected within 2 seconds")
            time.sleep(0.01)
        detected_at = time.perf_counter()
        failover_started = time.perf_counter()
        recovered, recovered_at = submit(
            "SYNTHETIC-002", failover_started, unavailable={"node-a"}
        )
        failure_detection_ms = round((detected_at - failure_started) * 1000, 3)
        failover_initiation_ms = round((failover_started - detected_at) * 1000, 3)
        recovery_ms = round((recovered_at - failure_started) * 1000, 3)
        within_tolerance = (
            recovered["node"] == "node-b"
            and recovered.get("accepted") is True
            and recovered.get("test_id") == "SYNTHETIC-002"
            and recovery_ms <= tolerance_seconds * 1000
        )
        return {
            "test": "two-node localhost failover",
            "scope": "synthetic HTTP demo only; not the Hyperswitch application",
            "bind_address": "127.0.0.1",
            "initial_request": initial,
            "failure_injection": {
                "node": "node-a",
                "action": "server shutdown",
                "duration_ms": injection_duration_ms,
            },
            "failure_detection_ms": failure_detection_ms,
            "failover_initiation_delay_ms": failover_initiation_ms,
            "health_probe_timeout_seconds": probe_timeout_seconds,
            "recovery_request": recovered,
            "request_attempts": request_attempts,
            "requests_accepted": sum(
                attempt["outcome"] == "accepted" for attempt in request_attempts
            ),
            "request_outcomes": {
                "initial_request_id_matches": initial.get("test_id") == "SYNTHETIC-001",
                "recovery_request_id_matches": recovered.get("test_id") == "SYNTHETIC-002",
            },
            "recovery_time_ms": recovery_ms,
            "downtime_ms": recovery_ms,
            "rpo": "not measured; demo has no durable or independently replicated state",
            "impact_tolerance_seconds": tolerance_seconds,
            "within_demo_tolerance": within_tolerance,
            "result": "PASS" if within_tolerance else "FAIL",
            "limitations": [
                "in-memory mock nodes; no durable transaction state or measured data loss",
                "no load, duplicate/idempotency test, or real payment processing",
                "demo tolerance is an illustrative test threshold, not an approved MedPay target",
            ],
        }
    finally:
        primary.server_close()
        secondary.shutdown()
        secondary.server_close()
        primary_thread.join(timeout=2)
        secondary_thread.join(timeout=2)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    init_parser = commands.add_parser("init-register", help="load the synthetic CSV into SQLite")
    init_parser.add_argument("--csv", type=Path, required=True)
    init_parser.add_argument("--db", type=Path, required=True)

    analyze_parser = commands.add_parser("analyze-register", help="calculate concentration indicators")
    analyze_parser.add_argument("--db", type=Path, required=True)
    analyze_parser.add_argument("--tolerances", type=Path, required=True)
    analyze_parser.add_argument("--out", type=Path, required=True)

    incident_parser = commands.add_parser("classify-incidents", help="classify synthetic incident cases")
    incident_parser.add_argument("--input", type=Path, required=True)
    incident_parser.add_argument("--thresholds", type=Path, required=True)
    incident_parser.add_argument("--out", type=Path, required=True)

    failover_parser = commands.add_parser("demo-failover", help="run a localhost two-node failover demo")
    failover_parser.add_argument("--tolerance-seconds", type=float, default=5.0)
    failover_parser.add_argument("--out", type=Path, required=True)

    args = parser.parse_args()
    if args.command == "init-register":
        print(json.dumps({"seeded_dependencies": initialize_register(args.csv, args.db)}))
    elif args.command == "analyze-register":
        results = analyze_register(args.db, args.tolerances)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", newline="", encoding="utf-8") as file:
            fields = (
                results[0].keys()
                if results
                else (
                    "critical_function", "service", "provider_count", "top_provider",
                    "top_provider_share_pct", "transaction_share_total_pct",
                    "share_validation", "hhi_0_to_10000", "hhi_validation",
                    "impact_tolerance_hours",
                    "max_substitutability_hours", "critical_dependency_flag", "flags",
                )
            )
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(results)
        print(json.dumps({"functions_analyzed": len(results), "output": str(args.out)}))
    elif args.command == "classify-incidents":
        results = classify_incidents(read_json(args.input), read_json(args.thresholds))
        write_json(args.out, results)
        print(json.dumps({"incidents_classified": len(results), "output": str(args.out)}))
    elif args.command == "demo-failover":
        if args.tolerance_seconds <= 0:
            parser.error("--tolerance-seconds must be positive")
        result = run_failover_demo(args.tolerance_seconds)
        write_json(args.out, result)
        print(json.dumps(result))


if __name__ == "__main__":
    main()
