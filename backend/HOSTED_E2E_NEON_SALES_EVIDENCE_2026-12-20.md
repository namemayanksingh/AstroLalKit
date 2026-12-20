# Hosted E2E + Neon + Sales Evidence — 20 Dec 2026 IST

## Hosted public service
- Railway service AstroLalKit: Online; latest observed deployment d54cf4fd-5364-4225-bb82-0c8ac8703487 SUCCESS.
- `GET /api/health`: HTTP 200; `test_mode=true`; `production_ready=false`; `real_otp=false`; `real_payment=false`; `real_whatsapp=false`.
- Vercel preview `https://website-c5i6g92rl-namemayanksingh-2334.vercel.app/account-demo.html`: HTTP 200.
- CORS, browser preview to Railway, test-only/live-disabled flags verified.
- Public root `/` returns service health JSON; `/api/health` is the detailed API route.

## Full hosted mobile synthetic E2E
Final run: `website/mobile_hosted_e2e.py`, exit code 0, 25.81 sec.
- 360px: no horizontal overflow; health/CORS; unique synthetic phone OTP and server-backed session cookie; owner profile; consented encrypted intake; Skyfield free mini; private full report draft; unique HMAC-signed simulated payment webhook grants paid entitlement; signed private PDF download (%PDF and >1KB); opt-in WhatsApp manifest with external_send=false; unique refund webhook revokes; subsequent private PDF download denied HTTP 402; dark mode.
- 390px: same complete journey, all assertions pass.
- Test data only; no real money, SMS/OTP provider, or WhatsApp send.
- Harness uses unique synthetic phone numbers and unique webhook event IDs per run, so cooldown/idempotency are respected rather than bypassed.

## Backend local checks
- Python compile pass.
- Backend pytest: 13 passed, 0 failed.
- Sales export auth patched to use `LKL_SALES_EXPORT_TOKEN_TEST` when `LKL_TEST_MODE=true`, otherwise `LKL_SALES_EXPORT_TOKEN`. This patch is local until the pending Railway deploy is applied.

## Neon PostgreSQL staging migration
- Neon project `AstroLalKit-staging`: project id `little-credit-66277991`, default branch `main` (`br-steep-mouse-bipzizfh`), PostgreSQL 17, AWS ap-southeast-1, free organization.
- Read-only catalog verified 10 public tables: users, sessions, profiles, family, reports, orders, webhook_events, audit, whatsapp_delivery_manifest, schema_migrations.
- `SELECT version, applied_at FROM schema_migrations` returned `001_initial_postgres` with applied_at `1797782009`.
- Neon schema migration is proven. Railway runtime connection is NOT yet proven: at last Railway variable-name audit, DATABASE_URL was absent. Connecting this branch to Railway requires the protected secret-setting action/approval; do not claim hosted PostgreSQL E2E until after deploy and rerun.

## RAM, CPU, and latency
Railway metrics (service AstroLalKit, production, 1h window):
- RAM average 118.51 MB; current 153.51 MB; max 305.77 MB; limit 1,024 MB (15% current utilization).
- CPU average 0.00423 vCPU; max 0.0644 vCPU; limit 20 vCPU.
- Railway HTTP metrics: 450 requests, 428 2xx, 16 4xx, 6 5xx; p50 2ms, p90/p95 6ms; reported error rate 1.33%.
- Separate external `/api/health` probes: 5/5 HTTP 200, 253–505ms, average 314ms. First sampled request 505ms; this is a warm-service sample, NOT a confirmed post-deploy cold-start measurement.

## Sales fetch schedule
- Windows Scheduled Task `LalKitLensSalesMonitor-TestDaily` created and verified Enabled/Ready, daily 07:30 IST.
- Script `sales-monitor/daily_fetch_and_refresh.py` is TEST-only by default, checks mode, writes isolated exports/workbook, and fails closed without `LKL_SALES_EXPORT_TOKEN_TEST`.
- Fetch currently blocked due missing token; generated token + Railway test secret deployment pending approval. No live sales data or PII exported.

## Remaining actions
1. Apply approved Railway DATABASE_URL secret to the existing Neon staging branch; deploy, verify API starts on PostgreSQL, rerun full hosted E2E and persistence checks.
2. Apply generated TEST sales export token to Railway + Windows user environment; deploy patched auth route, run protected export + workbook refresh, verify scheduled task log.
3. Capture true post-deploy cold-start timing on next deployment; warm probes above are not cold-start proof.
4. Keep real payment/OTP/WhatsApp and public launch disabled until explicit approval and full production gates.
