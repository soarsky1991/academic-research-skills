# SkillPay readiness gate

Current state: `BLOCKED_GATE` for paid activation.

Required before enabling `managed_delivery_audit/v1`:

- [ ] 30 days since public launch or 20 valid trials.
- [ ] At least 5 actionable feedback records.
- [ ] P0 = 0 and P1 = 0 in the latest Gauntlet receipt.
- [ ] SkillHub enterprise identity verified by readback.
- [ ] WeChat merchant binding verified by readback.
- [ ] Community publishing token and SkillPay service token are separate.
- [ ] X402 pre-order, cancellation, idempotency, timeout, and result return tested.
- [ ] Retention deletion test passed in the real runtime.
- [ ] Human approval of the displayed `CNY 19.90 / project audit` price card.
- [ ] One authorized test payment and refund/cancellation path reconciled.

The first 100 paid calls form a price-discovery cohort. Price changes are human
decisions and never occur automatically.
