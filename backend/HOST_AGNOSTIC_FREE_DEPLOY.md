# Lal Kitab Lens — Host-agnostic free staging / deploy prep

## Hosting decision
- No paid Render services or disks will be created.
- Prefer a free/trial Railway service only after Mayank approves the Railway account, terms, free/trial limits and any card/billing prompt. Trial credits are not a guaranteed permanently free production tier.
- Oracle Cloud Always Free is a production-preparation option, not assumed zero-effort: account verification, capacity availability, VM upkeep, backups, outbound/network policy and billing safeguards must be checked before provisioning. Do not create resources without approval.
- Do not describe any host as deployed until URL, TLS, health and API smoke tests have evidence.

## Container contract
- Root build context: repository root; Dockerfile `backend/Dockerfile`.
- Runtime command binds `0.0.0.0:${PORT:-10000}`. Host should supply PORT; fallback 10000 for local/container smoke tests.
- Health: `GET /api/health`.
- Data directory: `LKL_DATA_DIR` (mount durable volume at `/data` or host's equivalent; set env to actual mount path). Never store user birth profiles, generated private PDFs or SQLite/operational data in ephemeral container filesystem.

## Required server environment
- `PORT` (platform injected; default 10000)
- `LKL_TEST_MODE=1` for staging only
- `LKL_COOKIE_SECURE=1` behind HTTPS
- `LKL_DATA_DIR=/data` (or platform's durable volume path)
- `LKL_SESSION_SECRET` — cryptographically random, host secret store only
- `LKL_DATA_KEY` — encryption key, host secret store only; backup securely, never commit
- `LKL_ALLOWED_ORIGINS` — exact deployed frontend origin(s), comma separated
- `LKL_SALES_EXPORT_TOKEN` — private bearer token for backend sales export, server-side only
- Razorpay test credentials only if test checkout is configured: `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`. Use test keys in staging; live keys only after separate live approval.
- Live OTP/SMS and WhatsApp provider keys remain absent/disabled until explicit approval and provider verification.

## Persistence / backup
- Mount persistent storage at the configured `LKL_DATA_DIR`.
- Back up database, encrypted intake records, private report files and minimal audit metadata; exclude sessions, caches, logs with sensitive values and secrets.
- Prefer app's authenticated export/backup routines or a consistent DB snapshot; don't copy a live SQLite DB while writes are underway without a safe snapshot.
- Encrypt backups using a separate backup key; store away from host volume. Verify restore periodically. Document retention/deletion and key recovery.
- Sales export is operational summary data only; do not export raw birth data, phone numbers, report PDFs, auth tokens or secrets.

## Free/trial host launch checklist
1. Mayank approves chosen host/account and billing terms (no auto-provisioning).
2. Link private GitHub repository through provider's native OAuth; don't paste access tokens in chat.
3. Build root context using backend Dockerfile; configure service port and health route.
4. Configure environment variables in host's secret/env dashboard, not repo, frontend, Docker build args or logs.
5. Attach durable volume if the host offers it; if not, use managed DB/object storage before accepting persistent customer data.
6. Deploy test-only staging. Verify TLS, health, CORS, auth/session, encrypted persistence, private PDF ownership, expiring download and sales export token separation.
7. Frontend environment/config points to exact HTTPS backend URL. Run phone-sized E2E.
8. Keep live Razorpay, real OTP, WhatsApp outbound and production customer intake disabled until separate approval and compliance gates.

## Backup/export smoke test
- Check export endpoint without token -> 401.
- Test token -> 200, mode=test only; no PII or secrets in response.
- Check live request against test deployment -> 403.
- Verify backup exists, checksum, and a restore into isolated test directory.
- Never publish export or backup URLs; no long-lived public file links.

## Current status
Dockerfile is host-agnostic and uses dynamic PORT. This document is preparation, not evidence of cloud deployment. Railway account authorization and Oracle provisioning require Mayank's approval. Render paid resources are explicitly prohibited.
