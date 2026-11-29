# P4.2 requirement-to-evidence traceability

**Purpose:** make project status and report evidence easy to verify without implying institutional compliance.

## Traceability boundary

The named source document, `TDR_P4.2_Operational_resilience_payment_institution.doc`, is not present in this checkout. A repository search found no matching TDR file; only the generated academic DOCX and PDF are present. This matrix therefore traces the deliverable pack and user-requested work visible in the repository. It is not a clause-by-clause verification of the missing TDR. Add the source document and perform that final comparison before claiming exact specification conformity.

All names, data, risk scores, contract references, thresholds, and test outputs in the technical lab are synthetic. “Complete” below means that the repository artifact exists and can be reproduced, not that MedPay is compliant or that an external/manual activity was performed.

## Completion matrix

| Requirement / deliverable | Status | Repository evidence | Verification and remaining boundary |
|---|---|---|---|
| D1 — Identify critical/important functions, dependencies, and draft impact tolerances | Complete as an academic proposal | `main-report.md` §§3, 8; `impact_tolerances.json`; `third_party_register.csv` | Values are proposals for the fictional case; board/service-owner approval and institution-specific BIA remain manual. |
| D2 — Assess DORA pillars and map reusable ISO controls | Complete as an evidence-aware draft | `main-report.md` §4; `assumptions-log.csv` | No institution evidence, licensed standard text, legal opinion, or compliance attestation was supplied. |
| D3 — Define ICT third-party lifecycle, monitoring, contract and exit controls | Complete as a design template | `operations/ict-third-party-lifecycle.md`; `main-report.md` §5 | Real contracts, provider evidence, approvals, and transition exercises are unavailable. |
| Third-party dependency register with lifecycle/risk metadata | Implemented for the synthetic case | `audit/tools/data/third_party_register.csv`; `audit/tools/p4_2_lab.py`; `audit/tools/api.py`; `audit/tools/streamlit_app.py` | CRUD, search/filter, CSV import/export, persistence, validation, and share-balance flags are implemented. The schema is not the official DORA register-of-information template and is not complete for regulatory submission. |
| Concentration and substitutability screening | Implemented for the synthetic case | `evidence/concentration-analysis.csv`; `audit/tools/p4_2_lab.py` | HHI and project flags are screening indicators, not prescribed DORA thresholds. Shared infrastructure, ownership and fourth-party correlations need separate analysis. |
| DORA incident criteria and notification workflow | Human-gated training screen implemented; legal classification is intentionally not automated | `audit/tools/data/incident_thresholds.json`; `incident_cases.json`; `evidence/incident-classifications.json`; `operations/incident-notification-template.md` | Outputs are `training_priority_review` or `training_monitor`; neither is a DORA major/non-major determination. Apply Regulation (EU) 2022/2554, Delegated Regulation (EU) 2024/1772, current reporting timelines and authority instructions manually. |
| Technical resilience exercise with measurements | Synthetic localhost failover measurement implemented | `audit/tools/p4_2_lab.py`; `evidence/two-node-failover.json`; `lab-log.md` | Failure detection, failover initiation, recovery request and request outcomes are recorded. RPO/data loss are not measured: the mock has no durable or independently replicated state. |
| D4 — Governance, roles, and 12-month roadmap | Complete as an academic proposal | `main-report.md` §6; `roadmap.csv`; `roadmap-gantt.svg` | Named accountable owners, approved dates, funding, and governance decisions remain for the fictional institution/team. |
| D5 — Board briefing | Complete as a draft | `board-briefing.md`; `board-briefing.pptx` | Team review, presenter assignment, rehearsal, and final approval remain manual. |
| Technical deliverable — Pandas, Flask, Streamlit and Docker | Implemented for the local synthetic lab | `audit/tools/api.py`; `streamlit_app.py`; `docker-compose.yml`; `Dockerfile` | Compose publishes only the dashboard on loopback and keeps API traffic on an internal network. Image builds require package/registry access. No external/production integration is used. |
| Academic report, LaTeX source, DOCX/PDF and figures | Generated from the report source | `main-report.md`; `P4.2-academic-report.tex`; `P4.2-academic-report.docx`; `P4.2-final-report-draft.pdf`; `figures/` | Regenerate after edits. Refresh Word contents fields; XeLaTeX compilation and final academic review are separate manual gates. |
| Report-writing and evidence traceability | Documented | `REPORT_WRITING_GUIDE.md`; `EVIDENCE_INDEX.md`; this matrix | Supplement with the original TDR and any approved MedPay evidence when available. |
| External testing, supplier contact, regulator notification, real-data processing, or submission | Not performed / not authorized | `README.md` manual completion gates; `main-report.md` §8 | Requires explicit institutional approvals and access. No manual or external activity was performed as part of this repository work. |

## Reproduction

From the repository root, initialize the synthetic register, produce the analysis/classification/failover outputs, run the tests, validate Compose configuration, and rebuild the report assets:

```powershell
python audit\tools\p4_2_lab.py init-register --csv audit\tools\data\third_party_register.csv --db deliverables\P4.2\evidence\third-party-register.sqlite
python audit\tools\p4_2_lab.py analyze-register --db deliverables\P4.2\evidence\third-party-register.sqlite --tolerances audit\tools\data\impact_tolerances.json --out deliverables\P4.2\evidence\concentration-analysis.csv
python audit\tools\p4_2_lab.py classify-incidents --input audit\tools\data\incident_cases.json --thresholds audit\tools\data\incident_thresholds.json --out deliverables\P4.2\evidence\incident-classifications.json
python audit\tools\p4_2_lab.py demo-failover --tolerance-seconds 5 --out deliverables\P4.2\evidence\two-node-failover.json
python -m unittest discover -s audit\tests -v
docker compose -f audit\tools\docker-compose.yml config --quiet
python audit\tools\build_report_pdf.py
python audit\tools\build_board_briefing.py
python audit\tools\build_academic_report.py
```

Official legal sources and their scope are listed in `main-report.md` §9. The 2024/1772 DORA incident-classification RTS informs the manual legal review; the lab thresholds are project assumptions and are not represented as a reproduction of that RTS.
