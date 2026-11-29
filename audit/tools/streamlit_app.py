#!/usr/bin/env python3
"""Local Streamlit workspace for the fictional P4.2 evidence fixtures."""

from __future__ import annotations

import os

import pandas as pd
import requests
import streamlit as st

API_BASE = os.environ.get("P42_API_URL", "http://127.0.0.1:5000").rstrip("/")

st.set_page_config(
    page_title="P4.2 | Resilience evidence desk",
    page_icon="R",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <!--
    THESIS: An annotated evidence sheet joins supplier concentration and incident classification without the generic KPI-card dashboard.
    OWN-WORLD: Unbleached paper, iron-black type, and rubric vermilion; paired short-measure workspaces, one keyed center rail, square controls, and hairline rules.
    STORY: The analyst can trace a flagged dependency, compare it with its impact tolerance, and inspect an incident's rationale without mistaking synthetic data for operational evidence.
    FIRST VIEWPORT: A plain title and synthetic-data notice sit above two aligned evidence columns; a narrow filter rail divides them, with threshold notes at the outer edges.
    FORM: Grounded structure 5; annotated reference sheet; the assigned task is parallel inspection of two evidence sets, not a catalog or monitoring map.
    -->
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <style>
    :root {
        --paper: #f3f1ec;
        --ink: #1b1b19;
        --muted: #4b4b46;
        --rule: #c9c7c1;
        --accent: #a72c20;
        --focus: #144f65;
    }
    .stApp { background: var(--paper); color: var(--ink); }
    .main .block-container {
        max-width: 1500px;
        padding: 2rem clamp(1rem, 3.5vw, 3.5rem) 4rem;
    }
    h1, h2, h3, p, label, [data-testid="stMarkdownContainer"] {
        color: var(--ink);
    }
    h1 {
        font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
        letter-spacing: -0.035em;
        font-weight: 500;
    }
    h2, h3 {
        font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
        letter-spacing: -0.02em;
        font-weight: 600;
    }
    .desk-meta {
        display: flex;
        align-items: center;
        gap: .75rem;
        padding: .8rem 0 1.15rem;
        border-top: 1px solid var(--rule);
        border-bottom: 1px solid var(--rule);
        color: var(--muted);
        font: 600 .72rem/1.35 system-ui, -apple-system, "Segoe UI", sans-serif;
        letter-spacing: .075em;
        text-transform: uppercase;
    }
    .desk-meta .seal {
        color: var(--accent);
        border: 1px solid var(--accent);
        padding: .24rem .45rem;
        letter-spacing: .09em;
    }
    .section-note {
        color: var(--muted);
        font: .85rem/1.45 system-ui, -apple-system, "Segoe UI", sans-serif;
        max-width: 68ch;
    }
    .main div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(3) {
        border-left: 1px solid var(--rule);
        border-right: 1px solid var(--rule);
        padding: .25rem .55rem;
        min-height: 34rem;
    }
    .rail-label {
        font: 700 .64rem/1.4 system-ui, -apple-system, "Segoe UI", sans-serif;
        color: var(--accent);
        letter-spacing: .12em;
        text-transform: uppercase;
        margin: .55rem 0 .4rem;
    }
    .margin-note {
        font: .7rem/1.5 system-ui, -apple-system, "Segoe UI", sans-serif;
        color: var(--muted);
        writing-mode: vertical-rl;
        max-height: 25rem;
        letter-spacing: .035em;
    }
    div[data-testid="stDataFrame"] { border-top: 1px solid var(--rule); }
    div[data-testid="stDownloadButton"] button {
        border-radius: 0;
        border: 1px solid var(--ink);
        background: transparent;
        color: var(--ink);
        font: 600 .78rem system-ui, -apple-system, "Segoe UI", sans-serif;
    }
    div[data-testid="stDownloadButton"] button:hover {
        border-color: var(--accent);
        color: var(--accent);
    }
    button:focus-visible, input:focus-visible, [role="radio"]:focus-visible {
        outline: 3px solid var(--focus) !important;
        outline-offset: 3px !important;
    }
    @media (max-width: 760px) {
        .main .block-container { padding: 1.1rem 1rem 3rem; }
        .main div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(3) {
            min-height: 0;
            border: 0;
            border-top: 1px solid var(--rule);
            border-bottom: 1px solid var(--rule);
            margin: .75rem 0;
            padding: .6rem 0;
        }
        .margin-note { writing-mode: horizontal-tb; max-height: none; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Resilience evidence desk")
st.markdown(
    """
    <div class="desk-meta">
      <span class="seal">Synthetic case</span>
      <span>MedPay / P4.2</span>
      <span>Local evidence / synthetic records</span>
    </div>
    """,
    unsafe_allow_html=True,
)
st.write("")
st.caption(
    "Illustrative supplier records, thresholds, and incident scenarios only. "
    "Not live MedPay, Hyperswitch, or regulatory evidence."
)


def get_json(path: str) -> dict:
    response = requests.get(f"{API_BASE}{path}", timeout=3)
    response.raise_for_status()
    payload = response.json()
    if payload.get("data_status", "synthetic") != "synthetic":
        raise ValueError(f"{path} returned data without the synthetic-data marker")
    return payload


try:
    register_payload = get_json("/api/register")
    incident_payload = get_json("/api/incidents")
    provider_payload = get_json("/api/providers")
    summary_payload = get_json("/api/summary")
    csv_response = requests.get(f"{API_BASE}/api/register.csv", timeout=3)
    csv_response.raise_for_status()
except (requests.RequestException, ValueError) as error:
    st.error(f"Cannot load the local lab API: {error}")
    st.code(
        "Start the API in a second terminal:\n"
        "python audit\\tools\\api.py\n\n"
        "Or start both Docker services:\n"
        "docker compose -f audit\\tools\\docker-compose.yml up --build"
    )
    st.stop()

register = pd.DataFrame(register_payload["services"])
incidents = pd.DataFrame(incident_payload["cases"])
thresholds = incident_payload["thresholds"]

margin_left, supplier_column, rail_column, incident_column, margin_right = st.columns(
    [0.35, 5.2, 1.35, 5.2, 0.35],
    vertical_alignment="top",
)

with margin_left:
    st.markdown('<div class="margin-note">EVIDENCE / FIXTURE SET A</div>', unsafe_allow_html=True)

with supplier_column:
    st.header("Supplier dependencies")
    st.markdown(
        '<p class="section-note">Concentration and substitutability by supported service.</p>',
        unsafe_allow_html=True,
    )
    flagged_only = st.checkbox("Show flagged services only", value=False)
    suppliers = register.copy()
    if flagged_only and not suppliers.empty:
        suppliers = suppliers[suppliers["critical_dependency_flag"]]
    supplier_columns = [
        "critical_function",
        "service",
        "top_provider",
        "top_provider_share_pct",
        "hhi_0_to_10000",
        "max_substitutability_hours",
        "critical_dependency_flag",
    ]
    if suppliers.empty:
        st.info("No dependency analysis is available yet. Add or import a synthetic record below.")
    else:
        st.dataframe(
            suppliers[supplier_columns],
            hide_index=True,
            use_container_width=True,
            height=330,
            column_config={
                "critical_function": st.column_config.TextColumn("Function"),
                "top_provider": st.column_config.TextColumn("Largest provider"),
                "top_provider_share_pct": st.column_config.NumberColumn(
                    "Share (%)", format="%.1f"
                ),
                "hhi_0_to_10000": st.column_config.NumberColumn("HHI", format="%.0f"),
                "max_substitutability_hours": st.column_config.NumberColumn(
                    "Switch time (h)", format="%.1f"
                ),
                "critical_dependency_flag": st.column_config.CheckboxColumn(
                    "Flagged", disabled=True
                ),
            },
        )
    st.caption(
        f"{summary_payload['critical_groups_flagged']} of "
        f"{summary_payload['service_groups']} synthetic service groups flagged by lab rules."
    )
    if not suppliers.empty and suppliers["hhi_0_to_10000"].notna().any():
        st.bar_chart(
            suppliers.set_index("service")[["hhi_0_to_10000"]],
            height=190,
            color="#a72c20",
        )
    elif not suppliers.empty:
        st.info("HHI is not calculated while a service group's transaction shares are unbalanced.")
    st.download_button(
        "Download concentration analysis",
        data=csv_response.content,
        file_name="synthetic-concentration-analysis.csv",
        mime="text/csv",
    )
    with st.expander("Provider and contract register"):
        st.caption("Register fields are synthetic; contract references are fictional.")
        st.dataframe(
            pd.DataFrame(provider_payload["providers"]),
            hide_index=True,
            use_container_width=True,
        )

with rail_column:
    st.markdown('<div class="rail-label">Index / keys</div>', unsafe_allow_html=True)
    function_options = ["All functions"]
    if not register.empty:
        function_options.extend(sorted(register["critical_function"].unique()))
    selected_function = st.selectbox("Function", function_options, label_visibility="visible")
    if selected_function != "All functions" and not register.empty:
        register = register[register["critical_function"] == selected_function]
        incidents = incidents[incidents["critical_function"] == selected_function]
    st.markdown('<div class="rail-label">Working limits</div>', unsafe_allow_html=True)
    st.caption("Draft thresholds")
    st.write(f"Clients: {thresholds['clients']:,}")
    st.write(f"Duration: {thresholds['duration_minutes']} min")
    st.write(f"Volume: {thresholds['transaction_volume_pct']}%")
    st.write(f"Countries: {thresholds['countries']}")
    st.write(f"Financial: EUR {thresholds['financial_impact_eur']:,}")
    st.markdown('<div class="rail-label">Readout</div>', unsafe_allow_html=True)
    st.write(f"{summary_payload['incidents']} incident cases")
    mean_hhi = summary_payload["mean_hhi_0_to_10000"]
    st.write(f"{mean_hhi:.0f} mean HHI" if mean_hhi is not None else "No HHI data")

with incident_column:
    st.header("Incident training triage")
    st.markdown(
        '<p class="section-note">Rule-based triage examples with a human decision gate.</p>',
        unsafe_allow_html=True,
    )
    incident_columns = [
        "incident_id",
        "critical_function",
        "classification",
        "criteria_signals",
    ]
    st.dataframe(
        incidents[incident_columns],
        hide_index=True,
        use_container_width=True,
        height=330,
        column_config={
            "incident_id": st.column_config.TextColumn("Case"),
            "critical_function": st.column_config.TextColumn("Function"),
            "classification": st.column_config.TextColumn("Lab result"),
            "criteria_signals": st.column_config.TextColumn("Criteria / reason"),
        },
    )
    if not incidents.empty:
        incident_id = st.selectbox("Inspect a synthetic case", incidents["incident_id"])
        incident = incidents[incidents["incident_id"] == incident_id].iloc[0].to_dict()
        st.write(
            f"Human confirmation required: **{incident['human_confirmation_required']}**. "
            f"Regulatory decision: **{incident['regulatory_notification_required']}**."
        )
        with st.expander("Classification rationale and notification template", expanded=True):
            st.write(", ".join(incident["criteria_signals"]) or "No synthetic trigger reached.")
            st.json(incident["notification_template"], expanded=False)
    st.warning(
        "The training rules do not make a DORA reporting decision. "
        "Compliance or the incident owner must apply current requirements."
    )

with margin_right:
    st.markdown('<div class="margin-note">EVIDENCE / FIXTURE SET B</div>', unsafe_allow_html=True)

st.divider()
st.header("Synthetic register management")
st.markdown(
    "Add, edit, remove, search, or import/export **synthetic** provider-service records. "
    "Changes persist in the local SQLite lab database and are not real supplier evidence."
)


def dependency_form(
    form_key: str, submit_label: str, record: dict | None = None
) -> tuple[bool, dict]:
    record = record or {}
    fields = (
        "provider_id", "provider_name", "provider_group", "service",
        "service_description", "critical_function", "criticality",
        "transaction_share_pct", "substitutability_hours", "exit_strategy_status",
        "exit_owner", "contract_reference", "contract_start", "contract_expiry",
        "notice_period_days", "home_jurisdiction", "subprocessor", "data_location",
        "data_types", "data_classification", "service_owner", "due_diligence_status",
        "due_diligence_review_date", "inherent_risk_score", "residual_risk_score",
        "monitoring_status", "last_review_date", "findings", "remediation_owner",
        "remediation_due_date", "evidence_references", "audit_rights_status",
        "subcontracting_status",
    )
    choices = {
        "criticality": ["critical", "important", "supporting"],
        "exit_strategy_status": ["documented", "untested", "missing"],
        "due_diligence_status": ["not_assessed", "in_progress", "complete", "overdue"],
        "monitoring_status": ["not_assessed", "active", "overdue", "issue_open"],
        "audit_rights_status": ["not_assessed", "confirmed", "limited", "missing"],
        "subcontracting_status": ["not_assessed", "identified", "none", "review_required"],
    }
    numeric = {"transaction_share_pct", "substitutability_hours", "notice_period_days"}
    optional_numeric = {"inherent_risk_score", "residual_risk_score"}
    values = {}
    with st.form(form_key):
        columns = st.columns(3)
        for index, field in enumerate(fields):
            with columns[index % 3]:
                label = field.replace("_", " ").title()
                current = record.get(field, "")
                if field in choices:
                    options = choices[field]
                    default = current if current in options else options[0]
                    values[field] = st.selectbox(
                        label, options, index=options.index(default), key=f"{form_key}-{field}"
                    )
                elif field in numeric:
                    try:
                        default_number = float(current) if current not in (None, "") else 0.0
                    except (TypeError, ValueError):
                        default_number = 0.0
                    values[field] = st.number_input(
                        label, min_value=0.0, value=default_number,
                        step=1.0, key=f"{form_key}-{field}"
                    )
                elif field in optional_numeric:
                    values[field] = st.text_input(
                        f"{label} (optional)", value=str(current or ""),
                        key=f"{form_key}-{field}"
                    )
                else:
                    values[field] = st.text_input(
                        label, value=str(current or ""), key=f"{form_key}-{field}"
                    )
        submitted = st.form_submit_button(submit_label, type="primary")
    return submitted, values


management_search, management_filter, _ = st.columns([3, 2, 1])
search_text = management_search.text_input("Search providers and services")
criticalities = ["All", "critical", "important", "supporting"]
selected_criticality = management_filter.selectbox("Criticality filter", criticalities)
query_params = {}
if search_text:
    query_params["q"] = search_text
if selected_criticality != "All":
    query_params["criticality"] = selected_criticality
try:
    dependencies_response = requests.get(
        f"{API_BASE}/api/dependencies", params=query_params, timeout=5
    )
    dependencies_response.raise_for_status()
    dependency_records = dependencies_response.json()["dependencies"]
    download_response = requests.get(f"{API_BASE}/api/dependencies.csv", timeout=5)
    download_response.raise_for_status()
except (requests.RequestException, ValueError, KeyError) as error:
    st.error(f"Cannot load the local dependency register: {error}")
    st.stop()

st.dataframe(pd.DataFrame(dependency_records), hide_index=True, use_container_width=True)
st.download_button(
    "Export full register CSV",
    data=download_response.content,
    file_name="synthetic-dependencies.csv",
    mime="text/csv",
)

create_tab, edit_tab, delete_tab, import_tab = st.tabs(
    ["Add dependency", "Edit dependency", "Delete dependency", "Import CSV"]
)
with create_tab:
    submitted, new_record = dependency_form("new-dependency", "Add dependency")
    if submitted:
        try:
            response = requests.post(
                f"{API_BASE}/api/dependencies", json=new_record, timeout=5
            )
            if response.status_code == 201:
                st.success("Synthetic dependency added.")
                st.rerun()
            st.error(response.json().get("error", response.text))
        except (requests.RequestException, ValueError) as error:
            st.error(f"Could not add dependency: {error}")

with edit_tab:
    if not dependency_records:
        st.info("No records match the current search/filter.")
    else:
        record_by_id = {item["dependency_id"]: item for item in dependency_records}
        selected_id = st.selectbox("Dependency to edit", list(record_by_id))
        selected_record = record_by_id[selected_id]
        submitted, updated_record = dependency_form(
            f"edit-dependency-{selected_id}", "Save changes", selected_record
        )
        if submitted:
            try:
                response = requests.put(
                    f"{API_BASE}/api/dependencies/{selected_id}",
                    json=updated_record,
                    timeout=5,
                )
                if response.ok:
                    st.success("Synthetic dependency updated.")
                    st.rerun()
                st.error(response.json().get("error", response.text))
            except (requests.RequestException, ValueError) as error:
                st.error(f"Could not update dependency: {error}")

with delete_tab:
    if not dependency_records:
        st.info("No records match the current search/filter.")
    else:
        delete_id = st.selectbox(
            "Dependency to remove",
            [item["dependency_id"] for item in dependency_records],
            key="delete-dependency-id",
        )
        confirm_delete = st.checkbox(
            f"Confirm deletion of {delete_id}", key="confirm-dependency-delete"
        )
        if st.button("Delete synthetic dependency", disabled=not confirm_delete):
            try:
                response = requests.delete(
                    f"{API_BASE}/api/dependencies/{delete_id}", timeout=5
                )
                if response.ok:
                    st.success("Synthetic dependency removed.")
                    st.rerun()
                st.error(response.json().get("error", response.text))
            except (requests.RequestException, ValueError) as error:
                st.error(f"Could not delete dependency: {error}")

with import_tab:
    st.caption("CSV imports merge by provider ID, service, and supported function.")
    uploaded_csv = st.file_uploader(
        "Choose a UTF-8 CSV file (maximum 2 MB)", type=["csv"], key="register-csv-upload"
    )
    if uploaded_csv is not None and st.button("Import synthetic CSV"):
        try:
            response = requests.post(
                f"{API_BASE}/api/register/import.csv",
                files={"file": (uploaded_csv.name, uploaded_csv.getvalue(), "text/csv")},
                timeout=10,
            )
            if response.ok:
                st.success(f"Imported {response.json()['imported']} dependency row(s).")
                st.rerun()
            st.error(response.json().get("error", response.text))
        except (requests.RequestException, ValueError, KeyError) as error:
            st.error(f"Could not import CSV: {error}")

st.divider()
st.caption(
    "Concentration triggers and incident thresholds are project assumptions, not DORA-prescribed "
    "scoring limits. The incident rules are training triage, not a regulatory classification. "
    "A mock classification or failover result is not operational proof."
)
