# Website QA execution — 20 Dec 2026

## Fresh local check run
- Local static homepage opened in headless Chromium at explicitly set CSS viewports 360px, 390px, and 1280px.
- At 360px: innerWidth=360, document scrollWidth=360, body scrollWidth=360.
- At 390px: innerWidth=390, document scrollWidth=390, body scrollWidth=390.
- At 1280px: test run was started but interaction portion failed due to a test harness ReferenceError; no 1280px pass is claimed.
- Fresh 390px DOM interaction run passed: Personalised tier tab, Mini tier tab, sample carousel next, menu toggle, dark theme toggle all executed. Final state: price ₹149 one-time, sample 2 of 3, menu aria-expanded=false after toggling, dark-mode=true.
- No page exception was logged in the viewport check at 360/390.

## Existing QA harness defect found
- merged-local-qa.cjs labels pages as 360/390/1280 but creates pages without setting viewport; Chromium reports 800px for every case. Therefore its viewport claims are invalid until fixed.
- Its direct Puppeteer click on #tabFull is intercepted by an SVG overlay (Node is covered by svg). A DOM-triggered click works in the fresh interaction run above; physical pointer usability still needs a coordinate/accessibility review.

## Scope and blockers
- This is local frontend smoke evidence only. It is not physical phone acceptance, payment proof, entitlement proof, PDF delivery proof, refund proof, or production launch approval.
- No deployment, external send, real payment, or live transaction performed.

## Fixed QA harness rerun
- Created `merged-local-qa-fixed.cjs` with explicit `page.setViewport()` and DOM-based interaction triggers to avoid SVG-covered pointer clicks in automation.
- Full run completed with exit code 0 at 360, 390, and 1280 CSS px. All viewport widths exactly matched document/body scroll widths; no page errors logged.
- 390px interactions: all five actions passed; resulting tier price ₹149 one-time, carousel Sample 2 of 3, menu closed after toggle, dark mode true.
