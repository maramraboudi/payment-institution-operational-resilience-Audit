# Board briefing draft — 11 slides

**P4.2 MedPay case study · 15-minute presentation outline; each team member should present.** Replace names/roles and validate every assumption before presenting. The rendered draft is [board-briefing.pptx](board-briefing.pptx); this file is its text storyboard.

## Slide 1 — Decision sought

- Approve a single operational-resilience framework built on the existing ISMS and continuity plans
- Sponsor function owners, DORA register work, and a 12-month evidence-led roadmap
- Confirm that thresholds in this draft are provisional

## Slide 2 — MedPay and the regulatory driver

- Fictitious institution: 40 banks, 15,000 merchants, card and instant payments, EU expansion
- DORA applies from 17 January 2025
- Risk perimeter includes internal ICT, data centres, payment networks, HSM, cloud fraud scoring and fourth parties

## Slide 3 — Four functions prioritized

- Card authorisation; instant payments; clearing/settlement; merchant portal
- Customer, bank, merchant, settlement-cutoff and market-stability impact
- Dependencies and concentration indicators are synthetic examples only

## Slide 4 — Proposed impact tolerances

- Card authorisation: 15 minutes
- Instant payments: 2 minutes
- Clearing and settlement: 4 hours before settlement cut-off
- Merchant portal: 8 hours
- Ask service owners and the board to approve/revise using BIA evidence

## Slide 5 — DORA pillar gap snapshot

- ICT risk management: framework and evidence not supplied
- Incident management/reporting and resilience testing: no MedPay evidence supplied
- ICT third-party risk: critical providers identified in the case; full register/contracts/exit evidence not supplied
- Information sharing: no decision/participation evidence supplied
- “Not evidenced” is not a claim that controls do not exist

## Slide 6 — Reuse ISO, close DORA-specific gaps

- Reuse ISO 22301 context, BIA, strategies, plans, exercises and performance evaluation
- Reuse ISO/IEC 27001 risk, supplier lifecycle, cloud, incident and ICT continuity controls
- Add DORA register-of-information, classification/reporting, testing, contract, concentration, oversight and notification evidence
- ISO alignment is not automatic DORA compliance

## Slide 7 — Third-party lifecycle and concentration

- Screen criticality before procurement; assess fourth parties and substitutability
- Maintain a structured register with due diligence, findings/remediation, monitoring, evidence and exit-owner fields; monitor service/contract changes
- Local lab supports CRUD, search and CSV import/export; official DORA register-of-information template remains out of scope
- Synthetic lab shows concentrated HSM/network/settlement dependencies requiring owner review
- Obtain contract, supplier, architecture and scheme evidence before adopting findings

## Slide 8 — Exit strategy: critical settlement service

- Trigger, owner and risk decision; preserve and reconcile all in-flight items
- Stage alternate connectivity, data/configuration portability and controlled cutover
- Test rollback, communications, settlement balances and tolerance headroom
- Current plan is conceptual; no real provider or alternate was supplied

## Slide 9 — Technical evidence: what it proves and does not

- Persistent Python/SQLite register with CRUD, validation, search and CSV import/export
- Pandas-backed Flask API and local Streamlit register dashboard, packaged with Docker Compose
- Training-only incident triage keeps regulatory classification and notification decisions human-gated
- Localhost two-node mock measures failure detection and recovery under a five-second demo threshold
- Unit tests exercise persistence, validation, API import/export, classification boundaries and failover behavior
- No live payment flow, production code, database recovery, throughput or regulatory filing tested
- RPO/data-loss behavior is not measured because the mock has no durable or independently replicated state

## Slide 10 — 12-month delivery and governance

- Board/CRO sponsors; COO service owners; CIO/CISO, procurement, compliance and audit roles
- M1–2 validate scope, functions and tolerances; M2–5 register, contracts and incident workflow
- M6–10 recovery and supplier exercises; M10–12 independent assurance and board review
- Prioritize real tolerance breaches and single-provider exposures

## Slide 11 — Decisions and next steps

- Name accountable owners and approve BIA/tolerance validation
- Authorize access to institution-specific contracts, architecture, incident and recovery evidence
- Approve controlled test scope separately before any live or supplier-connected exercise
- Lecturer/team: review assumptions and mapping, finalize PDF/slides, present and submit
