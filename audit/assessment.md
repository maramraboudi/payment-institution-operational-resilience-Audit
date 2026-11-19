# Initial assessment — Hyperswitch payment application

> **Scope distinction:** This is a separate, historical source/configuration review of the pinned upstream Hyperswitch project, not an assessment of fictional MedPay and not the DORA gap baseline for the P4.2 case study. The P4.2 deliverables are in `deliverables/P4.2/`. Do not use this document as evidence that MedPay has or lacks a control.

**Review date:** 2026-11-19  
**Status:** Initial static and configuration review; runtime validation incomplete  
**Application revision:** juspay/hyperswitch at 61bc8776f181a9ab0d72b3226f90f7e3423598dd  
**Web interface revision:** juspay/hyperswitch-control-center at 2bd5ac466d44b3f13889fab6a1908458a9476d4e

## Executive summary

Hyperswitch is a substantial open-source payment orchestration platform with a separate browser-based Control Center. The reviewed source includes payment, refund, dispute, routing, authentication, webhook, and monitoring-related components, as well as CI and dashboard visual tests. The Control Center lockfile produced a clean npm advisory audit at the pinned revision (0 reported vulnerabilities across 1,188 dependency records).

The most actionable issue in the evidence reviewed is deployment hygiene: the upstream development Compose configuration publishes database/cache/search service ports and contains static example credentials. This is appropriate only for a trusted local development setup. It should not be reused as a production deployment template without changing secrets, binding/segmentation, TLS, and access controls. This is rated **Moderate** because the evidence is from the development Compose profile, not a production deployment.

The backend could not be built or tested in this environment (no Rust toolchain). The Compose stack could not start because image pulls failed resolving Docker Hub. No live payment flow, failover, recovery, or performance test was completed. Accordingly, the review makes no claim that operational resilience controls have been validated end to end.

## Scope and evidence

Included source: backend/API and development Compose configuration in the Hyperswitch submodule; web dashboard source, lockfile, CI definitions, and checked-in Playwright image baselines in the Control Center submodule. The repository is pinned to the commits above to keep this review reproducible.

Evidence reviewed includes app/hyperswitch/docker-compose.yml, app/hyperswitch/config/docker_compose.toml, source under app/hyperswitch/crates/router/src/, the Control Center package.json/package-lock.json, CI workflow definitions, and upstream documentation images. The dashboard screenshots in evidence/screenshots/ are upstream Playwright baseline images, not screenshots of a locally running application. Captions and provenance are in evidence/screenshots/README.md.

This first-pass technical review did not use the operational-resilience case-study brief as its control checklist. The separate P4.2 deliverable pack now maps the brief to explicit assumptions, requirements, synthetic evidence, and open validation gates.

## Findings

### R-01 — Development Compose defaults are unsafe for network-exposed deployments

**Severity:** Moderate (environment-dependent) · **Status:** Open / deployment guidance

The upstream Compose file publishes PostgreSQL (5432:5432) and Redis (6379:6379) to the host, and its optional OpenSearch profile publishes 9200:9200. The Compose configuration uses static example credentials (db_user / db_pass, 0penS3arc#) and a placeholder dashboard secret. These are development defaults, not evidence of a production secret leak. If copied unchanged onto a shared or public host, the exposed services and reusable credentials could permit unauthorized access or data tampering.

**Evidence:** app/hyperswitch/docker-compose.yml lines 26–53, 487–493, 540; app/hyperswitch/config/docker_compose.toml lines 68–71, 159, 1420–1426.

**Recommended actions:** bind development-only ports to loopback or keep them on private Compose networks; use generated secrets from a secret manager for all non-local environments; remove sample credentials from deployment overlays; require network policy and authenticated access to administrative/search services; add a deployment check that rejects defaults and unintended host bindings. Confirm the production deployment manifests separately before escalating this finding.

### R-02 — Runtime resilience controls remain unverified in this review

**Severity:** Not rated (validation gap, not a source vulnerability) · **Status:** Manual validation required

The codebase and architecture documentation indicate a broad payment-switching and monitoring surface, but this pass did not execute the stack or exercise processor outages, retries, duplicate submissions, webhook delivery/replay, database recovery, or restore procedures. Absence of runtime evidence must not be interpreted as absence of those controls.

**Recommended actions:** in a disposable, isolated environment, execute the scenario matrix in resilience-test-plan.md; capture payment state transitions, idempotency behavior, retry limits, operator alerts, recovery-point and recovery-time evidence. Use test credentials and the upstream dummy connector; do not use production payment data.

## Positive evidence observed

- The backend repository has CI workflows for PR/push checks, migration checks, API migration compatibility, and OpenAPI validation.
- The Control Center repository defines build/lint and Playwright workflows, plus visual snapshots for dashboard, payment operations, and payment details.
- The npm advisory audit of the pinned dashboard lockfile returned zero known vulnerabilities on the review date. This is a registry snapshot, not a guarantee against future advisories or malicious packages.
- The checked source contains dedicated routing/authentication, payment and webhook paths. A focused static review is not a substitute for verifying authorization rules or threat-testing each endpoint.

## Figures and screenshots

The upstream architecture and monitoring diagrams are available in evidence/figures/. The custom evidence-boundary figure summarizes what was and was not tested:

![Hyperswitch operational resilience evidence map](evidence/figures/resilience-evidence-map.svg)

The Control Center screenshots below are pinned upstream Playwright baselines, not captures from this audit's runtime:

![Control Center homepage, upstream test baseline](evidence/screenshots/control-center-homepage-v2-upstream-playwright.png)

![Control Center payment operations, upstream test baseline](evidence/screenshots/control-center-payments-upstream-playwright.png)

See evidence/screenshots/README.md and evidence/figures/README.md for provenance.

## Operational resilience assessment

| Area | Evidence in this pass | Assessment |
|---|---|---|
| Governance / ownership | Not assessed against institution policies | Requires institution evidence |
| Payment processing / routing | Source and architecture reviewed; no live test | Design evidence only |
| Availability / fault tolerance | Compose dependencies and monitoring image inspected | No failure injection performed |
| Incident detection / response | Monitoring architecture image and CI reviewed | Alert quality, escalation, and runbooks unverified |
| Backup / restore / continuity | Not exercised | RPO/RTO and restoration evidence required |
| Third-party / processor dependencies | Not mapped to a concrete deployment | Build processor inventory and dependency map |
| Information security | Development configuration review + npm audit | Rust dependency and runtime checks remain open |

## Priority next steps

1. Obtain the case-study document’s exact control and evidence requirements; map each to a test, observation, or explicit gap.
2. Run the pinned stack in an isolated Docker-enabled environment with test credentials. Preserve versioned logs and sanitized screenshots.
3. Install/use Rust tooling and run the project-prescribed formatting, lint, test, and Rust dependency advisory checks at the pinned backend revision.
4. Test processor timeout/outage, duplicate request, webhook retry, database unavailable/recovered, cache unavailable, and operator alert scenarios; record observed outcomes and timings.
5. Review production deployment and secrets management, because the finding here applies to the development Compose setup only.

## Reproduction / source links

- Hyperswitch upstream: https://github.com/juspay/hyperswitch/tree/61bc8776f181a9ab0d72b3226f90f7e3423598dd
- Hyperswitch Control Center upstream: https://github.com/juspay/hyperswitch-control-center/tree/2bd5ac466d44b3f13889fab6a1908458a9476d4e
- Tool results and limitations: tool-results.md
- Resilience test plan: resilience-test-plan.md
