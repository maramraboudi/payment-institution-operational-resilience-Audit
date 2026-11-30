# P4.2 report-writing guide

**Purpose:** Turn this repository into a final, institution-ready academic report without treating fictional assumptions or synthetic tools as verified MedPay evidence.

For the completion state and evidence mapping, start with [DELIVERABLE_TRACEABILITY.md](DELIVERABLE_TRACEABILITY.md). The named source TDR was not present in the checkout, so its exact clause-by-clause verification is still pending.

## Recommended report flow

| Final-report section | Repository source | What to retain | What to verify or complete |
|---|---|---|---|
| Cover, declaration, and abstract | `main-report.md` sections 1 and 2 | Fictional-case and use-limitation statements | Add team names, ID(s), course, tutor, institution, submission date and word count |
| Executive summary | `main-report.md` section 1 | Priorities and distinction between framework and evidence | Add any final findings approved by the team |
| Scope and methodology | `main-report.md` section 2; `assumptions-log.csv` | Scope, evidence method, maturity scale, assumptions | Replace or confirm assumptions using institution or lecturer-provided evidence |
| D1 critical functions | `main-report.md` section 3 | Customer harm, tolerances, recovery objectives and dependency view | Confirm function classifications, baseline volumes, cut-offs and tolerance owners |
| D2 DORA gap and ISO reuse | `main-report.md` section 4 | Evidence-aware DORA pillar gap register and ISO crosswalk | Map to current RTS/ITS and insert only evidence that actually exists |
| D3 third-party risk | `main-report.md` section 5; `operations/ict-third-party-lifecycle.md` | Register lifecycle, contract controls and settlement exit plan | Add real supplier/contract/architecture evidence only with authorized access |
| D4 governance and roadmap | `main-report.md` section 6; `roadmap.csv`; `roadmap-gantt.svg` | Roles, cadence, 12-month sequence and priority outcomes | Confirm accountable role names and remove fictional placeholders |
| Technical deliverable | `lab-log.md`; `evidence/`; `audit/tools/` | Commands, recorded outputs, test results and Docker/dashboard stack | Report the final rerun dates and any environment-specific host limitation |
| Limitations and completion gates | `main-report.md` section 8; `assumptions-log.csv` | Explicit not-evidenced items and manual gates | Keep unresolved items visible; do not convert them into verified conclusions |
| References | `main-report.md` section 9 | Regulations and standards named by the brief | Add accessed publication details, editions and the exact source URLs used |

The formatted [academic report DOCX](P4.2-academic-report.docx) and [LaTeX source/template](P4.2-academic-report.tex) are generated from the editable Markdown using `audit/tools/build_academic_report.py`. The Word document includes the supplied-reference-style cover, five generated figures, three upstream UI screenshots, tables, abstract, chapters, references, and evidence appendices. The screenshots are pinned Playwright visual-test baselines, not fresh captures or evidence of MedPay behavior; see the [provenance note](../../audit/evidence/screenshots/README.md). Refresh the DOCX table of contents in Word; compile the LaTeX source twice with XeLaTeX to populate its contents and lists.

## Evidence rules for writing

1. **Use "not evidenced" instead of "absent"** unless a real MedPay owner confirms that a control or record does not exist.
2. **Label every provider and threshold as illustrative** unless institution-specific evidence is added.
3. **Do not present the 22-test suite or two-node demo as DORA compliance evidence.** It validates synthetic register/API behavior, training triage and local mock failover only; the mock has no durable state and does not measure RPO.
4. **Do not present ISO certification or continuity-plan statements as proof of current effectiveness.** Certification, plans and testing are separate evidence types.
5. **Keep human gates explicit** for incident classification, regulatory reporting, contract approval, compliance advice and live testing.
6. **Separate the upstream source review** in `audit/assessment.md` from this fictional MedPay analysis. The former examines pinned source/configuration, not MedPay's controls.

## Main findings to explain

- The critical/important function framework prioritizes card authorization, instant payments, clearing and settlement, and the merchant portal.
- Draft tolerances are proposals: 15 minutes for card authorization, 2 minutes for instant payments, 4 hours for clearing/settlement, and 8 hours for the merchant portal.
- The supplied case establishes limited baseline information and does not provide MedPay policies, contracts, architecture, incident records, test reports or recovery measurements.
- The synthetic register supports CRUD and lifecycle metadata but is not the official register-of-information template. The training incident tool does not determine a DORA classification or reporting deadline.
- The largest current repository evidence gaps are official register-of-information completeness, institution-specific incident decisions, resilience test programme/results, contract and concentration evidence, and independent assurance.
- The 12-month roadmap should begin with sponsorship and scope validation, then register/dependency, contract, recovery, testing and assurance work.

## Tables and figures

Reuse these existing artifacts or export their data into the final document:

- `main-report.md` - editable source for all report tables.
- `roadmap.csv` - detailed action-level roadmap.
- `roadmap-gantt.svg` - 12-month visual roadmap.
- `evidence/concentration-analysis.csv` - synthetic provider/function concentration results.
- `evidence/incident-classifications.json` - synthetic incident scenarios and confirmation gates.
- `evidence/two-node-failover.json` - synthetic localhost timing result.
- `P4.2-final-report-draft.pdf` - draft paginated PDF for layout review.
- `P4.2-academic-report.docx` - formatted, editable Word report.
- `P4.2-academic-report.tex` - full LaTeX source/template for reproducible typesetting.
- `board-briefing.pptx` - draft 11-slide board briefing.
- `board-briefing.md` - slide-by-slide narrative and speaking intent.

## Pre-submission checklist

- [ ] Replace `Draft for academic review` only after the team and lecturer approve the final status.
- [ ] Add team names, course identifiers, submission date and word count.
- [ ] Confirm every threshold and assumption against approved evidence or keep it identified as provisional.
- [ ] Add real citations and publication versions for DORA, RTS/ITS, ISO 22301 and ISO/IEC 27001.
- [ ] Obtain `TDR_P4.2_Operational_resilience_payment_institution.doc` and complete exact source-to-artifact traceability.
- [ ] Verify any board-role names and governance ownership against the actual academic scenario.
- [ ] Remove or clearly label every synthetic provider, volume, contract, share and incident.
- [ ] Re-run the lab commands and update `lab-log.md` with the exact date and environment.
- [ ] Re-run the unit suite, Docker Compose config check and dashboard/API health checks.
- [ ] Rebuild the PDF and PowerPoint from the final Markdown/storyboard after copy changes.
- [ ] Rebuild the DOCX and LaTeX source; update Word fields and compile the LaTeX source twice.
- [ ] Proofread cross-references, numbering, page breaks, slide layout and accessibility.
- [ ] Obtain approval before real institution testing, supplier contact, regulatory filing or learning-platform submission.

## Manual decisions that require owner approval

The report must not mark these items complete solely because a document or tool exists:

1. MedPay function classification and impact-tolerance approval.
2. DORA supervisory scope and legal entity/application.
3. Incident-majority classification and notification timing.
4. TLPT applicability and independent testing scope.
5. Supplier criticality, contract amendments and exit authorization.
6. Real resilience testing, supplier-connected testing and production cutover.
7. Final compliance conclusions and submission to a regulator or learning platform.
