# Website ↔ backend preview integration — 2026-12-20

## Latest public preview
https://website-8nqirwh51-namemayanksingh-2334.vercel.app
Account & reading demo: https://website-8nqirwh51-namemayanksingh-2334.vercel.app/account-demo.html

Preview deployment is Vercel READY; no production deployment. Website now includes a footer link to Account & reading demo.

## What was integrated
- New mobile-first `website/account-demo.html` connected to local test backend through temporary HTTPS Cloudflare tunnel.
- Simulated phone OTP request/verify with explicit test-only notice and no real SMS/WhatsApp send.
- Server-backed account session (HttpOnly cookie) and private empty profile creation.
- Consent-gated encrypted birth intake UI, chart/report build request.
- Backend rule-based help bot (prices/refunds/report process/privacy guardrails).
- Explicit opt-in simulated WhatsApp report-ready manifest + opt-out controls; external sending is disabled.
- Backend CORS allows HTTPS Vercel preview origins only and credentials; no wildcard credentials.
- Test-mode session cookie changed to SameSite=None + Secure so browser cross-site preview API calls can carry the session. Non-test mode remains SameSite=Lax.
- New backend `POST /api/profiles/create` creates owner-bound empty profile; no birth data until explicit consent.

## Verified
- Backend health HTTP 200, `test_mode=true`, `real_payment=false`, `real_otp=false`, `real_whatsapp=false`, `production_ready=false`.
- Public account-demo page loaded in 390px Chromium; backend health label displayed test mode and payment/WhatsApp off.
- Public preview browser integration test: simulated OTP request returned challenge and test code; verification succeeded with server-backed cookie; workspace unlocked; owner profile created; rule-based bot answered report-generation question with safe guardrails.
- Local backend test suite: 11 passed (1.01s).
- Preview-origin CORS headers verified from backend response, including Access-Control-Allow-Origin echo, credentials true, GET/POST/OPTIONS.

## Not yet claimed / blockers
- Full browser flow through consented intake → Skyfield chart → PDF report → WhatsApp manifest not completed as a single successful run. Report build fails closed on unapproved city coordinates, missing chart inputs or validation. This needs a fresh run with supported location and report builder evidence.
- WhatsApp remains simulated manifest only; no external message sent and no provider credentials connected.
- Payment is not verified paid; provider callback, paid entitlement, paid PDF download and refund remain unproven. Test checkout must be completed by Mayank with Razorpay test card 4111 1111 1111 1111; agent does not enter card or represent a synthetic paid state as proof.
- Local backend is reachable via temporary Cloudflare tunnel for preview QA; close tunnel and revoke fixture tokens only after test payment proof and final test evidence are collected, per requested sequence.
- Test demo is not production-ready and should not be used with real birth data.

## Current test checkout
Fresh public test checkout link/token was issued and opened in Edge; it is single-use and expires after 30 minutes. Token intentionally not written into this report. The public checkout endpoint is `/test-checkout` on the temporary tunnel.

## Fresh final deployment screenshots / QA
- `website\review-screenshots\integration-preview-360-home.png`
- `website\review-screenshots\integration-preview-360-account.png`
- `website\review-screenshots\integration-preview-390-home.png`
- `website\review-screenshots\integration-preview-390-account.png`
- Latest public preview home + account demo both at 360 and 390 CSS px: document and body scroll widths match viewport exactly; account page loads backend health HTTP 200, test mode true, real payment and WhatsApp false.
- Browser integration OTP/profile/bot flow passed once: challenge issued, simulated code verified, session established, profile created, bot responded. Repeated later smoke attempt hit the backend's intentional OTP request throttling, not a code regression.
- Full actual-reading/report/manifest browser sequence was attempted but not completed cleanly; do not overstate this. Next follow-up should use a fresh test phone/OTP challenge after rate window or an isolated QA fixture, and check intake + report builder + manifest separately.
