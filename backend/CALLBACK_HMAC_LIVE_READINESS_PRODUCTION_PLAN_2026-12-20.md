# Callback HMAC evidence logging, live-readiness and production plan — 20 Dec 2026

## Preview
Latest READY preview (no production deploy): https://website-q09wqs2ax-namemayanksingh-2334.vercel.app

## Checkout callback signature evidence patch
- Added `POST /api/payments/razorpay-checkout-callback`.
- HMAC-SHA256 verify expected signature over `razorpay_order_id|razorpay_payment_id`, compare using constant-time `hmac.compare_digest`.
- Requires `RAZORPAY_KEY_SECRET` env; no hard-coded real key.
- On callback, log body SHA-256, masked order/payment ID tails, signature presence/length, timestamp and verified/invalid outcome. Never logs full signature or secret.
- Invalid HMAC test: HTTP 401; evidence says hmac_valid=false.
- Valid HMAC test: verified=true; returns 404 only because synthetic provider order deliberately isn't mapped. Confirms HMAC math/path.
- Callback route does not grant paid entitlement: it only binds the payment ID to a mapped provider order after signature verification. Provider fetch/webhook/capture verification must still confirm captured state.
- Test suite: 12 passed.
- Local backend health HTTP 200; test_mode=true, production_ready=false, real_otp/payment/WhatsApp=false.
- This route is implemented and testable locally, not exposed on a production webhook URL. No deployment done.

## Live-readiness checklist
### Blockers
- [ ] Replace simulated OTP with real SMS provider, challenge storage/TTL, rate limiting across workers, resend/attempt limits, session rotation/revocation and abuse monitoring.
- [ ] Production secrets via managed environment only: Flask session key, encryption key, Razorpay key ID/secret/webhook secret, OTP provider credentials. Remove local test fallbacks and rotate any exposed/test credentials.
- [ ] Deploy persistent encrypted DB with migrations, backups/restore drills, private report object storage, least-privilege access and audit retention.
- [ ] Approved city→coordinates/timezone resolver; deterministic chart calculation, edge cases, regression corpus and reproducibility checks.
- [ ] Source catalogue/rules versioning and source citations; human review process, report content validation and disclaimer/consumer policy review.
- [ ] Production payment: create provider order server-side, amount/tier/report ownership binding, signature verification, provider payment fetch, signed webhook verification, idempotency and replay protection.
- [ ] Entitlement state machine: order/payment/refund statuses reconciled, race-safe updates, refund revokes downloads, chargeback/admin audit and retry queue.
- [ ] Secure private PDF: no public bucket, short-lived signed URLs, ownership/entitlement check at mint and download, path traversal tests, malware/metadata handling, expiry and revocation.
- [ ] WhatsApp provider integration only after opt-in, template approval, consent evidence, opt-out suppression, delivery/status webhook, retries, privacy-safe payload and no birth details in message.
- [ ] Privacy: data minimisation, retention/deletion/export, consent versioning, breach procedure, privacy notice and India DPDP review with counsel.
- [ ] Security: CSRF/origin policy, CORS allowlist, CSP, TLS, cookie settings, session expiry, rate limits, secrets scanning, dependency scanning, structured redacted logs, alerting and incident response.
- [ ] Mobile/desktop accessibility, 360/390/large viewport QA, keyboard/screen reader, reduced motion, dark mode, performance, production smoke and rollback rehearsal.
- [ ] Operational readiness: uptime monitoring, error tracking, backups, support/refund handling, vendor contracts, data processing map, staging and release sign-off.

## Security test plan
- Auth/OTP: invalid, expired, reused code; brute force; resend flood; phone enumeration; session fixation; logout-all; cookie flags.
- Access/IDOR: other owner's profile/report/download; family role view vs edit; revoked member; guessed IDs; signed-link user/report mismatch.
- Intake: missing/false consent; invalid dates/times; oversized input; HTML/SQL injection; encrypted at rest; logs don't expose birth info.
- Payment: tier amount tamper; order/report/user mismatch; wrong key/secret; invalid checkout HMAC; malformed IDs; paid state without provider fetch; webhook bad signature; duplicate event; replay; out-of-order paid/refund; refund partial/full; chargeback; race conditions.
- PDF: unpaid 402; revoked 402; unauthorized 404/403; expired/altered token; traversal; symlink; wrong file path; private storage and cache headers.
- WhatsApp: no consent means no send; opt-out blocks queued/retried messages; template injection; duplicate delivery; webhook authentication; message contains no birth details.
- API/UI: CORS disallowed origin; CSRF; XSS; CSP; content-type/size; rate limit; dependency CVEs; secrets in bundle/source maps; error/log redaction.
- Run pytest + independent staging smoke + external penetration test before production.

## Production deployment and webhook plan (not executed)
1. Separate production Vercel website project/environment; retain current preview for review.
2. Provision managed backend host with HTTPS, persistent DB and private object storage; avoid local Flask/tunnel in production.
3. Set secrets in provider vault/env; run migrations and health/readiness check.
4. Add Razorpay production webhook endpoint e.g. `https://api.lalkitablens.com/api/payments/razorpay-webhook` (domain placeholder; configure only after owned DNS/backend chosen).
5. Verify Razorpay webhook HMAC on exact raw request body using dedicated webhook secret; log body hash/event ID/masked IDs/signature result; reject invalid signatures. Use unique event ID, idempotent transaction and reconcile payment status with provider API.
6. Checkout callback route is browser-return proof only, not payment source of truth. Backend create-order and provider fetch + webhook are authority.
7. Subscribe only needed events (payment captured/failed, refund processed/failed; exact event names confirm in Razorpay dashboard/docs at setup). Add delivery retry and dead-letter monitoring.
8. Staging test keys/webhook first; run callback, webhook, duplicate, refund, revoked download tests. Validate 3DS/UPI return flow, mobile, cookies and CORS.
9. Mayank reviews staging evidence and explicitly approves production release. Then deploy production website/backend and run smoke test, with rollback plan ready.

## Approval boundary
No production deployment, live payment keys/charges, real WhatsApp sends, or external customer birth-data intake performed. Await Mayank's explicit approval before those actions.
