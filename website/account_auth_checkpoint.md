# Account & Family Auth — implementation checkpoint
Date: 20 Dec 2026
Workspace: C:\Users\Mayank\Desktop\AstroLalKitab\website

## Created local artefacts
- account.html — mobile-first premium heritage account + family flow concept; accessible labels, OTP entry, simulated demo code, security-method design panel, family invite/role/revoke UI, security threat matrix.
- account.css — cream/maroon/antique-gold theme, glass-like opaque header treatment, responsive layouts, 360/390px breakpoints, 44px+ controls, reduced-motion fallback.
- account.js — client-only simulated phone validation, locally generated six-digit demo code, five-try demo lock, fake verification, family invite list, role selection, revoke, logout-all/reset controls. Does not send messages or create server accounts.
- Homepage nav now links to Account page.
- Account route is linked locally, but no deployment performed in this checkpoint.

## Simulated flow intended
Phone number -> locally displayed test OTP -> code verify -> welcome/account screen -> fictional family phone invite -> role choice -> revoke invite / logout-all / demo reset.
No WhatsApp API, SMS gateway, credentials, OTP provider, real phone verification, real birth data, payment or production account persistence is configured.

## Auth design documented in UI
- Official WhatsApp Business API/template primary, SMS fallback; challenge expiry 5–10 minutes, single use, attempt caps, resend cooldown, number/IP/device rate limits, replay controls.
- First successful verify creates account; secure server sessions, device/session inventory, logout everywhere.
- Family owner invites phone; member independently verifies and consents; owner/member/view-only roles, separate profile/report ownership, shared or separate payments, removal/revocation and audit events.
- Optional password with Argon2id/scrypt hashing and common/breached-password checks.
- Six-digit quick PIN with salted password-grade hash, device binding, lockout/backoff.
- WebAuthn/passkey platform authentication where supported; Face ID/fingerprint never sent to website; OTP/PIN recovery fallback.
- Profile-level encryption, minimal retention, per-member DPDP consent/deletion, masked analytics, server secrets only.

## Not implemented / cannot claim secure
- Backend API/database, verified phone account creation, real WhatsApp/SMS OTP, OTP provider template approval, secure server session cookies, device management, passkeys, password/PIN credential stores, real family membership, server-side role/ownership enforcement, per-profile encryption, DPDP deletion workflow, audit logging, recovery and support workflows are not implemented.
- No real IDOR, brute-force, replay, session hijack, OTP expiry or privacy tests against a backend were possible. Threat matrix is design only.
- Browser automation script creation was blocked by tool safety checks; no end-to-end browser test run or screenshots are claimed for account page in this report.
- Static front-end controls can be altered by a user and are not security boundaries. Never enter real birth data or phone numbers.
- 360/390 screenshots and interaction evidence remain pending for this new page; local desktop preview only at this checkpoint.
- No deployment, OTP send, payment, launch or external action occurred.

## Acceptance status
Account UI concept + simulated local OTP/family interactions: created.
Production account/security: NOT IMPLEMENTED.
Evidence: report and source files only; no backend security proof.
