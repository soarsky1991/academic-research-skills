# Managed delivery audit routing

Contract: `managed_delivery_audit/v1` in the product commercialization layer.

## Preflight order

1. Confirm the user explicitly requested the managed path.
2. Validate material class and prohibited-input flags before payment.
3. Enforce 30 sources, 12 figures, 30 report pages, and one project per call.
4. Require a unique idempotency key.
5. Require verified enterprise identity, merchant binding, runtime, price card,
   retention policy, and action-time payment authorization.
6. Execute only after payment state is `AUTHORIZED`.
7. Return traceability, evidence-class, figure-quality, report-integrity,
   privacy, limitations, artifact hashes, and a signed receipt.

`CANCELLED`, `FAILED`, duplicate, timeout, or boundary violation never becomes a
paid successful run. Do not claim deletion or billing behavior from a local
fixture; those remain `NOT_VERIFIED` until a real managed runtime proves them.
