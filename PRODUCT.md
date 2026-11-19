# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

The primary user is a project analyst preparing the P4.2 operational-resilience evidence pack. A lecturer may review the resulting artifacts. The analyst needs to inspect synthetic ICT supplier dependencies, concentration indicators, and sample incident classifications.

## Product Purpose

The repository supports an academic case study for the fictional MedPay payment institution. Its local technical lab makes the report's assumed supplier and incident data reproducible and helps prepare evidence for review.

## Positioning

The lab links a synthetic supplier register, draft impact tolerances, incident examples, and a localhost failover exercise to one traceable evidence pack; it is not an institution's compliance platform.

## Operating Context

The project is developed and demonstrated locally on a student's computer using Python and a lightweight database. It complements the written P4.2 report and is reviewed by the project team or lecturer.

## Capabilities and Constraints

- The case concerns fictional MedPay and uses synthetic examples only.
- The lab includes a Python register/analysis and incident-classification tool and a two-node demo service.
- The requested dashboard is local and read-only; it uses repository fixture data, with no uploads or edits.
- Draft impact tolerances and incident thresholds are illustrative, not approved MedPay limits or legal reporting rules.
- The two-node demo is not the Hyperswitch application, a live payment flow, or evidence of production resilience.
- No production integrations, real supplier networks, payment data, external account, or regulatory submissions are in scope.

## Evidence on Hand

The P4.2 terms of reference, report, assumptions log, synthetic CSV/JSON fixtures, recorded analysis outputs, test results, and localhost failover result are in `deliverables/P4.2/` and `audit/`.

## Product Principles

- Mark synthetic assumptions and results clearly.
- Make the evidence reproducible from the repository.
- Keep analysis local and read-only.
- Never present a training threshold as a regulatory decision.
- Distinguish mock results from live operational proof.

## Accessibility & Inclusion

Dashboard controls should remain usable with keyboard navigation and readable contrast; no additional product-specific accessibility requirements were supplied.
