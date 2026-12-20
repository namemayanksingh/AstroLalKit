# Lal Kitab Lens — Product Extension Research & Build Blueprint
Date: 20 Dec 2026

## Premium astrology report market research (public-facing patterns, original synthesis)

### Competitor evidence
- Melooha public report catalogue groups paid readings into Love/Marriage, Money, Work, Self/Growth and exposes a report library; its FAQ describes full-chart reading using Rasi, divisional charts, dasha periods and transits, plus report packs and follow-up chat. This shows breadth, chart method disclosure and continued Q&A as perceived product value. Lal Kitab Lens must not copy prediction/guarantee themes; use neutral reflection categories instead. Sources: https://www.melooha.com/reports and https://melooha.com/faq
- Co-Star describes complete birth chart data (planets, signs, houses), personalised reports, daily interpretation and a human-astrologer + AI process. Its public report example offers one-off reading pricing. Lesson: explain data basis, method and report scope. Lal Kitab Lens is explicitly AI/algorithm generated + human-reviewed, not claim human astrologers create every reading. Sources: https://www.costarastrology.com/advanced-readings and https://www.costarastrology.com/faq
- AstroSage and other Indian report sellers commonly foreground Kundli, planetary positions, chart/dasha, sections by life topic, predictions and remedies; sample/actual downloadable report contents vary by product and are not consistently publicly viewable. This is directional category analysis, not a full audited page-by-page PDF review.
- Vama presents astrology alongside puja, temple and devotional commerce; Lal Kitab Lens should instead use its own report pages, source references, method disclosure and signed delivery as trust artefacts. No devotional endorsement implied.

### Suggested report structure — no copied text

**₹149 Mini (3–5 pages, approx 900–1,400 words):**
1. Cover + personalised report metadata, generated date, report ID, clear AI/algorithm disclosure.
2. Chart snapshot: ascendant/sign/house placements and a labelled chart graphic; separate calculated facts from traditional interpretation.
3. One to three source-cited Lal Kitab themes selected only from approved rule database, each with edition/page citation, plain-language summary, tradition attribution, caveat.
4. Reflection prompts (2–4), neutral and non-directive; no prediction or remedy pressure.
5. Method and limitations, glossary, safe-use disclaimer, source notes and contact/support details.

**₹799 Personalised (8–12 pages, approx 2,400–3,600 words):**
1. Cover, privacy/report ID, what this report is and is not.
2. Executive reading map (1 page): selected themes, chart data snapshot, how to navigate.
3. Chart overview: labelled Teva chart, placements table, method/accuracy note, source edition.
4. 4–7 approved source-cited theme readings. Every theme has source extract/paraphrase checked by editor, chart context, uncertainty/interpretation note and plain-language reflection.
5. Cross-theme synthesis only where approved rules support it; no AI-invented causal links.
6. Reflection journal prompts and low-risk everyday actions, explicitly optional; no paid ritual, gemstone, health or financial advice.
7. Glossary and chart-reading primer, source notes, method limitations, AI disclosure, privacy/retention details, disclaimer and support.

**Report quality checklist:** readable at phone zoom; 14–16pt body for PDF; short paragraphs; strong hierarchy; no full-page walls of text; 1 clear idea/page; charts labelled and high contrast; page numbers, version/report ID, source notes, generated date; no fake signature/seal claiming pundit review; use an honest “source-reviewed / editorial review” seal only after actual signoff. Embed fonts, test print and Android/iOS PDF rendering, selectable text, accessibility, file size under 3MB target. Report PDF itself needs user testing.

## FAQ + catalogue content governance
- Build an original glossary/catalogue for: astrology vs astronomy; chart/natal chart; Teva; house/sign/planet/graha; Rahu/Ketu; nakshatra and 27 names; crystals/stars/asterisms; Lal Kitab editions/source citations; report workflow; calculation method; free vs paid scope; privacy; consent; payment; refunds; report link expiry; WhatsApp/email delivery; correction/delete request; human support.
- Each entry must include: neutral explanation, “in this tradition” attribution, evidence/source URL or edition/page, editorial status (draft/approved), last-reviewed date, prohibited claims check, internal links to glossary/FAQ/report/free mini reading.
- Do not create “crystal cures”, wealth/love/marriage guarantees, health prediction, fear remedy, planetary blame or prescribed purchases. If crystals are catalogued, explain mineral/astronomical context and clearly label metaphysical symbolism as belief, not established efficacy. Do not recommend buying or wearing a stone to fix a life outcome.
- Astrology is not scientifically established as a reliable predictor of individual life outcomes; the site should state this plainly. Astronomy/chart positions are calculations; astrology interpretations are tradition/belief. Never blend the two as proof.
- Sources to use for initial factual glossary: Co-Star FAQ (product-defined natal chart and aspects), government/heritage astronomy text for 27 nakshatra divisions and traditional names, approved Lal Kitab editions and page-cited editorial index, credible science/history references for astrology distinction. Avoid treating commercial astrology pages as authoritative doctrine.

## Conversational bot flow

1. Welcome: “I can explain our reading process, pricing, privacy and help you prepare a reading. I can’t predict outcomes or give health, financial, legal or relationship advice.”
2. FAQ-first answers grounded in approved catalogue; bot returns FAQ title, source link/citation and “talk to a person” fallback. Unknown/unsupported doctrine: say it is not in reviewed catalogue and route to human/editor.
3. Guided intake, one screen/question: (a) date of birth, (b) time with “unknown” option, (c) birth city/country autocomplete, (d) reading focus from safe reflection categories, (e) choose free preview/₹149/₹799, (f) consent for chart processing/report, (g) separate optional WhatsApp delivery consent + phone verification.
4. Confirm a summary and total price, editable before payment. No urgency timer, upsell or hidden fee.
5. Generate hosted payment order from server-side catalog price; UI only receives order ID and hosted checkout URL. Do not create a report as paid before verified provider webhook.
6. Payment state: pending → webhook verified → report generation queued → editor review (where required) → signed download link created → WhatsApp/email delivery queued → delivery event logged. Idempotency key on payment/report/delivery.
7. Bot delivers status and support route. If chart/report error, no repeat charge; retry safely or refund/human support.
8. Birth data encrypted at rest/in transit; minimize collection; no LLM training or analytics capture; no raw DOB/time/city/phone in logs; retention timer and deletion request documented.

## WhatsApp delivery flow (local fictional proof only)

Webhook verified payment → queue idempotent report job → deterministic chart + approved source-cited rules → PDF generated → human review/signoff gate if paid content needs it → create signed expiring link with ownership/revocation → send approved utility template only to user who opted into report delivery → record provider message ID, accepted/sent/delivered/read/failed status where provider supports it → fallback email or secure in-app link → retry limits + support handoff → delete/revoke on expiry/withdrawal policy.

Template draft (must be approved before use):
“Hello {{1}}, your Lal Kitab Lens reflection report is ready. Open your secure report link: {{2}}. This link expires {{3}}. This is a traditional astrology reflection reading, not a prediction or professional advice. Reply HELP for support or STOP to opt out of WhatsApp updates.”

Consent UI must say business name, report/status message types and expected frequency; checkbox unchecked by default; separate optional marketing consent; log timestamp/version/source; honour STOP and deletion; no bulk/unsolicited messaging. Birth details should not appear in message body. Report URL only, signed, short expiry, no open redirect, no analytics/referrer leakage. Link access logs must avoid birth details.

### Provider options & pricing note (India)
- Meta Cloud API direct: official platform, more engineering responsibility for webhooks, template management, retries, status callbacks, phone registration and support inbox. No provider markup but internal setup/ops cost.
- BSP/partner platform: quicker onboarding, shared inbox, template console, support/automation features; may add monthly platform fee, onboarding fee, per-message markup or bundled plan. Compare current quote, API access, portability, number ownership, opt-out and support SLAs before choosing.
- Public secondary sources reporting Meta India rates effective 1 Oct 2026: utility and authentication around ₹0.115/message; marketing around ₹0.8631/message; provider charges/tax extra. Confirm exact rate card in Meta developer pricing before launch; utility transaction/report-ready template must stay strictly transactional, no promotional insert.
- No provider or number selected, no WhatsApp Business SIM/account setup, no API credentials, no real message sent.

## WhatsApp delivery manifest (synthetic)
- delivery_id: demo-delivery-0001
- report_id: fictional-report-0001
- customer: fictional test user
- payment_status: webhook_verified_test_fixture
- report_status: generated_demo_pdf
- link_status: signed_expiry_fixture_active
- whatsapp_opt_in: true (synthetic checkbox fixture)
- provider: not configured / simulated
- template: report_ready_utility_v0 (draft only, not approved)
- send_status: simulated_not_sent
- delivery/read status: no provider callbacks; not applicable
- fallback: email/link not sent; simulated only
- real customer data, real payment, real WhatsApp send: NONE

## Missing-things audit / prioritised backlog

### P0 before external phone review
- Confirm mobile CSS via true device emulation and real phone; screenshots alone are not acceptance.
- Resolve any header/CTA, price tabs, chart clipping, dark contrast, carousel and form validation issues.
- Review preview with Mayank/Jolly on actual iOS/Android and log visual defects.
- Capture actual motion recording; confirm reduced motion and splash can be skipped.
- Public preview deployment access and clear prototype/no payment/no data statement.

### P1 before public paid beta
- Real report pages and approved source-linked doctrine, editorial workflow, report PDF typography/layout test.
- FAQ/catalogue with citations, content review, SEO title/description, schema, internal linking, canonical URLs, sitemap/robots, accessible headings.
- Guided one-question intake, city autocomplete, timezone handling, unknown birth-time logic, field-level errors, consent history and data correction/deletion.
- Bot grounded only in approved FAQ + report status; no predictions/medical/financial/legal advice; human escalation and clear boundaries.
- Trust: method, AI disclosure, source/edition coverage limitations, sample PDF, report length, price, expected delivery, refund/correction policy, support contact, privacy/retention.
- Accessibility: contrast WCAG AA, keyboard focus, screen-reader names, 44px targets, zoom, reduced motion, no motion-triggered content loss.
- Analytics: privacy-safe page events only, mask intake fields, no birth details/phone/report text; consent and retention config.
- Performance: 360/390 and mid-low Android; image/fonts/script budget; LCP/CLS/INP and long tasks, Lighthouse mobile + physical device trace; pause offscreen motion.

### P2 before scaled operations
- WhatsApp Business number/SIM and official Meta Cloud API or BSP decision; business verification, template approval, webhook signature validation, delivery status callback, opt-out/human support, cost estimate and runbook.
- Signed-link expiry/revocation, account/ownership checks, report access logs, no referrer leakage.
- Payment: hosted Razorpay/UPI test mode, server price catalog, webhook signature verification, idempotency, duplicate event handling, refund lifecycle and test evidence.
- Security: logged-out API tests, IDOR, injection, OTP abuse caps, secrets scan and env-only secrets, TLS, encryption at rest, KMS/key rotation, deletion job and backup purge proof.
- Reliability: backup/restore, monitoring, alerting, deployment rollback, STOP switch, support incident playbook, audit/action ledger.
- DPDP/legal review: privacy notice, purpose-specific consent, withdrawal, access/correction/deletion, data processor agreements, retention, cross-border/vendor review.

### P3 continuous premium benchmark
- Report versioning and personalisation quality review, source coverage and correction process.
- Phone PDF accessibility/size/printing, user interviews and retention feedback.
- Search catalogue expansion only after source and doctrine review; no auto-generated unsourced lore.
- Real low-end Android performance and motion tests on each release; no publishing or real sends without Mayank approval.

## End-to-end fictional test plan
- Use synthetic DOB/city/focus and test tier catalog prices only.
- Intake validation + consent record fixture.
- Mock payment event with valid HMAC → one report job; invalid signature → reject; duplicate webhook → no duplicate report/payment/delivery.
- Deterministic chart + approved rules only; unknown rule → editorial hold/no generated claim.
- PDF generated with report ID + citations + disclosure.
- Signed link: active before expiry, blocked after expiry, revoke immediate, user ownership verified.
- Simulated WhatsApp template delivery manifest; no provider request/send; STOP removes future sends; missing opt-in blocks queue.
- Fallback path and support handoff simulated; no birth data in message/log/analytics.
- Evidence artefacts: fixture JSON, test log, PDF, manifest, expiry/revocation proof and compliance table.
