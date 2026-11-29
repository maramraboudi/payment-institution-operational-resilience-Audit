#!/usr/bin/env python3
"""Local Flask API for the synthetic P4.2 evidence dashboard."""

from __future__ import annotations

import csv
import io
import os
import sqlite3
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd
from flask import Flask, Response, jsonify, request

if __package__:
    from .p4_2_lab import (
        analyze_register,
        classify_incidents,
        delete_dependency,
        import_dependencies,
        initialize_register,
        read_dependencies,
        read_json,
        save_dependency,
        update_dependency,
    )
else:
    from p4_2_lab import (
        analyze_register,
        classify_incidents,
        delete_dependency,
        import_dependencies,
        initialize_register,
        read_dependencies,
        read_json,
        save_dependency,
        update_dependency,
    )


FIXTURE_DIR = Path(__file__).resolve().parent / "data"


def create_app(database_path: Path | None = None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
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

    def dependencies_frame() -> pd.DataFrame:
        return pd.DataFrame.from_records(read_dependencies(database_path))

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
        dependency_count = len(read_dependencies(database_path))
        return jsonify(
            {
                "data_status": "synthetic",
                "dependencies": dependency_count,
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
        frame = dependencies_frame()
        return jsonify(
            {
                "data_status": "synthetic",
                "providers": frame.to_dict(orient="records"),
            }
        )

    @app.get("/api/dependencies")
    def list_dependencies():
        frame = dependencies_frame().fillna("")
        query = request.args.get("q", "").strip()
        function = request.args.get("critical_function", "").strip()
        criticality = request.args.get("criticality", "").strip()
        if query and not frame.empty:
            searchable = frame[
                ["provider_id", "provider_name", "provider_group", "service", "critical_function"]
            ].astype(str)
            matches = searchable.apply(
                lambda column: column.str.contains(query, case=False, regex=False)
            ).any(axis=1)
            frame = frame[matches]
        if function:
            frame = frame[frame["critical_function"] == function]
        if criticality:
            frame = frame[frame["criticality"] == criticality]
        return jsonify({"data_status": "synthetic", "dependencies": frame.to_dict(orient="records")})

    @app.post("/api/dependencies")
    def create_dependency():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "A JSON object is required"}), 400
        try:
            dependency = save_dependency(database_path, payload)
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        except sqlite3.IntegrityError as error:
            return jsonify({"error": f"Dependency conflicts with an existing record: {error}"}), 409
        return jsonify({"data_status": "synthetic", "dependency": dependency}), 201

    @app.put("/api/dependencies/<dependency_id>")
    def edit_dependency(dependency_id: str):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "A JSON object is required"}), 400
        try:
            dependency = update_dependency(database_path, dependency_id, payload)
        except KeyError:
            return jsonify({"error": "Dependency not found"}), 404
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        except sqlite3.IntegrityError as error:
            return jsonify({"error": f"Dependency conflicts with an existing record: {error}"}), 409
        return jsonify({"data_status": "synthetic", "dependency": dependency})

    @app.delete("/api/dependencies/<dependency_id>")
    def remove_dependency(dependency_id: str):
        try:
            delete_dependency(database_path, dependency_id)
        except KeyError:
            return jsonify({"error": "Dependency not found"}), 404
        return jsonify({"data_status": "synthetic", "deleted": dependency_id})

    @app.get("/api/dependencies.csv")
    def export_dependencies():
        frame = dependencies_frame()
        return Response(
            frame.to_csv(index=False),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=synthetic-dependencies.csv"},
        )

    @app.post("/api/register/import.csv")
    def import_register_csv():
        upload = request.files.get("file")
        if upload is None:
            return jsonify({"error": "Upload a CSV in the 'file' field"}), 400
        try:
            content = upload.stream.read().decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(content))
            if not reader.fieldnames:
                raise ValueError("CSV must include a header row")
            rows = list(reader)
            imported = import_dependencies(database_path, rows)
        except UnicodeDecodeError as error:
            return jsonify({"error": f"CSV must be UTF-8 encoded: {error}"}), 400
        except (ValueError, csv.Error) as error:
            return jsonify({"error": str(error)}), 400
        except sqlite3.IntegrityError as error:
            return jsonify({"error": f"CSV conflicts with existing dependency records: {error}"}), 409
        return jsonify({"data_status": "synthetic", "imported": imported}), 200

    @app.get("/api/summary")
    def summary():
        register_data = concentration_frame()
        incident_data = incident_frame()
        critical = (
            register_data[register_data["critical_dependency_flag"]]
            if not register_data.empty else register_data
        )
        classification_counts = (
            incident_data["classification"].value_counts().to_dict()
            if not incident_data.empty else {}
        )
        mean_hhi = (
            register_data["hhi_0_to_10000"].mean()
            if not register_data.empty else None
        )
        return jsonify(
            {
                "data_status": "synthetic",
                "service_groups": int(len(register_data)),
                "critical_groups_flagged": int(len(critical)),
                "incidents": int(len(incident_data)),
                "classification_counts": {
                    str(label): int(count) for label, count in classification_counts.items()
                },
                "mean_hhi_0_to_10000": (
                    round(float(mean_hhi), 2) if pd.notna(mean_hhi) else None
                ),
            }
        )

    @app.errorhandler(404)
    def not_found(_error: Any):
        return jsonify({"error": "Endpoint not found"}), 404

    @app.errorhandler(413)
    def request_too_large(_error: Any):
        return jsonify({"error": "CSV upload exceeds the 2 MB lab limit"}), 413

    return app


app = create_app()


if __name__ == "__main__":
    host = "0.0.0.0" if os.environ.get("P42_CONTAINER") == "1" else "127.0.0.1"
    port = int(os.environ.get("P42_API_PORT", "5000"))
    app.run(host=host, port=port, debug=False)
