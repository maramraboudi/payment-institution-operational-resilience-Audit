#!/usr/bin/env python3
"""Reproducible, synthetic-data lab tools for the P4.2 case study."""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import threading
import time
from collections import defaultdict
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen


REGISTER_FIELDS = (
    "provider_id",
    "provider_name",
    "service",
    "critical_function",
    "criticality",
    "transaction_share_pct",
    "substitutability_hours",
    "exit_strategy_status",
    "contract_reference",
    "contract_start",
    "contract_expiry",
    "notice_period_days",
    "home_jurisdiction",
    "subprocessor",
    "data_location",
)


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def initialize_register(source: Path, database: Path) -> int:
    with source.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None or not set(REGISTER_FIELDS).issubset(reader.fieldnames):
            raise ValueError(f"Register CSV must contain fields: {', '.join(REGISTER_FIELDS)}")
        rows = list(reader)

    if not rows:
        raise ValueError("Register CSV must contain at least one dependency")

    totals: dict[tuple[str, str], float] = defaultdict(float)
    for row in rows:
        if row["criticality"] not in {"critical", "important", "supporting"}:
            raise ValueError(f"Invalid criticality for {row['provider_id']}: {row['criticality']}")
        share = float(row["transaction_share_pct"])
        substitution = float(row["substitutability_hours"])
        if not 0 <= share <= 100 or substitution < 0:
            raise ValueError(f"Invalid share or substitutability for {row['provider_id']}")
        totals[(row["critical_function"], row["service"])] += share

    for (function, service), total in totals.items():
        if abs(total - 100.0) > 0.01:
            raise ValueError(
                f"Transaction shares for {function} / {service} must total 100 (got {total:g})"
            )

    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database)) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS dependencies (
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
        connection.execute("DELETE FROM dependencies")
        connection.executemany(
            f"INSERT INTO dependencies ({', '.join(REGISTER_FIELDS)}) "
            f"VALUES ({', '.join('?' for _ in REGISTER_FIELDS)})",
            [[row[field].strip() for field in REGISTER_FIELDS] for row in rows],
        )
        connection.commit()
    return len(rows)


def analyze_register(database: Path, tolerances_path: Path) -> list[dict[str, Any]]:
    tolerances = read_json(tolerances_path)
    with closing(sqlite3.connect(database)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT * FROM dependencies ORDER BY critical_function, transaction_share_pct DESC"
        ).fetchall()
    if not rows:
        raise ValueError("Register database is empty; run init-register first")

    grouped: dict[tuple[str, str], list[sqlite3.Row]] = defaultdict(list)
    for row in rows:
        grouped[(row["critical_function"], row["service"])].append(row)

    results = []
    for (function, service), dependencies in sorted(grouped.items()):
        function_tolerance = tolerances.get(function)
        if function_tolerance is None:
            raise ValueError(f"No impact tolerance defined for {function}")
        total_share = sum(row["transaction_share_pct"] for row in dependencies)
        if abs(total_share - 100.0) > 0.01:
            raise ValueError(f"Transaction shares for {function} must total 100")
        top = dependencies[0]
        hhi = sum(row["transaction_share_pct"] ** 2 for row in dependencies)
        max_substitution = max(row["substitutability_hours"] for row in dependencies)
        missing_exit = any(row["exit_strategy_status"].lower() != "documented" for row in dependencies)
        is_critical = any(row["criticality"] == "critical" for row in dependencies)
        flags = []
        if is_critical and top["transaction_share_pct"] >= 80:
            flags.append("single-provider concentration >= 80%")
        if is_critical and max_substitution > function_tolerance["hours"]:
            flags.append("substitutability time exceeds impact tolerance")
        if is_critical and missing_exit:
            flags.append("exit strategy missing or untested")
        results.append(
            {
                "critical_function": function,
                "service": service,
                "provider_count": len({row["provider_id"] for row in dependencies}),
                "top_provider": top["provider_name"],
                "top_provider_share_pct": round(top["transaction_share_pct"], 2),
                "hhi_0_to_10000": round(hhi, 2),
                "impact_tolerance_hours": function_tolerance["hours"],
                "max_substitutability_hours": max_substitution,
                "critical_dependency_flag": bool(flags),
                "flags": "; ".join(flags) if flags else "none",
            }
        )
    return results


def classify_incidents(cases: list[dict[str, Any]], thresholds: dict[str, Any]) -> list[dict[str, Any]]:
    results = []
    for case in cases:
        signals = []
        if case["impacted_clients"] >= thresholds["clients"]:
            signals.append("client threshold reached")
        if case["duration_minutes"] >= thresholds["duration_minutes"]:
            signals.append("duration threshold reached")
        if case["transaction_volume_pct"] >= thresholds["transaction_volume_pct"]:
            signals.append("transaction volume threshold reached")
        if case["countries_affected"] >= thresholds["countries"]:
            signals.append("geographic spread threshold reached")
        if case["financial_impact_eur"] >= thresholds["financial_impact_eur"]:
            signals.append("financial impact threshold reached")
        if case["data_confidentiality_impact"] or case["data_integrity_impact"]:
            signals.append("confidentiality or integrity impact reported")
        tolerance_breach = (
            case["critical_function"]
            and case["duration_minutes"] > case["impact_tolerance_minutes"]
        )
        potentially_major = (
            len(signals) >= thresholds["major_signals_required"]
            or case["data_confidentiality_impact"]
            or case["data_integrity_impact"]
            or tolerance_breach
        )
        if tolerance_breach:
            signals.append("critical-function impact tolerance breached")
        classification = "potentially_major" if potentially_major else "non_major_monitor"
        results.append(
            {
                **case,
                "classification": classification,
                "criteria_signals": signals,
                "human_confirmation_required": True,
                "regulatory_notification_required": "to be confirmed by incident owner",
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

    def healthy(url: str) -> bool:
        try:
            with urlopen(f"{url}/health", timeout=2.0) as response:
                return response.status == 200
        except (URLError, TimeoutError, OSError):
            return False

    def submit(test_id: str) -> dict[str, Any]:
        for name, url in nodes:
            if healthy(url):
                request = Request(
                    f"{url}/payment",
                    data=json.dumps({"test_id": test_id}).encode(),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(request, timeout=2.0) as response:
                    return json.loads(response.read())
        raise RuntimeError("No demo node is healthy")

    try:
        initial = submit("SYNTHETIC-001")
        failure_started = time.perf_counter()
        primary.shutdown()
        primary.server_close()
        primary_thread.join(timeout=2)
        recovered = submit("SYNTHETIC-002")
        recovery_ms = round((time.perf_counter() - failure_started) * 1000, 3)
        within_tolerance = (
            recovered["node"] == "node-b" and recovery_ms <= tolerance_seconds * 1000
        )
        return {
            "test": "two-node localhost failover",
            "scope": "synthetic HTTP demo only; not the Hyperswitch application",
            "bind_address": "127.0.0.1",
            "initial_request": initial,
            "injected_failure": "node-a stopped",
            "recovery_request": recovered,
            "recovery_time_ms": recovery_ms,
            "impact_tolerance_seconds": tolerance_seconds,
            "within_demo_tolerance": within_tolerance,
            "result": "PASS" if within_tolerance else "FAIL",
            "limitations": [
                "in-memory mock nodes; no durable transaction state",
                "no load, persistence, duplicate submission, or real payment processing",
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
        print(json.dumps({"loaded_dependencies": initialize_register(args.csv, args.db)}))
    elif args.command == "analyze-register":
        results = analyze_register(args.db, args.tolerances)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=results[0].keys())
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
