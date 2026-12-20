# Premium mobile verdict patch — 2026-12-20

User verdict: encoding and interactions passed; premium visual polish failed. Patch priority: fully closed Kundli SVG on mobile, heritage glass header/menu/cards, persistent dark theme, single-card mobile sample carousel, visible 44px checkbox, clearly disabled submit, native date/time affordances.

## Implemented
- Mobile hero chart paths/text now display fully without draw animation leaving a partially drawn chart; fixed 1:1 responsive SVG frame.
- Translucent heritage-glass sticky header with 22px blur/saturation; glass menu panel, chart frame, pricing/report/step/form cards; dark-mode glass palette.
- Dark theme persisted in localStorage; aria-pressed/label synchronized.
- Mobile sample carousel displays one card, with previous/next 44px buttons and status text; desktop keeps multi-page layout.
- Consent checkbox forced visible/native at 24px, with 12px gap and accessible text.
- Submit is disabled by default and receives explicit disabled styling, aria-disabled and explanatory title. This accurately reflects that secure intake is not connected; do not collect real birth data.
- Date/time inputs retain native calendar/clock affordances and 50px mobile control height, with light/dark color scheme support.

## Local QA
`merged-local-qa-fixed.cjs` passed 360, 390 and 1280 viewport checks, with no horizontal overflow/page errors. Tier tab, sample next, menu and theme interactions passed. Final interaction state verified: Mini ₹149, Sample 2/3, menu closed, dark mode true.

## Latest public preview
https://website-mtlux2g1f-namemayanksingh-2334.vercel.app
Vercel preview deployment READY; no production deploy. Mobile Chromium at 360 and 390: document/body widths match viewport; header computed blur(22px) saturate(1.65); Kundli SVG rendered widths 298px / 328px; checkbox 24px; submit disabled; carousel one visible card and single column. Theme persistence confirmed after reload in prior preview build; final build uses same JS patch.

## Screenshots (remote PC)
- `website\review-screenshots\premium-final-360-hero.png`
- `website\review-screenshots\premium-final-360-carousel.png`
- `website\review-screenshots\premium-final-360-form.png`
- `website\review-screenshots\premium-final-390-hero.png`
- `website\review-screenshots\premium-final-390-carousel.png`
- `website\review-screenshots\premium-final-390-form.png`

## Gate
Awaiting Mayank's physical phone verdict on the latest public preview. Browser emulation is not claimed as physical-device QA. Payment provider test-card paid-state/callback/entitlement/paid-PDF/refund proof remains separate and unverified; no real-money card activity performed by agent.
