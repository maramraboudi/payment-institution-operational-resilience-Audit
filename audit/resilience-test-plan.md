# Operational resilience validation plan

Run only in an isolated, disposable environment using synthetic payment data and test processor credentials. Record UTC timestamps, pinned image/source versions, configuration, request IDs, expected/observed results, logs, and screenshots. Define institution-approved RTO/RPO targets before evaluating pass/fail.

| Scenario | Exercise | Evidence to capture |
|---|---|---|
| Processor timeout / outage | Use a dummy or test connector to delay, fail, and recover requests. | Client/API result, payment state, routing decision, retry count, duplicate charge prevention, operator alert, recovery time. |
| Duplicate submission | Replay the same payment request and idempotency key, then vary the key. | Response equivalence, number of processor attempts, ledger/payment state, logs. |
| Webhook failure | Return transient and permanent errors from a controlled receiver, then restore it. | Delivery attempts/backoff, signature validation, replay handling, dead-letter/manual retry process, alerting. |
| Database unavailable | Stop or isolate the database in the test stack, then restore it. | Health status, failure mode, queued/lost work, transaction consistency, recovery and reconciliation evidence. |
| Cache unavailable | Isolate Redis in test and observe critical operations. | Degraded behavior, request impact, alert, recovery; ensure no unsafe fallback or inconsistent payment state. |
| Dashboard/API dependency loss | Make dashboard/backend or analytics dependency unavailable independently. | User-facing degradation, API health, isolation between control plane and payment processing. |
| Backup/restore | Restore a test backup into a clean environment and reconcile records. | Backup timestamp, restore logs, data-integrity checks, measured RPO/RTO. |
| Capacity / rate limits | Load test only against test processors and isolated infrastructure. | Throughput, tail latency, saturation point, errors, autoscaling/alerting behavior. |

Do not include PAN, CVV, production secrets, customer identifiers, or other real payment data in screenshots or repository evidence. Sanitize logs and screenshots before committing.
