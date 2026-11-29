# P4.2 evidence index

This index separates source material, analysis documents, synthetic evidence and manual completion gates. It is the shortest route for later report writing and audit trail review.

The requirement status, mapped artifacts and explicit scope gaps are summarized in [DELIVERABLE_TRACEABILITY.md](DELIVERABLE_TRACEABILITY.md). The named source TDR was not found in the repository checkout, so that matrix is deliverable-level rather than line-by-line specification verification.

## Primary report sources

| Artifact | Purpose | Report use |
|---|---|---|
| `main-report.md` | Editable final report source | Executive summary, D1-D4, technical lab, limitations and references |
| `DELIVERABLE_TRACEABILITY.md` | Requirement-to-artifact completion matrix | Completion status, evidence locations, and manual/technical boundaries |
| `P4.2-academic-report.docx` | Formatted academic report | Editable Word document; update the TOC field after opening |
| `P4.2-academic-report.tex` | Full LaTeX report source/template | XeLaTeX source; compile twice to populate contents and figure/table lists |
| `figures/` | Cropped cover logos and generated report figures | Reproducible visual assets, including the supplied cover reference |
| `P4.2-final-report-draft.pdf` | Generated paginated PDF draft | Distribution/layout review; regenerate after Markdown changes |
| `board-briefing.md` | Board briefing narrative | Board narrative and decision framing |
| `board-briefing.pptx` | Generated 11-slide PowerPoint draft | Presentation rehearsal and visual review |
| `roadmap.csv` | Action-level roadmap | Owners, outputs, dependencies and acceptance criteria |
| `roadmap-gantt.svg` | Relative 12-month timeline | Figure for the roadmap section |
| `assumptions-log.csv` | Assumption register | Traceability and review status for each working assumption |

## Procedures and operational templates

| Artifact | Purpose | Report use |
|---|---|---|
| `operations/ict-third-party-lifecycle.md` | Supplier lifecycle and control activities | D3 lifecycle, due diligence and monitoring |
| `operations/incident-notification-template.md` | Incident notification data template | Human-gated reporting preparation |

## Synthetic inputs

| Artifact | Purpose | Boundary |
|---|---|---|
| `../../audit/tools/data/third_party_register.csv` | Synthetic provider/service register | Not MedPay or real-provider evidence |
| `../../audit/tools/data/impact_tolerances.json` | Draft function-tolerance values | Illustrative exercise inputs |
| `../../audit/tools/data/incident_cases.json` | Three synthetic incidents | No regulatory filing or real customer impact |
| `../../audit/tools/data/incident_thresholds.json` | Project-defined incident triage thresholds | Training inputs only; not a legal classification or notification decision |

## Recorded synthetic outputs

| Artifact | What it demonstrates | What it does not prove |
|---|---|---|
| `evidence/third-party-register.sqlite` | SQLite loading and local register structure | Real supplier inventory or register completeness |
| `evidence/concentration-analysis.csv` | Provider/share, HHI and substitutability screening | DORA-prescribed concentration findings |
| `evidence/incident-classifications.json` | Training-priority triage, rationale, human decision gate | Regulatory major-incident classification |
| `evidence/two-node-failover.json` | Loopback mock failure-detection, request, and recovery timing | MedPay, Hyperswitch, durable RPO, or production recovery |
| `lab-log.md` | Commands, environment and run outcomes | Institutional validation or compliance attestation |

## Tools and test coverage

| Artifact | Purpose |
|---|---|
| `../../audit/tools/p4_2_lab.py` | Register, incident and loopback failover lab |
| `../../audit/tools/api.py` | Pandas-backed Flask CRUD/search/import/export API |
| `../../audit/tools/streamlit_app.py` | Synthetic Streamlit dashboard with register management |
| `../../audit/tools/Dockerfile` | Non-root lab container image |
| `../../audit/tools/docker-compose.yml` | Internal network and loopback-published dashboard |
| `../../audit/tools/requirements.txt` | Flask, pandas, requests and Streamlit dependencies |
| `../../audit/tests/test_p4_2_lab.py` | Synthetic register, incident and failover tests |
| `../../audit/tests/test_p4_2_api.py` | Flask API, export and synthetic boundary tests |
| `../../audit/tools/build_report_pdf.py` | Rebuild the PDF draft |
| `../../audit/tools/build_board_briefing.py` | Rebuild the PowerPoint draft |
| `../../audit/tools/build_academic_report.py` | Rebuild the DOCX, LaTeX source and report figures |
| `../../audit/tools/requirements-docs.txt` | DOCX and figure-generation dependencies |

## Reproducible command sequence

Run from the repository root:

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

## Manual evidence gaps

The repository does not replace these institution-specific artifacts:

- Approved critical/important function inventory and impact-tolerance decision.
- Business-impact analysis, service dependency maps and reconciled architecture diagrams.
- Tested recovery objectives, RTO/RPO results and settlement reconciliation evidence.
- Complete DORA register of information and supporting procurement/contract records.
- Original `TDR_P4.2_Operational_resilience_payment_institution.doc` source document for exact requirement traceability.
- Incident records, classification decisions and regulatory reporting evidence.
- Risk-based resilience test plan and test outcomes.
- Supplier due diligence, contracts, audit rights, concentration review and exit tests.
- Board/resilience committee minutes and independent assurance reports.
- Formal compliance/legal review and supervisor communication.
