# P4.2 — Operational resilience framework for a payment institution

**MedPay case study · Version 1.1 · 29 November 2026 · Draft for academic review**

> **Use limitation:** MedPay and all operational details in this report are fictitious. Values and maturity judgments are transparent working assumptions, not facts about an operating payment institution. This is an academic framework, not a legal opinion, DORA compliance attestation, certification, or production test.

## Contents

1. [Executive summary](#1-executive-summary)
2. [Scope, method, and assumptions](#2-scope-method-and-assumptions)
3. [D1 — Critical functions and impact tolerances](#3-d1-critical-functions-and-impact-tolerances)
4. [D2 — DORA gap analysis and ISO mapping](#4-d2-dora-gap-analysis-and-iso-mapping)
5. [D3 — ICT third-party risk framework](#5-d3-ict-third-party-risk-framework)
6. [D4 — Governance and 12-month roadmap](#6-d4-governance-and-12-month-roadmap)
7. [Technical lab results](#7-technical-lab-results)
8. [Evidence, limitations, and completion gates](#8-evidence-limitations-and-completion-gates)
9. [References](#9-references)

## 1. Executive summary

MedPay is described in the brief as a payment institution processing card and instant payments for 40 banks and 15,000 merchants, with two active/active data centres, 450 staff, critical ICT dependencies, existing business continuity plans, and ISO/IEC 27001 certification. It is planning an EU subsidiary. The brief says there is no formal business continuity management system (BCMS).

This framework sets draft customer- and market-oriented impact tolerances for four functions; assesses the five DORA pillars using an evidence-aware maturity scale; maps relevant DORA articles to ISO 22301 and ISO/IEC 27001 clauses/controls; defines an ICT supplier lifecycle with a critical-provider exit strategy; and proposes governance and a 12-month delivery sequence.

**Highest priority:** establish ownership and evidence for the critical/important function inventory, validate the impact tolerances and recovery capabilities, complete DORA third-party register/contract work, exercise incident classification/reporting, and test recovery against approved tolerances. The synthetic lab now supports persistent register CRUD, CSV import/export, search and screening; it also runs a training-only incident triage and a measured localhost two-node failover. It does not test MedPay or Hyperswitch.

## 2. Scope, method, and assumptions

### 2.1 Scope

In scope: card authorisation, clearing and settlement, instant payments, merchant portal, and their ICT and third-party dependencies. The analysis addresses DORA Regulation (EU) 2022/2554 Chapters II–VI and the standards named in the brief. Legal analysis is at principle and published-requirement level; regulatory classification and reporting decisions remain with accountable staff and competent authorities.

### 2.2 Method and maturity scale

The assessment uses only the supplied case description and explicitly synthetic lab material. No MedPay policies, contracts, system diagrams, supervisory submissions, incident records, recovery test results, or management interviews were provided.

Pillar maturity is rated **Not evidenced (NE)** where the brief does not establish a control. NE means evidence was not supplied; it does not assert that a real control is absent. The only positive case facts treated as baseline are the stated ISO/IEC 27001 certification and existing continuity plans. ISO certification does not itself demonstrate DORA compliance or operational effectiveness.

### 2.3 Key assumptions

The complete assumption register is in [assumptions-log.csv](assumptions-log.csv). Material assumptions include EU-scope services and supervisory obligations applying to the planned subsidiary; illustrative function tolerances and customer/volume thresholds; synthetic providers, contracts, transaction shares, recovery times, and incident cases; and no available evidence that existing continuity plans have been tested against the draft tolerances. Revalidate each before adoption.

## 3. D1 — Critical functions and impact tolerances

The thresholds below are **proposed exercise values** for the fictional case. Impact tolerance is the maximum disruption/harm acceptable from the customer, bank, merchant, and market-stability perspective. It is not an internal recovery objective. RTOs should be set with margin inside the tolerance; RPO for accepted payment instructions is proposed as zero loss, subject to reconciliation and settlement controls.

**Table 1 — Draft critical/important functions and impact tolerances**

| Function | Classification / rationale | Time tolerance | Volume / outcome tolerance | Draft recovery objective |
|---|---|---:|---|---|
| Card authorisation | Critical: prevents customers from using cards and merchants from completing sales; widespread bank/merchant impact | 15 min continuous disruption | By minute 15, at least 95% of baseline authorisation capacity restored; no accepted transaction lost; failed/duplicate authorisations reconciled | RTO ≤ 10 min; RPO 0 accepted instructions |
| Instant payments | Critical: time-sensitive customer funds transfer and market confidence | 2 min continuous disruption | By minute 2, at least 99% of baseline capacity restored; no accepted payment lost or duplicated; queue age ≤ 2 min | RTO ≤ 1 min; RPO 0 accepted instructions |
| Clearing and settlement | Critical: financial obligations and reconciliation must complete within scheme/bank cut-offs | 4 h, with all due settlement completed before cut-off | 100% of due items accounted for; no unexplained ledger imbalance at close | RTO ≤ 2 h; RPO 0 for confirmed ledger events |
| Merchant portal | Important: merchants need operational visibility and administrative functions; payment processing should remain independent | 8 h | At least 90% of merchants can reach essential status/support information within tolerance; no portal outage blocks core payment acceptance | RTO ≤ 4 h; RPO ≤ 1 h for non-financial portal preferences |

The percentage baselines are assumed to be calculated from an agreed comparable business period and segmented by service/region. The impact analysis should add customer harm, critical bank/merchant segments, peak periods, settlement scheme cut-offs, and cross-border dependencies. A fraud-scoring outage requires a separately approved safe-degradation policy: do not infer that bypassing scoring is safe.

**Table 2 — Function-to-dependency view (synthetic register)**

| Critical/important function | Key ICT/service dependencies represented | Draft single points / concentration |
|---|---|---|
| Card authorisation | HSM/key management; fraud scoring; active/active data centres; network; issuer/processor connectivity | HSM top synthetic share 85%; fraud-scoring top share 65%; both have substitutability or exit-plan gaps |
| Instant payments | Payment network; ledger and database; active/active data centres; time synchronisation | Network top synthetic share 92%; alternate capacity and contractual failover evidence needed |
| Clearing and settlement | Settlement provider; ledger/database; bank and scheme connectivity | One synthetic settlement provider at 100%; substitution estimate 96 h exceeds proposed 4 h tolerance |
| Merchant portal | Cloud hosting, identity, network, monitoring | Portal can degrade independently only if control-plane and payment-path isolation is proven |

**Table 2 caption:** Illustrative dependencies only; provider names and shares are synthetic. See [register input](../../audit/tools/data/third_party_register.csv) and [concentration output](evidence/concentration-analysis.csv).

## 4. D2 — DORA gap analysis and ISO mapping

### 4.1 Gap analysis by DORA pillar

**Table 3 — Evidence-based DORA gap register**

| DORA pillar | Applicable reference | Supplied evidence / baseline | Draft maturity | Priority gap and proof required |
|---|---|---|---|---|
| ICT risk management | Chapter II, Arts. 5–16 | ISO/IEC 27001 certification stated; continuity plans exist; no BCMS stated | NE / partial baseline | Board-approved ICT risk and resilience framework, function/dependency mapping, recovery/backup capability, tested BC plans, incident learning and communication evidence |
| ICT-related incident management and reporting | Chapter III, Arts. 17–23 | No MedPay incident classification, log, notification, or reporting evidence | NE | Adopt DORA-aligned classification criteria and workflow; identify owner/deputy, preserve timestamps/evidence, test internal escalation and reporting data collection |
| Digital operational resilience testing | Chapter IV, Arts. 24–27 | No MedPay test plans/results provided | NE | Risk-based test programme, scope critical functions/dependencies, independent testers where required, remediation tracking; assess TLPT applicability with supervisor/legal counsel |
| ICT third-party risk | Chapter V, Arts. 28–44 | Critical HSM, network, cloud fraud-scoring suppliers stated; no complete register/contracts/exit evidence provided | NE | Maintain register of information, pre-contract risk analysis, due diligence, contractual requirements, concentration and substitutability monitoring, exit strategies and tested transition |
| Information sharing | Chapter VI, Art. 45 | No membership, exchange, or safeguards evidence | NE | Decide whether to join trusted threat-information arrangements; define legal, confidentiality, data-protection, and governance safeguards; retain participation decisions |

### 4.2 DORA / ISO reuse mapping

**Table 4 — Requirement mapping matrix (references, not reproduced standard text)**

| DORA requirement area | DORA articles | ISO 22301:2019 reuse | ISO/IEC 27001:2022 reuse | Gap / application to MedPay |
|---|---|---|---|---|
| Governance, framework, accountability | 5–6 | Cl. 4 context and interested parties; Cl. 9.1 evaluation | Cl. 6 planning; Cl. 8 operation | Extend the existing ISMS governance to an enterprise-wide, board-accountable digital resilience framework |
| Identification, dependency mapping, risk | 8 | Cl. 4 context; Cl. 8.2 BIA and risk assessment | Cl. 6 risk assessment/treatment; Annex A.5.19–A.5.21 supplier relationships | Maintain critical-function map with processes, assets, data, people, facilities, and direct/fourth-party dependencies |
| Protection, prevention, detection | 9–10 | Cl. 8.3 strategies/solutions; Cl. 9.1 measures | Cl. 8 operation; Annex A.5.22–A.5.23 monitoring/cloud; relevant security controls | Show control operation and service-level monitoring; baseline evidence is missing |
| Response, recovery, backup, learning, communications | 11–15 | Cl. 8.3 strategies; Cl. 8.4 plans; Cl. 8.5 exercises; Cl. 9.1 evaluation | Cl. 8 operation; Annex A.5.24 incident preparation, A.5.29 security during disruption, A.5.30 ICT readiness for business continuity | Integrate ICT incident and BC plans; test restore/failover against tolerances; retain corrective-action evidence |
| ICT incident classification/reporting | 17–23 | Cl. 8.4 response arrangements; Cl. 9.1 measurement | Annex A.5.24 incident preparation and management | Use documented criteria and current EU technical standards; keep a human decision gate before regulatory classification/submission |
| Resilience testing | 24–27 | Cl. 8.5 exercises; Cl. 9.1 evaluation | Cl. 8 operation; Annex A.5.30 ICT continuity readiness | Maintain a risk-based test calendar and independent test evidence; determine TLPT applicability separately |
| ICT third-party lifecycle, register, contracts, oversight | 28–44 | Cl. 8.2 dependency/risk analysis; Cl. 8.3 strategy; ISO/TS 22318 supply-chain continuity | Annex A.5.19–A.5.23 supplier controls; A.5.30 continuity readiness | Reuse ISMS supplier controls but add DORA register-of-information, criticality, concentration, contract and exit requirements |
| Information sharing | 45 | Cl. 4 interested parties; Cl. 8.4 communications | Cl. 6 risk planning; relevant information-sharing and confidentiality controls | Set voluntary membership criteria and protect shared information; no participation evidence supplied |
| Performance and improvement across pillars | 5–16, 24–27, 28–44 | Cl. 9.1 performance evaluation; Cl. 8.6 evaluation of BC documentation/capabilities; Cl. 10 improvement | Cl. 9 performance evaluation; Cl. 10 improvement | Establish resilience metrics, incident/test lessons, owners, due dates, and board-level follow-up |

ISO/IEC 27001 Annex A control references above are identifiers only, not copied text. The crosswalk is a starting point: using one ISO control as evidence does not establish that the specific DORA outcome is met. Verify the current standards edition, licensed text, applicable DORA RTS/ITS, and competent-authority instructions before formal compliance decisions.

## 5. D3 — ICT third-party risk framework

### 5.1 Lifecycle and register

The [lifecycle procedure](operations/ict-third-party-lifecycle.md) defines intake and criticality screening; due diligence and concentration assessment; approval and contracting; onboarding and register-of-information updates; ongoing service, incident and subcontractor monitoring; renewal/reassessment; and exit/transition. Risk ownership remains with MedPay even when a service is outsourced.

The synthetic register includes provider and service identity, supported function, criticality, transaction share, substitutability estimate, exit-plan status and owner, contract reference/dates/notice period, jurisdiction, subprocessor, data location, data types/classification, service owner, due-diligence and monitoring status, illustrative risk scores, findings/remediation, evidence references, audit-rights status, and subcontracting status. These extra fields make the case useful for lifecycle tracking but do **not** make it a complete DORA register of information. The official register templates and identifiers under Implementing Regulation (EU) 2024/2956 have not been implemented. A real register must use the current required schema, be reconciled to procurement, architecture and finance records, and be made available to authorities when required.

The SQLite register is seeded idempotently from synthetic CSV, so subsequent starts do not overwrite local edits. The Flask API uses Pandas DataFrames for analysis and offers validated create/read/update/delete, search/filter, and full-register CSV import/export. The Streamlit UI consumes the local API and supports those workflows. Docker Compose keeps the API on an internal network and publishes only the dashboard to loopback; a named local volume retains the database between container restarts. This lab stack is not intended for public or production deployment.

The lab calculates per service/function:

- provider count and largest provider's synthetic transaction share;
- Herfindahl-Hirschman Index (HHI) from percentage shares squared (range 0–10,000);
- maximum estimated substitutability time compared with the draft function tolerance; and
- an explicit flag for critical-service concentration at ≥80%, substitutability beyond tolerance, missing/untested exit strategy, or unbalanced share data.

These are screening indicators, not DORA-prescribed scoring thresholds. Share imbalance is retained in the editable register and flagged for review rather than silently presented as balanced. An HHI is not a substitute for assessing common ownership, shared infrastructure, geography, fourth parties, or correlated failure.

### 5.2 Due diligence and contract baseline

Before a critical/important service is onboarded or renewed, obtain service and dependency architecture; financial/operational viability; security, resilience, incident and test evidence; geographic and data-location details; subcontractor chain and change controls; business continuity, backup and recovery capability; portability/interoperability; audit/access rights; and a realistic transition plan. Record conflicts, residual risk, owner, approval, and review date.

Contracts should be reviewed against DORA Article 30 and applicable technical standards, including service descriptions and locations; service levels and reporting; availability, authenticity, integrity and confidentiality; incident support and cooperation; business continuity, recovery and testing; audit/access and supervisory cooperation; subcontracting controls and notice/objection rights; data access/recovery/return; termination triggers; and an orderly, documented exit with transition assistance. Legal counsel must check the actual agreement and current rules; this checklist is not contract language.

### 5.3 Example exit strategy — critical settlement provider

**Scenario:** the synthetic sole settlement provider P-007 becomes unavailable or materially breaches service obligations.

1. **Trigger and authority:** incident commander and service owner assess service degradation, tolerance breach, provider notice, and contractual termination/step-in rights. CRO and legal/compliance approve a planned exit; emergency actions follow the incident plan.
2. **Containment:** preserve settlement instructions and reconciliation evidence; pause unsafe retries; reconcile pending, accepted, rejected, and unknown transactions before replay.
3. **Transition:** activate pre-assessed alternate scheme/bank connectivity and capacity; obtain data and configuration in a documented portable format; validate keys, access, mappings, cut-offs, reconciliation and settlement balances.
4. **Controlled cutover:** test in a non-production environment, agree sequence and rollback criteria, dual-run where safe, and obtain business, finance, security, and compliance sign-off before production cutover.
5. **Communication and monitoring:** notify affected banks, merchants, internal incident roles, and authorities where required; monitor queue age, failed/duplicate items, settlement completion, and tolerance headroom.
6. **Closure:** revoke provider credentials, return/delete data subject to retention obligations, reconcile invoices and records, update register and risk assessment, capture lessons, and approve evidence-based closure.

**Unresolved blocker:** the case provides no real settlement provider, alternate, contract, scheme rules, data format, or cut-off. The exit plan is a design template; it cannot be executed or deemed viable until those details are supplied and a controlled transition exercise is authorized.

## 6. D4 — Governance and 12-month roadmap

### 6.1 Governance model

**Table 5 — Proposed roles and decision rights**

| Role | Accountability |
|---|---|
| Board / risk committee | Approves resilience strategy, critical-function tolerances and risk appetite; challenges material residual risk; receives test/incident reporting |
| CRO (framework owner) | Maintains integrated resilience framework and roadmap; chairs resilience committee; escalates tolerance breaches |
| COO / service owners | Own BIA, function maps, recovery objectives, runbooks, service metrics and corrective actions |
| CIO / CISO | Own ICT risk, architecture, access, detection, backup, security response, and technical test evidence |
| Procurement / third-party risk | Due diligence, supplier register, criticality, concentration, contract lifecycle, review and exit coordination |
| Compliance / Legal | Tracks DORA/RTS/ITS and competent-authority expectations; advises reporting/contract decisions; no automated tool substitutes for their judgment |
| Incident commander / BCP lead | Coordinates incident classification, response, continuity, customer/authority communications, exercise and recovery records |
| Internal audit / independent assurance | Independently tests design and operation; tracks findings without owning the controls |

The resilience committee meets monthly during implementation and at least quarterly after steady state, plus after a material incident, test failure, or major supplier change. Owners report function availability, incidents, tolerance breaches, test findings, supplier changes/concentration, overdue remediation, and upcoming renewals.

### 6.2 Prioritised roadmap

The detailed action register, owners, dependencies, and exit criteria are in [roadmap.csv](roadmap.csv). Month 1 starts only after board sponsorship; calendar dates are intentionally not invented.

**Figure 1 — 12-month relative Gantt chart**

![Illustrative MedPay resilience roadmap Gantt chart](roadmap-gantt.svg)

**Table 6 — 12-month plan**

| Period | Priority outcomes |
|---|---|
| Months 1–2 | Name executive and service owners; validate EU scope; approve method and assumptions; complete BIA/function map and initial tolerances |
| Months 2–3 | Establish DORA governance and risk framework; baseline critical ICT assets, data flows, sites, people, direct and fourth-party dependencies |
| Months 3–4 | Complete supplier inventory/register and concentration review; identify critical/important ICT services and contract remediation |
| Months 4–6 | Approve incident classification/escalation/reporting workflow; align BC/ICT recovery plans, backup and restore evidence to impact tolerances |
| Months 6–8 | Run scoped tabletop and technical recovery/failover/restore exercises; include critical suppliers and alternate capacity; close high-risk findings |
| Months 8–10 | Complete remaining contract updates and exit strategies; exercise a critical supplier exit/transition in a controlled environment |
| Months 10–11 | Independent assurance of framework, evidence, incident workflow, register completeness and corrective action |
| Month 12 | Board review, residual-risk acceptance, next-year test plan, evidence pack and continuous-improvement backlog |

Dependencies and risk rank are captured in the roadmap CSV. Prioritize any imminent settlement cut-off, single-provider dependency, or tolerance breach above the indicative sequence. Apply applicable DORA dates and supervisory requirements to the actual legal entity; this roadmap is not a compliance deadline calculation.

## 7. Technical lab results

### 7.1 Register and concentration analysis

The SQLite register is populated from fictitious data and analyzed by service/function. The run flags synthetic critical dependencies where top share is at least 80%, estimated substitutability is longer than the draft impact tolerance, exit strategy evidence is missing/untested, or recorded shares are unbalanced. The baseline contains eight provider-service dependencies across five service/function groups; four critical groups are flagged. Full per-service HHI and flags are in [concentration-analysis.csv](evidence/concentration-analysis.csv); the source rows are in the tools data folder.

### 7.2 Incident classification tool

The CLI validates the case inputs, then applies project-defined synthetic thresholds (clients, duration, volume, geography, financial impact) and critical-function impact-tolerance breach to produce `training_priority_review` or `training_monitor`. These are **not** DORA major/non-major classifications and are not intended to reproduce the criteria in Delegated Regulation (EU) 2024/1772. The output records the triggering signals, requires human confirmation, and leaves regulatory classification and notification obligations undetermined. The institution must apply current DORA criteria, reporting timelines, official templates, and competent-authority instructions.

Three synthetic cases cover a critical-function tolerance breach, multiple project thresholds, and a confidentiality-impact signal. The current training screen returns `training_priority_review` for all three; this outcome is not a DORA classification. Results and generated templates: [incident-classifications.json](evidence/incident-classifications.json). Test definitions: [incident_cases.json](../../audit/tools/data/incident_cases.json). The Flask API exposes the same cases to the dashboard. The lab does not accept or transmit regulator notifications.

### 7.3 Two-node demo service

The local Python demo starts two mock HTTP nodes bound only to loopback, submits a synthetic request to node A, stops A, measures failure-detection and failover timing, records skipped/accepted route attempts, and submits a second request through the router to node B. In the recorded sample, failure detection took 758.453 ms and recovery took 763.160 ms against a five-second **demo-only** threshold. The captured measurements are in [two-node-failover.json](evidence/two-node-failover.json); the [lab log](lab-log.md) records execution environment and limits.

This proves only that the tiny mock demonstrates node selection/failover and request correlation. It has no durable or independently replicated state; RPO and data-loss behavior are explicitly **not measured**. It has no database, production code, external processor, realistic load, or approved MedPay tolerance. It cannot establish end-to-end payment correctness, RTO/RPO, or DORA compliance.

### 7.4 Illustrative upstream interface screenshots

The following screenshots are committed Playwright visual-test baselines from the pinned upstream Control Center source reviewed separately in this repository. They are included to illustrate the shape of the payment-operations interface only. They are not fresh captures, do not show the MedPay lab, and do not evidence backend connectivity, payment processing, control operation, or resilience. The payment values and records shown are synthetic test data. Provenance and source revision are documented in [the screenshot evidence note](../../audit/evidence/screenshots/README.md).

![Upstream Control Center homepage visual-test baseline](figures/control-center-homepage-upstream-baseline.png)

![Upstream Control Center payment operations visual-test baseline](figures/control-center-payments-upstream-baseline.png)

![Upstream Control Center payment detail visual-test baseline](figures/control-center-payment-detail-upstream-baseline.png)

## 8. Evidence, limitations, and completion gates

**Available in this repository:** case-based report and mapping; assumptions; supplier lifecycle and illustrative exit strategy; prioritised roadmap; 11-slide briefing draft; synthetic SQLite register and concentration output; validated register CRUD/search/import/export; training-only incident tool/cases/output; measured localhost failover result; Pandas-backed Flask API; editable Streamlit dashboard; Docker Compose definition and expanded unit tests; requirement-to-artifact traceability matrix.

**Not established:** actual MedPay operations, legal-entity/supervisory scope, real impact tolerances, current contracts and official register-of-information completeness, control operation or ISO certification scope, live payment behavior, recovery-point/data integrity, supplier transitions, load/capacity, formal DORA incident reporting, TLPT applicability, information-sharing participation, or lecturer review. The original `TDR_P4.2_Operational_resilience_payment_institution.doc` was not present in the checkout at this completion pass; the traceability matrix therefore records deliverable-level mapping and cannot assert a line-by-line comparison to that missing source file.

The manual gates in [deliverable README](README.md#manual-completion-gates) are required before academic submission or real-world reliance. No production service, third-party network, external account, actual customer data, or learning platform was accessed.

## 9. References

1. European Parliament and Council, **Regulation (EU) 2022/2554 on digital operational resilience for the financial sector (DORA)**, Official Journal / EUR-Lex: <https://eur-lex.europa.eu/eli/reg/2022/2554/oj>. Applies from 17 January 2025 (Article 64).
2. European Commission, **Delegated Regulation (EU) 2024/1772**, criteria for the classification of ICT-related incidents and significant cyber threats and materiality thresholds: <https://eur-lex.europa.eu/eli/reg_del/2024/1772/oj/eng>.
3. European Commission, **Delegated Regulation (EU) 2024/1773**, policy on contractual arrangements for ICT services supporting critical or important functions: <https://eur-lex.europa.eu/eli/reg_del/2024/1773/oj/eng>.
4. European Commission, **Delegated Regulation (EU) 2024/1774**, regulatory technical standards on ICT risk-management tools, methods, processes and policies: <https://eur-lex.europa.eu/eli/reg_del/2024/1774/oj/eng>.
5. European Commission, **Implementing Regulation (EU) 2024/2956**, standard templates for the DORA register of information: <https://eur-lex.europa.eu/eli/reg_impl/2024/2956/oj/eng>.
6. ISO, **ISO 22301:2019**, Security and resilience — Business continuity management systems — Requirements. Official catalogue: <https://www.iso.org/standard/75106.html>.
7. ISO, **ISO/IEC 27001:2022**, Information security management systems — Requirements. Official catalogue: <https://www.iso.org/standard/27001>.
8. ISO, **ISO/TS 22318:2021**, Security and resilience — Business continuity management systems — Guidelines for supply chain continuity. Official catalogue: <https://www.iso.org/search.html?q=ISO%2FTS%2022318%3A2021>.
9. Project terms of reference: `TDR_P4.2_Operational_resilience_payment_institution.doc`, identified in prior project context but absent from this checkout; its exact contents were not re-verified in this pass.

ISO publications are copyright-protected; this report uses clause/control identifiers and original summaries only, not reproduced standard text.
