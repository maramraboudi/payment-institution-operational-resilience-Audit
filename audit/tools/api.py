#!/usr/bin/env python3
"""Local Flask API for the synthetic P4.2 evidence dashboard."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd
from flask import Flask, Response, jsonify

if __package__:
    from .p4_2_lab import analyze_register, classify_incidents, initialize_register, read_json
else:
    from p4_2_lab import analyze_register, classify_incidents, initialize_register, read_json


FIXTURE_DIR = Path(__file__).resolve().parent / "data"


def create_app(database_path: Path | None = None) -> Flask:
    app = Flask(__name__)
    if database_path is None:
        data_dir = Path(
            os.environ.get(
                "P42_DATA_DIR",
                str(Path(tempfile.gettempdir()) / "p4-2-operational-resilience"),
            )
        )
        data_dir.mkdir(parents=True, exist_ok=True)
        database_path = data_dir / "third-party-register.sqlite"
    initialize_register(FIXTURE_DIR / "third_party_register.csv", database_path)

    def concentration_frame() -> pd.DataFrame:
        records = analyze_register(
            database_path,
            FIXTURE_DIR / "impact_tolerances.json",
        )
        return pd.DataFrame.from_records(records)

    def incident_frame() -> pd.DataFrame:
        cases = read_json(FIXTURE_DIR / "incident_cases.json")
        thresholds = read_json(FIXTURE_DIR / "incident_thresholds.json")
        records = classify_incidents(cases, thresholds)
        frame = pd.DataFrame.from_records(records)
        return frame.sort_values("incident_id", kind="stable").reset_index(drop=True)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "data": "synthetic"})

    @app.get("/api/register")
    def register():
        frame = concentration_frame()
        return jsonify(
            {
                "data_status": "synthetic",
                "dependencies": 8,
                "services": frame.to_dict(orient="records"),
            }
        )

    @app.get("/api/register.csv")
    def register_csv():
        csv_body = concentration_frame().to_csv(index=False)
        return Response(
            csv_body,
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=synthetic-concentration-analysis.csv"},
        )

    @app.get("/api/incidents")
    def incidents():
        frame = incident_frame()
        return jsonify(
            {
                "data_status": "synthetic",
                "thresholds": read_json(FIXTURE_DIR / "incident_thresholds.json"),
                "cases": frame.to_dict(orient="records"),
            }
        )

    @app.get("/api/providers")
    def providers():
        frame = pd.read_csv(FIXTURE_DIR / "third_party_register.csv")
        return jsonify(
            {
                "data_status": "synthetic",
                "providers": frame.to_dict(orient="records"),
            }
        )

    @app.get("/api/summary")
    def summary():
        register_data = concentration_frame()
        incident_data = incident_frame()
        critical = register_data[register_data["critical_dependency_flag"]]
        classification_counts = incident_data["classification"].value_counts().to_dict()
        return jsonify(
            {
                "data_status": "synthetic",
                "service_groups": int(len(register_data)),
                "critical_groups_flagged": int(len(critical)),
                "incidents": int(len(incident_data)),
                "classification_counts": {
                    str(label): int(count) for label, count in classification_counts.items()
                },
                "mean_hhi_0_to_10000": round(
                    float(register_data["hhi_0_to_10000"].mean()), 2
                ),
            }
        )

    @app.errorhandler(404)
    def not_found(_error: Any):
        return jsonify({"error": "Endpoint not found"}), 404

    return app


app = create_app()


if __name__ == "__main__":
    host = "0.0.0.0" if os.environ.get("P42_CONTAINER") == "1" else "127.0.0.1"
    port = int(os.environ.get("P42_API_PORT", "5000"))
    app.run(host=host, port=port, debug=False)
