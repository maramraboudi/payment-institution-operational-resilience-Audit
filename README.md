# Payment Institution Operational Resilience Audit

This repository contains a source snapshot of the payment application under review and a preliminary code audit for the operational resilience project. The snapshot is retained under `app/` so the evidence can be revisited while preparing the final report.

## Contents

- [`app/`](app/) — upstream payment-orchestrator source at commit `316447e1050c76e6f8bb440d4811577b4afa6432`.
- [`audit/assessment.md`](audit/assessment.md) — scope, method, summary, prioritized findings, and suggested follow-up.
- [`audit/findings-register.csv`](audit/findings-register.csv) — compact findings register for report development.
- [`audit/validation-notes.md`](audit/validation-notes.md) — checks attempted and remaining validation.
- [`app/UPSTREAM.md`](app/UPSTREAM.md) — source attribution and snapshot details.

The assessment is preliminary and based on static source review. It does not certify regulatory compliance, production readiness, or the effectiveness of controls in a deployed environment. See the validation notes before relying on any finding as experimentally confirmed.

## Upstream application

The source is [g-j4mb/payment-orchestrator](https://github.com/g-j4mb/payment-orchestrator), an MIT-licensed Java/Spring Boot payment integration example. This audit repository keeps the source as a folder snapshot rather than a submodule so the source and evidence are available together in the GitHub browser.

## Reproducing the application checks

From `app/`, use a Java 25 JDK and Docker with the project's Maven wrapper and PostgreSQL test containers. The source README documents `docker compose up -d` followed by `./mvnw spring-boot:run`. For the test suite, run `./mvnw test` (Windows: `mvnw.cmd test`). No real payment credentials are needed for tests that use mocks; never enable mock gateways in a production profile.
