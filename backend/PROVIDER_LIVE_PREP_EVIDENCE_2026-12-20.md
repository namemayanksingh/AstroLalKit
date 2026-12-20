# Provider webhook + live payment prep evidence (2026-12-20)

## Automated local proof
- `backend/.venv/Scripts/python.exe -m pytest -q --disable-warnings --maxfail=1`: **17 passed**.
- Resend Svix webhook signature helper: valid signature accepted; bad signature and stale timestamp rejected.
- Resend event mapping: delivered, bounced, complained, delayed/retry.
- Razorpay raw-body HMAC helper: valid signature accepted; modified signature rejected.
- Live payment routes fail closed unless `LKL_ENABLE_LIVE_PAYMENTS=1`, `RAZORPAY_KEY_ID` begins `rzp_live_`, and both secret variables exist. Feature flag remains default/off; no live charge/send performed.
- Report PDF builder calls `private_storage.put_pdf`, records path/object key, SHA-256 and byte size. S3 mode uses private object PUT + AES256; no real bucket round-trip performed in this run.

## Code changes
- `backend/app.py`: Resend webhook state/idempotency handler, fix PostgreSQL recipient-column dispatch check, live Razorpay server order creation, Checkout signature + provider payment fetch validation, webhook signature/idempotency and refund entitlement revocation.
- `backend/provider_webhooks.py`: pure Resend Svix + Razorpay signature helpers/event map.
- `backend/test_provider_webhooks_live_gates.py`: signature, event-map, and live-off fail-closed tests.
- `backend/conftest.py`: pytest-only test flag before app import.
- `backend/migrations/001_initial_postgres.sql`: encrypted email recipient storage column.

## Not proven / owner-only
- Actual Resend send/domain verification and bounce delivery need verified sender domain + Railway secrets. No message sent.
- S3-compatible private bucket PUT/GET digest round-trip requires Railway bucket env/credentials. No object uploaded.
- Live Razorpay keys/webhook secret must be set by owner in Railway; live flag stays `0`. No real Checkout or refund API operation executed. Refund webhook revoke code exists; no live refund verification run.
- Frontend Checkout.js production integration and hosted live checkout E2E are not included in this commit; server endpoints return order/key data for integration.
