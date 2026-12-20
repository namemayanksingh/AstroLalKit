# AstroLalKit staging progress evidence — 2026-12-20

## Verified

| Work item | Evidence | State |
|---|---|---|
| Railway backend deployment | Public root HTTP 200, `/api/health` HTTP 200, `/test-checkout` HTTP 200; latest deployment `d54cf4fd-5364-4225-bb82-0c8ac8703487` | PASS |
| Test/live gates | Health JSON `test_mode=true`, `real_otp=false`, `real_payment=false`, `real_whatsapp=false`, `production_ready=false` | PASS (staging safety) |
| Neon project | `AstroLalKit-staging`, PostgreSQL 17, Singapore; project `little-credit-66277991`, branch `br-steep-mouse-bipzizfh` | Provisioned |
| Neon migration | `001_initial_postgres`; 10 tables, indexes, schema version queried successfully | PASS (DB schema only; app not connected yet) |
| Neon private PDF bucket | `astrolalkit-private-reports`, private access level | Created; hosted object put/get through app credentials pending |
| Postgres adapter and migration runner | psycopg 3 adapter, idempotent migration script, sqlite local QA adapter | Code pushed; Railway `DATABASE_URL` not set |
| S3-compatible private PDF abstraction | private bucket upload/read/delete, SHA256, content length, DB object metadata | Code pushed; hosted app storage credentials pending |
| Hosted synthetic E2E | Railway API: simulated OTP/session, profile, encrypted consent intake, Skyfield free mini, private full report draft, review gate, test HMAC captured webhook, signed PDF download, opt-in WhatsApp manifest, simulated refund/revoke, PDF denial 402 | PASS; run via `backend/hosted_synthetic_e2e.py` |
| Mobile 360/390 responsive QA | account workspace no horizontal overflow; visible buttons and inputs >=44px; dark mode toggle; screenshots saved under `website/review-screenshots` | PASS local |
| Mobile hosted browser E2E | Vercel preview + Railway test API at 360px and 390px: simulated OTP/session, owner profile, encrypted intake, Skyfield mini, full report, staged paid HMAC webhook, private PDF, WhatsApp manifest, refund revoke/402 | PASS; `website/mobile_hosted_e2e.py` |
| Vercel preview | public preview `https://website-c5i6g92rl-namemayanksingh-2334.vercel.app`; `/account-demo.html` included; preview deployment only | READY |
| CORS | Railway staging allowlist updated for current preview origin; redeploy health 200 | PASS |
| Railway memory | CLI metric window after full E2E: current ~161 MB, max ~306 MB, average ~58 MB, configured limit 1024 MB | Observed under 1GB; 512MB constrained run not yet performed |
| Health request timing | post-deploy first 679ms, warm 314/272/260/273ms; service does not sleep, so true cold-start/sleep-wake not measured | Partial |
| Sales monitor schedule | Windows Task Scheduler `LalKitabLensSalesMonitor-TestDaily`, daily 07:30 IST, fetch + refresh script; fail-closed missing token check verified | Scheduled; token needed to fetch |
| Local backend tests | `pytest backend -q` | 13 passed |

## Mayank manual secret handoff — never paste secrets into chat

In Railway service AstroLalKit / production, set these in Variables using Neon console credentials:
- `DATABASE_URL` — Neon pooled connection string for project `AstroLalKit-staging`, database `astrolalkit`, role `astrolalkit_app`.
- `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` — scoped Neon storage credential values from Neon console.
- `AWS_ENDPOINT_URL_S3=https://br-steep-mouse-bipzizfh.storage.c-5.ap-southeast-1.aws.neon.tech`
- `AWS_REGION=ap-southeast-1`
- `LKL_PDF_BUCKET=astrolalkit-private-reports`
- `LKL_PDF_STORAGE_PROVIDER=s3`
- `LKL_DATA_KEY` — stable Fernet key generated locally; preserve backups, never rotate without re-encryption.
- `LKL_SESSION_SECRET` — random secret, 32+ bytes.
- Keep `LKL_TEST_MODE=1`, simulated OTP/WhatsApp, and Razorpay test-only keys while staging.

After setting secrets, redeploy Railway and run `python backend/migrate_postgres.py` with `DATABASE_URL` supplied only through secure environment, then hosted synthetic E2E. Do not launch or use live payments/OTP/WhatsApp.

## Next gates

1. Railway `DATABASE_URL` and Neon storage access variables set by owner; deploy with Postgres/private S3 active.
2. Confirm schema migration from deployed runner, not only Neon console direct SQL.
3. Repeat hosted E2E with Neon persistence and private object upload/download/revoke.
4. Complete public preview mobile browser flow (OTP, profile, intake, mini, report, paid test entitlement, PDF, manifest) and 360/390 screenshots.
5. Run 512MB memory constrained test; Railway current service limit is 1GB. Need a Linux container/SSH memory cap or suitable deployment plan.
6. Configure Windows user environment `LKL_SALES_EXPORT_TOKEN_TEST` securely; schedule currently runs 07:30 and refuses fetch without it. Live sales export remains blocked.
7. Confirm backups/restore and no customer launch until Mayank approves.
