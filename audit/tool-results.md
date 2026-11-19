# Historical upstream source-review tools, checks, and execution record

**Date:** 2026-11-19 · **Pinned revisions:** see assessment.md.

This log records the separate Hyperswitch source-review session. It is not the P4.2 MedPay lab record; see `deliverables/P4.2/lab-log.md` for the synthetic technical exercises.

## Completed

| Tool / evidence | Result |
|---|---|
| Git submodules / commit pins | Backend pinned at 61bc8776f181a9ab0d72b3226f90f7e3423598dd; Control Center pinned at 2bd5ac466d44b3f13889fab6a1908458a9476d4e. |
| npm audit --json in app/hyperswitch-control-center | Passed: 0 info/low/moderate/high/critical advisories; 1,188 dependency records (370 production, 812 development, 2 optional, 5 peer). Registry result as of this review date. Raw result: tools/control-center-npm-audit.json. |
| Static inspection | Reviewed development Compose port bindings/defaults; source layout; CI workflow inventory; Control Center package manifest and checked-in Playwright visual baselines. |
| UI evidence | Copied three upstream checked-in Playwright snapshots. They show intended UI states, not a live runtime; provenance is stated in the image captions. |
| Public Control Center availability | Read-only visit to https://app.hyperswitch.io/ redirected to its dashboard login page. No account was used and no authenticated function was accessed. This confirms the public interface exists, not behavior of the pinned local source. |

## Not completed / constraints

| Check | Outcome / reason |
|---|---|
| docker compose up -d | Failed before services started: Docker image registry resolution failed (auth.docker.io DNS lookup returned no such host). docker ps showed no stack containers. |
| Browser validation of local Control Center | Not possible because backend and dashboard services were not running. |
| Rust build, tests, clippy, formatting, cargo audit | Not run: cargo/rustc are not installed in the environment. Rust dependency advisories remain unassessed. |
| Control Center build / Playwright execution | Not run: dependencies were not installed; npm audit checks the lockfile but does not compile the app or execute browser tests. |
| Failure injection, payment-path testing, recovery/restore, performance tests | Not run: runtime environment unavailable; these are specified in resilience-test-plan.md. |

The DNS limitation was environmental and the static registry audit was subsequently run with network access. Docker image pulls were not retried after registry name resolution failed. No application credentials or payment data were used.
