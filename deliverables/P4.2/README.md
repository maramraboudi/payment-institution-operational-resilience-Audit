# P4.2 deliverable pack

Use [REPORT_WRITING_GUIDE.md](REPORT_WRITING_GUIDE.md) to prepare the final report, [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) to locate or cite any checked-in artifact, and [DELIVERABLE_TRACEABILITY.md](DELIVERABLE_TRACEABILITY.md) for requirement status and evidence boundaries. The sections below explain what is included and how to reproduce it.

The formatted [academic report DOCX](P4.2-academic-report.docx) and editable [LaTeX source/template](P4.2-academic-report.tex) are generated from `main-report.md` by `audit/tools/build_academic_report.py`. The report includes five generated diagrams and three screenshots from pinned upstream Playwright visual-test baselines. The screenshots are clearly labeled as illustrative UI context, not MedPay evidence or fresh captures; see the [screenshot provenance note](../../audit/evidence/screenshots/README.md). The cover layout follows the supplied reference image, including the two cropped logos; the title and course/case labels are adapted to the MedPay operational-resilience project. The reference image is retained at `figures/cover-reference.png` for reproducibility. Update the Word table of contents when opening the DOCX. For LaTeX, compile twice with XeLaTeX from this directory so the contents and figure/table lists populate:

```powershell
# From the repository root
python audit\tools\build_academic_report.py

# Then compile from the report directory
Push-Location deliverables\P4.2
xelatex P4.2-academic-report.tex
xelatex P4.2-academic-report.tex
Pop-Location
```

The generator dependencies are listed in `audit/tools/requirements-docs.txt`. The LaTeX source expects XeLaTeX and the Cambria font; LaTeX compilation was not part of the current generation run.

This pack addresses the P4.2 case materials for the fictitious MedPay payment institution. All thresholds, providers, contracts, volumes, and results are explicitly illustrative; they are not evidence about a real institution or the pinned Hyperswitch source. The named source file `TDR_P4.2_Operational_resilience_payment_institution.doc` was not present in the checkout during this completion pass, so exact line-by-line source traceability remains pending.

## Deliverables

| Brief item | File / evidence |
|---|---|
| D1 — Critical functions and impact tolerances | [Main report, section 3](main-report.md#3-d1-critical-functions-and-impact-tolerances) |
| D2 — DORA gap analysis and ISO mapping | [Main report, section 4](main-report.md#4-d2-dora-gap-analysis-and-iso-mapping) |
| D3 — ICT third-party risk framework | [Main report, section 5](main-report.md#5-d3-ict-third-party-risk-framework), [lifecycle procedure](operations/ict-third-party-lifecycle.md), synthetic [register](../../audit/tools/data/third_party_register.csv) |
| D4 — Governance and 12-month roadmap | [Main report, section 6](main-report.md#6-d4-governance-and-12-month-roadmap), [Gantt chart](roadmap-gantt.svg), [roadmap.csv](roadmap.csv) |
| Paginated report | [PDF draft](P4.2-final-report-draft.pdf) with generated contents and page numbers |
| D5 — Board briefing, 10–12 slides | [11-slide PowerPoint](board-briefing.pptx) and [storyboard](board-briefing.md) |
| DT — Technical deliverable | [Lab CLI](../../audit/tools/p4_2_lab.py), [Pandas-backed Flask API](../../audit/tools/api.py), [editable synthetic-register Streamlit dashboard](../../audit/tools/streamlit_app.py), [Docker Compose](../../audit/tools/docker-compose.yml), [test cases](../../audit/tools/data/), [recorded outputs](evidence/), [lab log](lab-log.md) |

The Markdown report is the editable source; the generated PDF draft has a contents page, numbered sections and pages, and a readable Arial font. The PowerPoint is a draft slide deck and still needs team review and rehearsal.

## Reproduce the technical evidence

From the repository root, using Python 3:

```powershell
python audit\tools\p4_2_lab.py init-register --csv audit\tools\data\third_party_register.csv --db deliverables\P4.2\evidence\third-party-register.sqlite
python audit\tools\p4_2_lab.py analyze-register --db deliverables\P4.2\evidence\third-party-register.sqlite --tolerances audit\tools\data\impact_tolerances.json --out deliverables\P4.2\evidence\concentration-analysis.csv
python audit\tools\p4_2_lab.py classify-incidents --input audit\tools\data\incident_cases.json --thresholds audit\tools\data\incident_thresholds.json --out deliverables\P4.2\evidence\incident-classifications.json
python audit\tools\p4_2_lab.py demo-failover --tolerance-seconds 5 --out deliverables\P4.2\evidence\two-node-failover.json
python -m unittest discover -s audit\tests -v
python audit\tools\build_report_pdf.py
```

The checked-in PowerPoint was built with `python audit\tools\build_board_briefing.py` using the optional `python-pptx` package. The PDF builder uses the optional `reportlab` package and Windows Arial fonts.

## Local API and dashboard

The dashboard uses Pandas-backed analysis served by Flask. Its register supports local CRUD, search/filter, full-register CSV import/export, and persistent SQLite storage. It operates only on fictional data; do not enter real provider, personal, payment, contract, or incident information. The API binds to loopback by default. In Docker, only the dashboard is published on loopback and API traffic remains on an internal network.

Create a short-path Python environment (this avoids Windows long-path limits when installing Streamlit's bundled templates) and install the dashboard dependencies:

```powershell
py -3 -m venv "$env:TEMP\p42-lab-env"
& "$env:TEMP\p42-lab-env\Scripts\python.exe" -m pip install -r audit\tools\requirements.txt
```

In the first PowerShell terminal, start the API:

```powershell
& "$env:TEMP\p42-lab-env\Scripts\python.exe" audit\tools\api.py
```

In a second terminal, start Streamlit:

```powershell
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS = "false"
& "$env:TEMP\p42-lab-env\Scripts\python.exe" -m streamlit run audit\tools\streamlit_app.py
```

Open the local Streamlit address printed in the terminal (default `http://localhost:8501`). Stop each process with Ctrl+C.

## Docker Compose

Docker builds the Python image and installs the listed dependencies. Once running, both services are attached to an internal-only Compose network, the API is not published to the host, and the dashboard is published only on `127.0.0.1:8501`.

```powershell
docker compose -f audit\tools\docker-compose.yml up --build
```

Open `http://127.0.0.1:8501`; the API health check and dashboard are expected to run on the internal network. In this worktree runtime, the Streamlit app returned HTTP 200 from inside its container, but the host-side connection to the published loopback port failed. Host-browser reachability therefore remains environment-dependent. Stop and remove the lab containers with:

```powershell
docker compose -f audit\tools\docker-compose.yml down
```

Image and package installation during the build require registry access; the running lab itself does not call external services.

The synthetic lab exercises use only fictitious input. The Python failover demonstration binds its mock HTTP servers to `127.0.0.1`; Docker exposes only the dashboard on the local host and keeps container traffic on an internal network. A named Compose volume persists the SQLite register across container restarts. None of these tools contacts Hyperswitch, a payment processor, or a real supplier. Incident thresholds are training assumptions and do not implement DORA major-incident classification. The failover demo has no durable or independently replicated state, so RPO/data-loss behavior is not measured. Do not treat any mock result as a Hyperswitch, DORA, or production-resilience test.

## Manual completion gates

Before any real-world use, an accountable MedPay owner must approve or replace the assumptions and thresholds, validate the legal interpretation with the appropriate compliance function, and authorize any organization-specific resilience or supplier testing. The lecturer/team must review the staged deliverables, add actual team roles and citations as needed, paginate/export the report, produce final slides, present, and submit to the learning platform. No external test, submission, or presentation has been performed.

The repository's separate [upstream source review](../../audit/assessment.md) is not part of the MedPay fictional control baseline and must not be used as evidence that MedPay has or lacks a control.
