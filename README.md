# P4.2 Operational Resilience — Payment Institution

This repository contains the deliverables for the supplied P4.2 case study on a fictional payment institution, MedPay. All operating data, suppliers, thresholds, and lab results are illustrative. Start with the [deliverable pack](deliverables/P4.2/README.md) and [main report](deliverables/P4.2/main-report.md).

For a concise route through the material while preparing the final written or presented report, use:

- [P4.2 report-writing guide](deliverables/P4.2/REPORT_WRITING_GUIDE.md) - section-by-section drafting plan, evidence map, claims checklist, and submission gates.
- [P4.2 evidence index](deliverables/P4.2/EVIDENCE_INDEX.md) - inventory of every source, assumption, procedure, result, artifact, and limitation.
- [P4.2 requirement-to-evidence matrix](deliverables/P4.2/DELIVERABLE_TRACEABILITY.md) - completion status, proof links, and remaining manual gates.
- [Academic report (DOCX)](deliverables/P4.2/P4.2-academic-report.docx) and [LaTeX source/template](deliverables/P4.2/P4.2-academic-report.tex) - structured chapters, tables, figures, references, and a cover adapted from the supplied image.

## Deliverable map

- D1–D4 report, assumptions and roadmap: `deliverables/P4.2/`
- D3 operational procedures: `deliverables/P4.2/operations/`
- D5 11-slide briefing draft: `deliverables/P4.2/board-briefing.md`
- DT lab CLI, synthetic register and incident cases: `audit/tools/`
- Recorded technical outputs and lab log: `deliverables/P4.2/evidence/` and `deliverables/P4.2/lab-log.md`

Reproduction commands and manual completion gates are in `deliverables/P4.2/README.md`. The local failover demo binds only to `127.0.0.1`; no live service or external network is tested.

The optional dashboard uses Pandas for analysis, a Flask API, and a local Streamlit interface with synthetic-register CRUD, search, CSV import, and export. Run it locally or with the loopback-only, internal-network Docker Compose setup documented in the deliverable pack. The full DORA register-of-information template is not implemented; do not treat these records as a regulatory submission.

## Separate upstream source review

The `audit/` root also retains an earlier point-in-time code/configuration review of the pinned Hyperswitch and Control Center submodules. It is not evidence about the fictional MedPay institution and is not the P4.2 DORA gap baseline. The submodules are pinned at `61bc8776f181a9ab0d72b3226f90f7e3423598dd` and `2bd5ac466d44b3f13889fab6a1908458a9476d4e`; initialize them with:

```powershell
git submodule update --init --recursive
```

Do not expose an upstream development Compose stack to an untrusted network; its configuration contains development credentials and published service ports. The repository's source-review scope and limitations are in [audit/assessment.md](audit/assessment.md).
