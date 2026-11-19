# Preliminary operational resilience code assessment

## Executive summary

The application has useful resilience mechanisms for a learning project: it persists pending authorization/refund attempts before calling the provider, sends an idempotency key to Stripe, uses a circuit breaker, verifies real Stripe webhook signatures, and records payment domain events in an audit table. Static review also found issues that need resolution before the design could be relied on for a real payment institution.

The most urgent items are the likely database lock conflict in the refund flow, the absence of application-level authentication and payment ownership checks, and treating an unresolved authorization as a definitive failure once reconciliation limits are reached. The refund issue is a strong static inference, not a reproduced failure: the environment used for this review did not have Java available, so the tests could not run. It should be checked against PostgreSQL before finalizing the report.

This is a preliminary source-code review of a demonstration application. It is not a penetration test, live-system assessment, PCI DSS assessment, legal opinion, or certification of operational resilience.

## Scope and method

- Target: `app/`, copied from `g-j4mb/payment-orchestrator` revision `316447e1050c76e6f8bb440d4811577b4afa6432` (2026-09-19).
- Review date: 2026-11-19.
- Focus: payment lifecycle integrity, provider failure handling, recovery/reconciliation, access control, auditability, and operational dependencies.
- Method: source and configuration review, including the application services, persistence adapters, API controllers, provider adapters, migrations, README, and test inventory.
- Runtime verification: not completed; see [`validation-notes.md`](validation-notes.md).
- Severity is a project risk ranking for prioritization, not a CVSS score.

## Findings

### AUD-01 — Refund checkpoint may block on a row lock held by its suspended transaction

**Priority: High · Type: Availability / transaction integrity · Status: Needs runtime reproduction**

`RefundPaymentService.refund` is transactional and obtains a pessimistic write lock for the payment at `app/src/main/java/com/j4mb/payment_orchestrator/payments/application/service/RefundPaymentService.java:65-76`. It then invokes a `REQUIRES_NEW` transaction which saves that same payment at lines 92-99. The repository implements `findByIdForUpdate` with `PESSIMISTIC_WRITE` (`app/src/main/java/com/j4mb/payment_orchestrator/payments/infrastructure/adapter/out/persistence/PaymentJpaRepository.java:21-27`), and the save adapter updates the existing row (`PaymentPersistenceAdapter.java:27-37`). Suspending a transaction does not release its database locks; therefore, the inner transaction's update can wait on the outer transaction's lock while the outer call waits for the inner transaction. The configured PostgreSQL lock timeout defaults to five seconds (`app/src/main/resources/application.yaml:9-18`).

**Impact:** Refund requests may time out before calling the provider, leaving the idempotency key reserved and the refund unapplied. This could make refunds unavailable and create persistent conflicts on retries.

**Recommendation:** Restructure refund processing so the row lock is not held while a separate transaction updates the same row. A robust pattern is a short transaction that validates and commits a `REFUND_PENDING` checkpoint, an external provider call outside the database transaction, and a second short transaction to resolve the outcome. Retain a concurrency-safe claim/version strategy and stable provider idempotency key.

**Validation needed:** Add a PostgreSQL-backed integration test invoking the actual proxied `RefundPaymentService` with the real transaction manager. Confirm that a valid refund reaches the gateway, commits `REFUNDED`/partial-refund state, and that a retry with the same client key returns the prior result. Current unit tests mock the repository and do not reproduce database lock behavior.

### AUD-02 — Payment API has no visible authentication or object-level authorization

**Priority: High · Type: Confidentiality / integrity · Status: Static source finding; deployment perimeter not assessed**

`PaymentController` exposes create, capture, refund, void, and status operations under `/api/v1/payments` (`app/src/main/java/com/j4mb/payment_orchestrator/payments/infrastructure/adapter/in/web/PaymentController.java:40-127`). The Maven dependencies and application source contain no Spring Security dependency, security filter configuration, authenticated principal, or ownership check. Lookup and mutation use a caller-supplied payment UUID alone. Webhook signature verification is separate and does not authenticate ordinary API clients.

**Impact:** If this service is reachable without an external authenticated gateway, unauthenticated callers may create or mutate payments and read payment details. Random UUIDs are not an authorization control. In a multi-merchant deployment, missing tenant scoping also risks cross-merchant access.

**Recommendation:** Require authenticated client or merchant identities at the service boundary; authorize every read/mutation against the payment's owner/tenant; keep webhook endpoints on a narrowly scoped provider-signature path; deny access by default. If a trusted API gateway is intended to provide these controls, document and test that boundary and ensure direct service access is blocked.

### AUD-03 — Exhausted reconciliation can label an ambiguous charge as failed

**Priority: High · Type: Integrity / recovery · Status: Static source finding**

After an ambiguous authorization call, the payment remains pending and reconciliation retries. When the attempt count or age limit is exhausted, `exhaustAuthorization` calls `payment.markFailed("reconciliation exhausted without a confirmed outcome", ...)` (`app/src/main/java/com/j4mb/payment_orchestrator/payments/application/service/ReconcilePendingPaymentsService.java:148-175`). The code has no provider-state lookup or manual-review state at that point.

**Impact:** A provider may have accepted the authorization while the application remained unable to obtain confirmation. Marking the local payment terminally failed can leave provider and local states inconsistent and stop automatic recovery. This risks customer-facing incorrect status and reconciliation breaks.

**Recommendation:** Preserve an explicit `UNKNOWN`/`MANUAL_REVIEW` outcome after retry exhaustion, create an operator work item/alert, and reconcile against provider state before closing the payment. Ensure unresolved cases appear in operational reporting and cannot be mistaken for confirmed declines.

### AUD-04 — Provider abstraction does not currently provide provider failover

**Priority: Medium · Type: Availability / service continuity · Status: Scope limitation confirmed in source**

The README marks Stripe as implemented and Adyen/Checkout.com as under development (`app/README.md:79-103`). Both non-Stripe adapters throw `ProviderNotImplementedException` for payment operations (`app/src/main/java/com/j4mb/payment_orchestrator/payments/infrastructure/adapter/out/gateway/adyen/AdyenPaymentGatewayAdapter.java:32-60` and the corresponding Checkout adapter). The Stripe circuit breaker short-circuits Stripe calls but does not route to another working processor (`app/src/main/resources/application.yaml:60-69`; `StripePaymentGatewayAdapter.java:243-257`).

**Impact:** A Stripe outage can make the payment service unavailable for payment processing. The current multi-provider structure is an extension point, not an operational failover capability.

**Recommendation:** Either describe the service as single-provider in the project report or implement and test a safe routing/failover policy. Failover must account for ambiguous provider outcomes, idempotency semantics, customer consent, and prevention of duplicate charges before retrying at another provider.

### AUD-05 — Capture, refund, void, and reconciliation hold database transactions across provider calls

**Priority: Medium · Type: Availability / capacity · Status: Static source finding**

Capture and void run in `@Transactional` methods, obtain a pessimistic payment lock, call the gateway, and only then save (`CapturePaymentService.java:44-78`, `VoidPaymentService.java:43-75`). Reconciliation similarly performs the provider call inside the transaction opened for the locked row (`ReconcilePendingPaymentsService.java:86-120,123-167`). Refund also holds the outer lock during its provider call after its checkpoint (`RefundPaymentService.java:65-131`). Provider calls have network timeouts (`application.yaml:37-42`), so slow or unavailable providers can keep database connections and payment locks occupied for substantial periods.

**Impact:** A provider slowdown can consume the database connection pool and queue requests for the same payment; sufficiently high concurrency may reduce service availability even for unrelated payments.

**Recommendation:** Keep database transactions short. Use a durable pending state plus a lease/claim, perform provider I/O outside the transaction, then re-lock and resolve. Monitor connection-pool saturation, lock waits, pending age, reconciliation backlog, and circuit-breaker state; define load and outage thresholds.

## Positive controls observed

- Authorization and refund attempts persist a pending checkpoint before contacting the provider (`AuthorizePaymentService.java:91-124`; `RefundPaymentService.java:88-114`).
- Stripe authorization and refund requests use provider-side idempotency keys (`StripePaymentGatewayAdapter.java:112-115,171-182`).
- Real Stripe webhook requests are signature-verified over the raw body (`StripePaymentGatewayAdapter.java:199-224`; `WebhookController.java:26-47`).
- The database has unique constraints for payment idempotency keys and provider references (`app/src/main/resources/db/migration/V1__init_payments.sql:21-40`).
- The application has a Stripe circuit breaker, bounded reconciliation attempts, and a payment audit-log listener (`application.yaml:60-69`; `ReconcilePendingPaymentsService.java:148-183`; `PaymentAuditLogEventListener.java:21-61`).
- Mock gateways refuse to start under `prod` or `production` profiles (`MockGatewayConfig.java:33-64`).

## Suggested report work plan

1. Reproduce AUD-01 with PostgreSQL and record request, SQL/lock behavior, response, and final state.
2. Inspect the intended deployment boundary for AUD-02 and document the exact identity, authorization, and network controls.
3. Convert AUD-03 and AUD-04 into resilience scenarios: provider timeout after accepting a request, prolonged provider outage, and recovery after retry exhaustion.
4. Map findings to the case-study brief and course rubric. The brief has not yet been incorporated into this repository's evidence set.
5. Add test evidence, architecture/flow diagrams, risk treatment, and report conclusions only after the above validation.
