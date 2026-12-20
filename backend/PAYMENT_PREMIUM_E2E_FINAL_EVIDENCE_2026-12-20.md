# Payment proof + premium preview + actual-reading integration — 20 Dec 2026 IST

## Razorpay test payment verification
- User-reported checkout: ₹149 Mini, 20 Dec 2026 16:58 IST, payment ID `pay_UEHhWZYKy5SJMT`.
- Direct Razorpay payment fetch: HTTP 200; entity=payment; amount=14900 paise; currency=INR; status=captured; captured=true; method=UPI; provider order=`order_UEHhK9xU2qzi9e`; description says test-only report checkout.
- Local DB mapped payment ID/order ID to internal Mini order, report `rzp-provider-proof-report`, amount ₹149, owner account. App order and report entitlement became paid.
- Owner-authenticated report download: HTTP 200, application/pdf, 3,532 bytes. Signed-link issue: HTTP 200, private URL, 900-sec expiry; signed-link PDF download HTTP 200, 3,532 bytes.
- **Checkout signature caveat:** Payment ID/order fetch and captured provider state are authoritative and confirmed. A raw Razorpay Checkout callback/signature value was not supplied or retained in this run, so the specific frontend callback HMAC is **not independently proven**. Provider webhook signature handling exists in app code and invalid signature path was earlier tested; no provider-originated signed webhook delivery was evidenced here.
- Full refund submitted directly to Razorpay test API: HTTP 200, refund ID `rfnd_UEHkQcTRcOuOmT`, amount 14900, initial status pending. Follow-up fetch: HTTP 200, status=processed. Payment fetch after refund: HTTP 200, status=refunded, captured=true.
- App order set refunded/refunded=1/provider_status=processed; report status revoked. Refund and entitlement revoke verified.
- No live money: test mode provider transaction only.

## Full synthetic actual-reading/report/WhatsApp flow
- Created owner-bound test profile HTTP 201.
- Consent-gated encrypted intake saved HTTP 200 using synthetic birth data (Delhi, India; not user data).
- Skyfield + NASA/JPL DE440s report build HTTP 201; 3 eligible source-rule matches, 6 source citations; PDF exists privately; status review-pending-private, unpaid and human review required.
- For WA manifest route QA only, a synthetic local paid flag was temporarily applied; opt-in manifest HTTP 200, status SIMULATED_QUEUED, external_send=false, signed link not generated. Opt-out HTTP 200. No WhatsApp message was sent.
- Synthetic report restored to review_pending after test. Do not treat synthetic manifest entitlement as provider-paid state.

## Website premium patch
- New preview READY: https://website-q09wqs2ax-namemayanksingh-2334.vercel.app
- Closed 12-house Kundli chart label/shape retained, removed erroneous Teva branding from chart center.
- Removed public account-demo footer link; excluded account-demo.html and bot-demo.html from Vercel deployment (both should 404 on this fresh preview).
- Added persistent light/dark preference in localStorage and theme aria state.
- Existing premium CSS retains heritage glass header/menu/cards, 22px blur/saturation, native date/time affordances, visible 24px consent checkbox, explicit disabled submit; intake stays disabled because secure customer intake is not launch-ready.
- Local QA: 360 and 390 CSS px both doc/body width equal viewport; interaction suite passed pricing tabs, carousel next, menu, theme; no JS errors. Local backend pytest: 12 passed.
- Fresh live preview Chromium QA 360/390: document/body width exactly viewport; chart SVG width 298px/328px; header blur(22px) saturate(1.65); checkbox 24px; submit disabled; demo footer link absent; account-demo route HTTP 404. Screenshots: `website/review-screenshots/premium-fix-360.png`, `premium-fix-390.png`.
- Dark-theme persistence test confirmed storage preference persists across reload; live QA captured light preference. Dark mode styling exists in CSS; physical iPhone review still not done.

## Tunnel and token cleanup
- Cloudflare tunnel process PID 26532 terminated after provider/payment and integration checks.
- The one-time fixture checkout token was consumed, single-use and not included in this evidence. Tunnel is closed; link no longer externally routes to backend.
- Backend remains local test-mode only: real OTP=false, real payment=false (app runtime config), real WhatsApp=false, production_ready=false. No real SMS/WhatsApp delivery or production release.

## Remaining proof boundary
- Payment status, paid PDF, provider refund processed, app entitlement revoked are verified.
- Checkout callback HMAC specific signature and provider-signed webhook receipt are not proven due missing raw callback/webhook payload.
- Actual chart/report builder succeeded only for synthetic supported-location test; the actual report is private review-pending, not production customer deliverable.
- WhatsApp remains manifest-only simulated, no external send.
