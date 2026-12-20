# Razorpay Test Integration — Build Evidence
Date: 20 Dec 2026 (IST)
Project: `C:\Users\Mayank\Desktop\AstroLalKitab`

## Implementation added
- Backend routes in `backend/app.py`: `POST /api/payments/razorpay/test-order`, `POST /api/payments/razorpay/verify-test-payment`, `POST /api/payments/razorpay/test-webhook`.
- Server-owned plan price/currency; order requires authenticated owner and report in ready state.
- Razorpay REST order creation uses local test Key ID/Secret through environment only; no credential literals in source.
- Checkout signature HMAC verification, then provider API payment lookup to confirm matching order, amount, INR currency and payment status before granting report entitlement.
- Webhook validates HMAC signature over raw request body, maps provider order to internal order, checks amount/currency/status, stores event IDs for duplicate handling, and updates payment/refund/failure state.
- Browser test harness: `website/razorpay-test-checkout.html`; it calls server order endpoint, opens Razorpay Checkout.js, posts callback values to server verification, and displays server response. Clearly labelled TEST ONLY.
- Environment template: `backend/.env.example`; local env files added to root `.gitignore`.

## Local proof run
- `python -m py_compile app.py`: PASS.
- Existing payment simulator suite: test order creation PASS; unpaid report access blocked (402); synthetic signed webhook paid transition PASS; duplicate event idempotency PASS; refund transition revokes entitlement PASS. PDF download after synthetic payment was 404 because test fixture intentionally points to a nonexistent artifact.
- Signed link tests: valid download PASS; tampered token 403; revoked entitlement 402.
- Family/ownership tests: owner/member permissions PASS; outsider 401; missing consent 400; revoked member access 403.
- Client-supplied fake report order rejected 403; unsigned webhook rejected 401.

## Provider-backed test status
BLOCKED / NOT RUN: `backend/.env` is currently absent. Presence check returned false for the local environment file. No provider order/checkout/webhook request has been made; no money moved. The test credentials were provided in chat, not confirmed locally in the ignored `.env` file. Do not paste secrets into command lines or logs.

## Required local config
Copy `backend/.env.example` to `backend/.env`, fill in the Razorpay test Key ID and Secret, and set a separate webhook signing secret in the Razorpay test dashboard matching `RAZORPAY_WEBHOOK_SECRET`. Do not commit `.env`. Rotate the Key Secret shared in chat before continuing, then use the replacement only locally.

## Important limitations / launch gate
- The browser checkout harness requires a local authenticated session and a ready owned report; the present app still uses simulated OTP and lacks a production login UI.
- Provider order creation can be tested after env configuration. Checkout, captured payment verification and provider webhook require Razorpay dashboard test flow plus a separately configured webhook endpoint/secret.
- Local API is development-only, bound to loopback; not deployed or publicly reachable for Razorpay webhook delivery. Webhook test needs local fixture or secure test tunnel, then verify signature and event.
- Test mode only. Live payment, production deployment, legal/security review and live key use remain disabled.
