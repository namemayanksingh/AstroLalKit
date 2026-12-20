# Payment status first — 20 Dec 2026 IST

## Exact evidence available on this PC
- Local backend health endpoint `GET http://127.0.0.1:5057/api/health` returned HTTP 200 JSON: `test_mode=true`, `real_payment=false`, `production_ready=false`, `real_otp=false`, `real_whatsapp=false`.
- Existing fixture report `rzp-provider-proof-report` and a local PDF artifact are recorded in prior provider proof notes; this is test-fixture data, not a payment receipt.
- Authenticated provider-order probe previously returned HTTP 201 for ₹149 / 14900 paise and a Razorpay test order ID (withheld in evidence). Direct provider order API previously returned HTTP 200 with status `created`.
- Fresh unauthenticated attempt to call `POST /api/payments/razorpay/test-order` returned `Sign-in required` (expected auth barrier; no new order created in this probe).
- Existing provider evidence file explicitly records: no successful checkout callback/payment ID observed; callback signature valid path NOT PROVEN; provider-signed webhook delivery NOT PROVEN; post-payment entitlement NOT PROVEN; paid PDF delivery NOT PROVEN; provider refund NOT PROVEN.
- Simulator-only evidence: synthetic HMAC webhook can mark local fixture paid and simulated refund revokes entitlement; not a Razorpay payment/refund. Prior simulated paid PDF path returned 404 because that simulator fixture did not have the requested report artifact at the route path.

## Verdict
Payment is **NOT PROVEN PAID**; provider order creation is proven but payment status from Razorpay is not established. This report does not assert unpaid provider state because no provider payment fetch / actual checkout receipt was retrieved in this run. User retry needed via test checkout UI. No live transaction or refund attempted.

## Website public-preview evidence
- Public preview URL: https://lal-kitab-lens-public-preview.vercel.app (Vercel preview alias; project notes say SSO/password/trusted-IP protection disabled for this review deployment).
- Current preview homepage PowerShell request returned HTTP 200.
- Fresh Puppeteer mobile emulation (390 CSS px, 844px height, isMobile true, DSF 1) returned HTTP 200 for `/`, `/faq.html`, `/catalogue.html`, `/bot-demo.html`; document width 390 on each. Catalogue body scrollWidth 394; bot-demo body 374, while page document remains 390. These are existing public-preview routes.
- Screenshots saved to `website/review-screenshots/phone-review-390.png`, `phone-review-faq-390.png`, `phone-review-catalogue-390.png`, `phone-review-bot-demo-390.png`.
- Main homepage fresh local QA at 360, 390 and 1280 CSS px: viewport/document/body widths match exactly; no page errors; pricing tabs, sample carousel, menu and theme interactions all pass in DOM-driven check.
- Public preview screenshot / headless QA does not constitute Mayank's physical phone verdict. Need visual acceptance of encoding, completed Kundli draw, glass-like material, header/menu/dark/tabs/carousel/form on real device.

## Next required action
User should open the existing public preview on their phone and report visual issues/acceptance. For actual payment proof, retry hosted Razorpay test checkout with test card 4111 1111 1111 1111 only after using a fresh one-use checkout session token; then verify provider payment fetch, callback signature, entitlement, paid PDF and test refund before closing tunnel/revoking token.

## Fresh test checkout session issued
- Backend health confirms test mode. Local-only token endpoint returned HTTP 200 and issued a new 30-minute single-use fixture token, kept out of report files.
- Opened Edge to `http://127.0.0.1:5057/#<one-time-token>` on Mayank's PC. Checkout page itself is served by test-mode backend; token is in URL fragment and should be consumed by the page once. Do not share this local token externally; it is a local test session only.
- User can click Create test order & open Razorpay Checkout, select Mini ₹149 and use Razorpay test card `4111 1111 1111 1111` (expiry any future date, CVV any 3 digits, OTP/test authorization as shown in Razorpay test checkout). No live credentials/real money.
- Payment still awaits user interaction and verification; tunnel remains open from prior state.

## Public preview deployment and phone review packet — 20 Dec 2026
- Vercel deployment from the correct website directory completed successfully: READY preview `https://website-6aeiksyzc-namemayanksingh-2334.vercel.app`, deployment protection read-back `[]` (no deployment protection configured for this preview).
- Fresh public browser check: homepage HTTP 200, `charset=utf-8`, correct ₹ price rendering, CSS 390px viewport/document/body width all 390; no horizontal overflow. Homepage interaction assertions passed: tabs, sample carousel, menu and dark theme.
- Public FAQ and catalogue routes HTTP 200 and 390px document width. Catalogue body scrollWidth 394 but document is clipped to viewport 390; inspect this 4px internal overflow in real-phone review. `bot-demo.html` was excluded by `.vercelignore`, so on this fresh deployment it returns 404. Existing prior alias may have older page versions. Do not claim bot demo included in this new deployment.
- Screenshot packet generated from live deployed preview: `review-screenshots/deployed-{360,390}-{hero-kundli,sample-carousel,pricing-mini,intake-form,pricing-personal,menu-open,dark}.png`; additional `phone-review-deployed-home-390.png` and FAQ/catalogue/bot 390px screenshots.
- Requested real-phone review items remain user verdict: text/encoding, full Kundli chart draw to completion, premium/glass-like visual material, header/menu/dark/tier tabs/carousel/form layout and tap targets. Headless screenshots are not physical device proof.
- Vercel CLI was first run from the tool's default working directory by mistake, creating a separate `dist` deployment/project; the correct website deployment was then run explicitly with `--cwd` and verified READY. This stray deployment is not the AstroLalKit website preview; inspect/delete that separate Vercel project if unwanted. No changes to the existing production alias were made by the correct website preview deploy.
