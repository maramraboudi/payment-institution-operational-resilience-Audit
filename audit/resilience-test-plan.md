# Operational resilience validation plan

## Safety and execution boundary

The only resilience scenario implemented and run by this repository is the two-node localhost mock in `audit/tools/p4_2_lab.py`. It binds both mock services to `127.0.0.1`, uses synthetic request identifiers, and does not connect to a processor, supplier, production service, or external network. Its limitations and recorded measurements are in `deliverables/P4.2/evidence/two-node-failover.json`.

All other scenarios below are **future test designs, not executed tests**. Do not start a supplier-connected, processor-connected, production, load, or data-bearing exercise without explicit written authorization from the accountable system owner and the user, a named isolated environment, approved scope/limits, change and rollback plans, and the required security/compliance approvals. No such manual or external exercise was authorized or performed for this repository task.

Use only synthetic records and a disposable isolated environment. Never place PAN, CVV, production secrets, customer identifiers, or real incident records in the repository. Do not commit test credentials. Define institution-approved RTO/RPO targets before evaluating pass/fail.

## Scenario register

| Scenario | Status | Safe scope / exercise | Evidence to capture |
|---|---|---|---|
| Two-node failover | Implemented and run | Local Python mock only: submit one synthetic request to node A, stop A, detect failure, route a second request to node B. | Failure-injection/detection/failover/recovery timings, route attempts, response correlation, demo threshold and limitations. RPO is not measured. |
| Duplicate submission / idempotency | Planned; not implemented or run | Only against an explicitly authorized disposable test application and synthetic IDs; no real processor or payment. | Response equivalence, duplicate prevention, request attempts, persistent state and reconciliation evidence. |
| Webhook failure | Planned; not implemented or run | A local controlled receiver in an authorized test stack. No third-party receiver. | Delivery attempts/backoff, signature validation, replay handling, dead-letter/retry process and alerts. |
| Database/cache unavailable | Planned; not implemented or run | Disposable local test stack with synthetic data; never stop or isolate a shared or production dependency. | Health status, degraded behavior, queued/lost work, consistency, alerts, recovery and reconciliation. |
| Backup/restore | Planned; not implemented or run | Restore a synthetic backup into a clean isolated environment only. | Backup timestamp, restore logs, integrity checks, measured RPO/RTO and limitations. |
| Dashboard/API dependency loss | Planned; not implemented or run | Local dashboard/API containers only; verify control-plane degradation without involving a payment path. | User-facing degradation, API health and evidence of separation. |
| Capacity/rate-limit testing | Not authorized or run | Requires a separately approved isolated workload and explicit limits. Do not direct load at real processors, suppliers, or public services. | Throughput, tail latency, saturation, error rates, resource use and alerting. |

## Evidence handling

Record UTC timestamps, code/image versions, configuration, synthetic request IDs, expected and observed outcomes, sanitized logs, and screenshots where appropriate. Keep real institutional evidence in approved restricted systems, not in this repository. A test result must state what it does not prove; mock behavior is not a DORA compliance conclusion or production resilience result.
