# Lal Kitab Lens — server-side pipeline build evidence
Date: 20 Dec 2026 IST
Workspace: `C:\Users\Mayank\Desktop\AstroLalKitab`

## Stage 1 — Local API, encrypted intake, actual chart + cited PDF
**Implemented locally:** Flask API (`app.py`), SQLite local test store, Fernet encryption for birth intake/phone, local key file in `backend_private` with restrictive file mode, Skyfield chart import, approved city coordinate fixture (Delhi/Noida/Gurugram), source-gated report builder (`build_actual_report.py`), ReportLab PDF under private `backend_private/reports`, signed time-limited report link (15 min), authenticated owner/member download, entitlement gate, audit records, explicit deletion endpoint.
**Proof:** Python compile/import passes; synthetic intake stored encrypted; report generator produced a private PDF from Skyfield/JPL DE440s with 3 matched page-located rule summaries and 6 source citations in one synthetic chart run. Paid report download denied while unpaid (402). Signed link test: issue 200/900s; download 200 for synthetic paid file; tampered token 403; after entitlement revocation 402.
**Limitations:** city fixture coordinates/timezones need validated production geocoder + DST/ambiguous-city handling. Existing chart engine uses a linear Lahiri approximation and its own ascendant conventions; accuracy verification against independent almanac/validated chart set remains needed. The 36 source rules are Hindi transliteration summaries; Urdu wording/translation not independently collated; commercial rights clearance pending. Human review is required; no LLM-generated doctrine. Full Rin taxonomy, Pakka Ghar, aspect rules and remedy content not applied. Actual report builder is locally callable and integrated with API, but user intake endpoint returns encrypted intake only; report-build endpoint uses the approved city fixture and fails closed when city not found.

## Stage 2 — Server-side auth / family
**Implemented locally:** server-generated simulated OTP challenge, 10-minute expiry, one-use code, 5 attempts per challenge/phone window, resend cooldown 45 sec, IP/phone request rate caps; no provider send. Phone identity hashed for lookup and encrypted at rest. Account is created on first successful test verification. SQLite server-side sessions, HttpOnly Flask session cookie, session listing, logout-all revoke. Optional password and PIN hashes use scrypt. Family invitation stores hashed phone + owner/role; invitee must sign in with the matching verified phone and explicitly consent; owner can revoke. Role and profile ownership checked on profile/intake/report routes. Audit events.
**Proof:** test OTP request 200 / wrong code 401 / correct code 200 / session listing 200 / replay 401. Family: invite 200, invitee OTP 200, missing consent 400, accepted with consent 200, member and owner access 200, outsider 401, owner revoke 200, member intake after revoke 403.
**Limitations:** simulated OTP is displayed only in local test mode; no WhatsApp API templates, SMS fallback provider, phone delivery or provider callbacks. Production needs Redis/database-backed distributed rate limits, CSRF protection, cookie secure mode, session/device management UX, challenge persistence/replay hardening, phone/account recovery policy and monitoring. Password breach/common-password screening not connected. PIN needs device binding and stronger lockout policy. WebAuthn/passkeys/Face ID/fingerprint are design only: browser/OS platform authenticators can store passkeys and biometric unlock stays on device; website gets a WebAuthn assertion, not biometric data. Supported OS/browser matrix and real device QA pending.

## Stage 3 — Payment test entitlement simulator
**Implemented locally:** server-owned catalog ₹149/₹799 stored as INR paise, order creation restricted to ready reports owned by signed-in user, HMAC-SHA256 synthetic webhook simulator, event-ID dedupe, paid/refunded state updates, report entitlement, revocation on refund, private download requires server entitlement, signed links re-check current entitlement. No Razorpay API keys detected/configured; no hosted checkout invoked.
**Proof:** invalid unsigned webhook 401; client-made fake report order 403; unpaid download 402; valid synthetic HMAC event 200; duplicate event returns duplicate=true; refund event 200; report status becomes revoked; signed-link revocation denied (402).
**Limitations:** this is local simulator, not Razorpay test-mode proof. No Razorpay order API, hosted UPI checkout, raw provider webhook signature verification, reconciliation job, provider event contract, refund API or settlement check. Synthetic test order/fixture is not real payment. Do not launch/charge until provider test credentials, integration and approval.

## Stage 4 — Bot / WhatsApp simulation
**Implemented locally:** protected rule-based process/pricing/privacy bot route with non-invention, no professional advice, no guarantees, support escalation fallback. WhatsApp manifest route requires owned paid report and explicit opt-in; reports queued as SIMULATED_QUEUED with template identifier and opt-out route. No actual send.
**Limitations:** guided intake/payment/report conversation not yet connected to actual session state or report build; template provider, consent ledger, delivery callbacks, link signer handoff, email fallback and opt-out enforcement across provider remain to implement. Do not send messages.

## Stage 5 — Public preview + mobile evidence
A Vercel preview deployment was created, not production. Latest public preview link is reported in the root checkpoint. Public QA used Puppeteer viewport widths 360, 390 and 1280; HTTP 200/304, viewport width equals document/body scroll width, UTF-8 encoding, correct initial ₹149 and ₹799 badge, no JS page errors on 390/1280. Pricing tabs, carousel, menu and theme toggles ran. A 404 resource was observed at 360 in earlier QA; favicon SVG was then added and redeployed, but final post-favicon resource error count needs recheck. 390/desktop got 304 due cache; 304 is a valid cached response, not failure. Screenshots captured under `website\review-screenshots\merged-public-360.png`, `merged-public-390.png`, `merged-public-1280.png`, and 390 interaction screenshot.
**Not done:** physical phone review, throttled Android glass-performance test, final post-favicon QA, final visual review of screenshots. Browser emulation is not phone proof.

## Compliance / gate matrix
| Requirement | State | Evidence / caveat |
|---|---|---|
| Local API | Implemented/tested | Flask local API; dev server only |
| Birth intake encrypted | Implemented/tested | Fernet local SQLite; retention/backups policy pending |
| Server-side Skyfield | Implemented/tested | chart_engine + DE440s; chart independent validation pending |
| Cited rule interpretation | Implemented/tested | 36 page-located paraphrases; 3 matched in synthetic run; rights/Urdu collate pending |
| Private PDF | Implemented/tested | ReportLab in backend private storage; report remains unpaid |
| Signed expiry links | Implemented/tested | 900s itsdangerous token; rechecks current entitlement |
| Ownership/IDOR | Tested partial | owner/member/outsider/revoked tests; broader endpoint fuzzing pending |
| OTP | Simulated/tested | no real provider delivery |
| Family roles/consent/revoke | Implemented/tested | test flows; view-only/report share edge cases need broader suite |
| Password/PIN | Hash implementation | scrypt; recovery/breach check/lockout UX pending |
| Passkey/biometric | Design only | WebAuthn matrix and real-device QA pending |
| Razorpay | Not connected | no keys; webhook simulator only |
| HMAC/dedupe/refund entitlement | Synthetic/tested | not Razorpay signature or reconciliation proof |
| Bot | Local rule-based test | not customer connected |
| WhatsApp | Simulated manifest | no provider send, consent delivery ledger incomplete |
| DPDP deletion | API stub implemented | app-record clear/revoke; backup retention/export/consent ledger legal review pending |
| Public preview | Deployed | no production launch |
| 360/390/desktop | Browser-emulated | no physical-phone proof |
| No real OTP/messages/money | PASS | no external messages or real payment action |

## Current gate
Local backend prototype: PARTIAL / TEST ONLY.
Actual chart + source-cited private PDF generation: demonstrated with synthetic test profile.
Customer production intake, account security, payment, report delivery, WhatsApp: NOT READY.
Public preview: deployed; customer birth intake button is disabled until secure backend integration is completed.
No real OTP, WhatsApp/SMS, payment or production launch occurred.
