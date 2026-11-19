---
version: 1
slug: "audit-tools-streamlit-app-py"
primary_target: "audit/tools/streamlit_app.py"
related_targets: ["audit/tools/api.py","audit/tools/docker-compose.yml"]
---

Scope and mode: Local Streamlit operational dashboard; Operate.

Audience and job: The P4.2 project analyst inspects the fictitious MedPay dependency register, concentration flags, tolerance comparison, and incident classifications while assembling the academic evidence pack. A lecturer may review results.

Task and proof: Use the synthetic supplier records and threshold cases to filter service/function, inspect provider concentration and substitutability, review incident criteria and notification-template fields, and export a synthetic concentration CSV. Flask serves JSON; pandas prepares analysis; Streamlit is read-only.

Chosen direction: An annotated reference sheet with two aligned evidence columns (supplier dependencies and incident classification), a compact center key/filter rail, restrained unbleached background, iron-black text, vermilion signal, and fine rules. This structure was chosen for quick comparison of two linked evidence sets.

Constraints: No real data, uploads, edits, payment integrations, supplier calls, regulatory filings, or external runtime calls. Explicitly label thresholds as illustrative; human confirmation remains required for any regulatory decision. Docker publishes only the dashboard on loopback and uses an internal service network.

Unresolved: Team review of actual MedPay thresholds, legal scope, and any accessibility requirement beyond keyboard usability and readable contrast.
