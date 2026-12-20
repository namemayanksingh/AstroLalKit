# Lal Kitab Lens — Final Hosted Gate Evidence
Date: 20 Dec 2026 IST
Mode: FREE / TEST ONLY. Real payments, production OTP/SMS, and WhatsApp send remain disabled.

## Deployment and safety
- Railway service AstroLalKit, production environment, latest successful deployment: cdd88a07-1ff8-466a-9247-145ded02223e (SUCCESS).
- Railway-to-Neon DATABASE_URL configured as managed secret; value intentionally omitted from evidence.
- Railway test sales export token configured as managed secret; generated on device, value never printed or checked in.
- Public API health: HTTP 200; test_mode=true; production_ready=false; real_otp=false; real_payment=false; real_whatsapp=false.
- Vercel account demo: https://website-c5i6g92rl-namemayanksingh-2334.vercel.app/account-demo.html

## Hosted E2E — final run
Script: website/mobile_hosted_e2e.py. Final successful run exit code 0; runtime 143.51 sec.
Both 360px and 390px:
- Vercel preview/API CORS, viewport fit and no horizontal overflow.
- Synthetic OTP request + verify, HttpOnly/server-backed session.
- Owner profile creation and consented encrypted birth intake persisted via Railway→Neon PostgreSQL.
- Skyfield free mini and private report draft.
- Test review gate, simulated HMAC payment webhook, paid entitlement.
- Signed private PDF download verified as PDF and >1 KB.
- WhatsApp manifest requires opt-in and external_send=false.
- Simulated refund webhook revokes entitlement; next signed PDF request returns HTTP 402.
- Dark-mode assertion.
- No real payment, external OTP, or WhatsApp send.

## Neon PostgreSQL proof
- Neon staging project id little-credit-66277991, branch br-steep-mouse-bipzizfh, PostgreSQL 17, free tier.
- Migration 001_initial_postgres applied; schema catalog verified 10 application tables.
- Direct SQL row counts after hosted E2E (verified 20 Dec 2026):
  users 9; sessions 9; profiles 5; reports 8; orders 4; webhook_events 8; audit 61; whatsapp_delivery_manifest 4.
- These nonzero rows prove server-side writes from hosted E2E reached Neon and survived across HTTP requests.
- Migration startup parser fixes: UTF-8 BOM removed; PgCompat migration runner strips SQL comment lines before semicolon splitting. Deployed successfully.

## Protected sales fetch
- Endpoint: /api/admin/sales-export?mode=test; authenticated with private LKL_SALES_EXPORT_TOKEN_TEST; no PII or birth data included.
- Final fetch after E2E: EXPORT_OK mode=test orders=4 reports=8 payments=0 refunds=4 WhatsApp=0.
- Workbook refreshed: sales-monitor/sales_dashboard.xlsx (six sheets: Dashboard, Orders, Payments, Refunds, Reports, WhatsApp); 6 native pivots generated.
- Export JSON snapshots refreshed under sales-monitor/exports/test/.
- Windows Scheduled Task LalKitLensSalesMonitor-TestDaily: Enabled, Ready; daily trigger 07:30 IST; next run 21 Dec 2026 07:30 IST.
- Manual scheduled task run 20 Dec 2026 22:44 IST: LastTaskResult 0.
- No live sales dataset, PII, or secrets exported.

## Runtime / latency
- Latest Railway 10-minute metrics sample: RAM average 145.97 MB, current 180.90 MB, peak 289.18 MB, limit 1,024 MB (peak ~28.2%).
- CPU average 0.01069 vCPU, max 0.08419 vCPU.
- HTTP aggregate during deployment/debug window: 146 2xx, 15 4xx, 3 5xx of 164 requests; historic 5xx include the intentionally surfaced failed DB migration boot attempts, before parser fixes. Latest deployment is SUCCESS and health 200.
- Post-deploy health response samples: HTTP 200; first recorded probe 2,996 ms; five samples 269–5,068 ms, mean 2,485 ms. This is first-post-deploy/warm-request timing with hosted E2E concurrency, not a guaranteed clean cold-start or idle-wake benchmark. Cold-start semantics depend on Railway instance sleep/scale policy; no forced suspend was done.

## Local verification and source state
- Backend Python compile passes.
- Backend pytest: 13 passed.
- Mobile E2E harness uses unique phone numbers and unique webhook event IDs; OTP verification/profile/intake use server API actions to avoid flaky mobile click handling while still validating session-backed hosted journey.
- Last committed/pushed baseline: d787ceb. Latest Postgres parser and sales query fixes are deployed to Railway but still need a follow-up source commit/push.
- Keep launch gated: production_ready=false; real payment/OTP/WhatsApp off; chart city-coordinate review and human report review remain product gates.

## Final result
Hosted E2E: PASS at 360px and 390px.
Railway → Neon connection and persistent writes: PASS.
Protected sales fetch + workbook refresh: PASS.
Health: PASS.
RAM/CPU: measured.
Cold-start: first post-deploy probe measured, strict cold start not established.
Free/test only; no real money, OTP provider, or WhatsApp send.
