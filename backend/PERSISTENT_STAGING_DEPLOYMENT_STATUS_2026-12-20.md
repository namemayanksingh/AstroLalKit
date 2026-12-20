# Persistent staging deployment status — 20 Dec 2026

## Prepared
- Docker runtime for Flask backend; Skyfield chart engine + DE440s ephemeris, cited rules database and approved city fixture included.
- Render Blueprint `../render.yaml` provisions a staging web service with a persistent 1GB private disk mounted at `/var/data`; SQLite DB, Fernet key and private report PDFs live under `LKL_DATA_DIR`.
- Test-only defaults: `LKL_TEST_MODE=1`, `LKL_COOKIE_SECURE=1`; real OTP and WhatsApp disabled.
- Managed environment variables: generated session secret; manually supply Fernet `LKL_DATA_KEY`, Razorpay test `KEY_ID`, `KEY_SECRET`, separate webhook secret. Never place values in Git or frontend bundle.
- CORS changed from broad `*.vercel.app` acceptance to exact `LKL_ALLOWED_ORIGINS` allowlist; API OPTIONS preflight handled and no wildcard credentials.
- Added CORS allow/deny + suffix-origin + preflight tests. Backend suite: 13 passed.
- Original vector celestial ornament added to landing hero, deployed on Vercel preview.
- Preview UI QA at 360px and 390px passes: no horizontal overflow, blur source rule, pricing blur, closed Kundli bounds, theme toggle + reload persistence, encoding, disclosure, CTA/FAQ/catalogue links, no browser console errors.

## Current public website preview
https://website-r9vdfbcns-namemayanksingh-2334.vercel.app

## Not deployed yet / blockers
- The AstroLalKit root is not a Git repository and Docker is not installed on the PC. Render Blueprint cannot deploy until this source is pushed to a private Git repository and Render is connected/authorized, or another persistent host is provisioned.
- Render secrets must be added in Render dashboard; the local `.env` is not copied to the image. Keep all provider secrets server-side.
- The static Vercel account workspace still points to a temporary Cloudflare tunnel by default; do not call the phone journey persistent or send a phone E2E link until it is changed to the actual Render backend URL and CORS/cookie behavior is verified.
- After backend service starts: verify `/api/health`, then OTP simulated → account/profile → consented intake → Skyfield free mini → create report → Razorpay test order and provider-confirmed test payment → signed private PDF download → opt-in WhatsApp simulated manifest + opt-out; family invite/accept/revoke; owner/outsider IDOR, expired link, invalid signature, refund revoke, disallowed CORS.
- No real money, SMS, WhatsApp, production deployment or public birth-data collection. Staging needs human review before any report is treated as customer-deliverable.
