# Razorpay test provider proof — updated 2026-12-20

## Safety and environment
- Test mode only. No live payment keys were used. No secrets or secret values are included here.
- Created project Python 3.12 virtual environment at .venv and installed declared root and backend dependencies, including Flask, ReportLab, Skyfield and cryptography.
- Local Flask app launched at http://127.0.0.1:5057 (development server; local only).
- Test-only ready report fixture seeded for the existing authenticated test account; local PDF artifact exists.

## Evidence table
| Check | Result | Evidence |
|---|---|---|
| Dependencies | PASS | Python 3.12 venv and requirements installed |
| App health/auth | PASS | health 200; protected endpoints 401 unauthenticated; valid simulated OTP session 200; wrong/replayed OTP 401 |
| Provider order API (direct HTTPS) | PASS | Razorpay returned HTTP 200 for ₹149 / 14900 paise test order; provider order status created |
| App authenticated provider order route | PASS | POST /api/payments/razorpay/test-order returned HTTP 201; amount 14900 INR; provider order ID mapped (ID withheld) |
| Checkout page opened | PARTIAL | Local HTML opened through Edge; no automated DOM/screenshot confirmation available |
| Customer UPI/card payment completion | NOT PROVEN | No successful checkout callback/payment ID observed; no payment made |
| Checkout signature valid path | NOT PROVEN | Requires real Razorpay test payment callback and provider payment fetch |
| Checkout invalid signature rejected | PASS | verify-test-payment returned 401; order stayed unpaid |
| Webhook invalid HMAC rejected | PASS | Razorpay test webhook returned 401 for invalid signature |
| Provider-signed webhook delivery | NOT PROVEN | No provider-originated delivery / HTTPS callback confirmed |
| Synthetic webhook HMAC | PASS (simulator) | Earlier local fixture validated HMAC success, duplicate idempotency and refund revocation; not the Razorpay endpoint |
| Entitlement before payment | PASS | Owned test report download returned 402 before payment |
| Client forged order / bypass | PASS | Client-supplied report ID rejected (403); invalid signature cannot unlock |
| Entitlement unlock / report access after real payment | NOT PROVEN | No successful provider payment |
| Refund revocation | PASS (simulated only) | Local webhook simulator changed report status to revoked; not provider refund |
| Paid PDF download delivery | NOT PROVEN | Provider-paid state not reached in this session |

## Notes / limitations
- The pre-existing simulator test produced a 14900-paise local order; unsigned webhook denied; valid synthetic HMAC marked paid; duplicate event returned duplicate; refund event revoked report. The simulated paid report had no built PDF at that test path, so download returned 404 (artifact absent), not proof of delivered paid PDF.
- Report generation test built a private PDF (3 rules, 6 citations) in review-pending status; its download was not accessible as expected until proper ready/paid entitlement state.
- Full real checkout completion still requires a human to enter Razorpay's test UPI/card credentials in the visible Checkout UI. Do not use live credentials or real money.
- Provider webhook public delivery requires a reachable HTTPS callback configured in Razorpay dashboard; local-only server cannot receive a provider callback unless securely exposed through a temporary HTTPS tunnel.
- The standalone checkout page expects an authenticated browser session on the same origin/cookie context and a ready report ID. Its API endpoint is localhost:5057.

## Conclusion
Server-side Razorpay test order creation is proven both directly with provider HTTPS and via the authenticated app route. Security rejection paths are proven. The live test checkout payment, valid callback signature verification, post-payment PDF entitlement, and provider refund webhook remain unproven and are not represented as complete.


## Continuation update — 2026-12-20
- Reviewed the approved test fixture write result; fixture script was created successfully.
- Executed fixture script: owned test report record seeded and backing PDF exists.
- Authenticated app provider-order probe: HTTP 201, ₹149 / 14900 paise, provider order ID returned and withheld from this report.
- Started Flask local backend; GET /api/health returned HTTP 200.
- Opened the checkout HTML with Microsoft Edge launch command. The remote desktop tool did not provide visual/DOM confirmation; checkout launch is therefore recorded as attempted, not confirmed.
- Remaining provider payment steps need a successful human interaction with Razorpay's hosted test checkout UI (test UPI/card credentials), after which app callback verifies checkout HMAC and fetches payment state from Razorpay. No payment was completed in this session; all real-payment entitlement/refund assertions remain unproven.
