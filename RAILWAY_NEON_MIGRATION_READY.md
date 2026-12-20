# Free Railway + Neon migration prep (staging only)

## Railway build fix pushed
Commit f702fed: root Dockerfile selected explicitly in railway.json; Python 3.12 slim, pip requirements install, non-root UID 10001, one Gunicorn worker, binds `$PORT`, `/api/health` configured. No deploy success verified yet.

## Environment variable names (values set only by Mayank in Railway)
- DATABASE_URL (Neon pooled or direct Postgres URL; prefer pooled app URL, direct for migration/backup)
- LKL_TEST_MODE=1
- LKL_COOKIE_SECURE=1
- LKL_SESSION_SECRET (random >=32 bytes)
- LKL_DATA_KEY (Fernet key; keep stable, rotate only with planned re-encryption)
- LKL_ALLOWED_ORIGINS (exact Vercel preview origin)
- RAZORPAY_KEY_ID (test key only, rzp_test_ prefix)
- RAZORPAY_KEY_SECRET (test secret)
- RAZORPAY_WEBHOOK_SECRET (test webhook secret)
- OTP_PROVIDER=simulated
- WHATSAPP_PROVIDER=simulated
- PDF_STORAGE_PROVIDER=private_bucket
- PDF_BUCKET_NAME (private bucket name)
- PDF_SIGNING_SECRET (random signing secret)

## Migration design
Use DATABASE_URL to select psycopg 3/Postgres; retain sqlite adapter only for local QA. Convert `?` placeholders to `%s` at adapter boundary, map `sqlite3.Row` to dict-like row mapping, support context-manager commit/rollback and `executescript` via ordered idempotent SQL migrations. PostgreSQL schema uses TEXT UUID keys, BYTEA encrypted birth fields, BIGINT timestamps, BOOLEAN flags, NUMERIC/INTEGER paise; webhook event ID UNIQUE/PRIMARY KEY. Use transaction-scoped row lock on orders during webhook entitlement updates; event insertion and entitlement update in one transaction, duplicate event returns 200, invalid amount/order does not entitle. Validate all route queries before cutover.

## Private PDF design
Do not use local filesystem as production source of truth. Upload PDF bytes to private bucket; DB stores object key, sha256, size, report/profile/owner, created time. Signed link expires in 15 minutes; API checks session, owner/family consent, report status and paid entitlement before signing. Bucket denies public access. Local filesystem storage allowed only in explicit local test mode.

## 512 MB validation plan
Run container under `docker run --memory=512m --memory-swap=512m`; load synthetic chart, Skyfield ephemeris and full PDF; record `/usr/bin/time -v` max RSS and exit status. One Gunicorn worker, load chart assets on demand, avoid multi-process cache duplication. Peak RSS must stay below 480 MiB with no OOM; trial 1GB is not proof. Docker not installed on current Windows workstation, so cloud runtime measurement remains pending.

## Cold-start / E2E checklist
Allow Railway sleep, time first health and second health separately; then simulated OTP request/verify, free mini, test order, signed synthetic webhook + duplicate replay, unpaid PDF request expects 402, paid test entitlement PDF download 200, refund/revoke and download 402, simulated WhatsApp manifest, frontend API CORS from preview. Use synthetic profile only, never live OTP/money/WhatsApp.

## Backup
Nightly `pg_dump --format=custom` to encrypted local archive + bucket object listing and checksums; restore into disposable local Postgres, compare row counts and sample checksums; retention 7 daily / 4 weekly, never log credentials or PII. Neon 6-hour restore window makes independent daily export necessary.

## Sales schedule
Existing sales-monitor daily_fetch_and_refresh.py currently configured for local API. Set staging base URL and sales-export token in Windows Task Scheduler secure environment/credential store; do not write token in script/log. Configure once endpoint responds and token has been set. Separate test and live output paths; staging test only.

## Status
Postgres adapter/schema, private bucket implementation, deployed RAM, cold-start, hosted webhook and phone E2E are not yet proven. No customer launch.
