# Report Pipeline Specification — Draft, no form published
## Minimum intake
Date of birth; birth time optional with clear uncertainty handling; birth city/country (not address); broad reading focus from fixed options; email/WhatsApp only for private delivery and only with consent. Never request Aadhaar, contacts, exact address, medical history or bank data. Delete raw data after delivery unless customer opts into retention.

## Consent notice draft
“Your birth details and selected topic will be used only to calculate, prepare and deliver your requested report. Report is AI-assisted and human-reviewed. Astrology is a traditional belief system for entertainment and personal reflection, not scientific prediction or professional medical, legal, financial or mental-health advice. No outcome is guaranteed. We minimise collection, restrict access and delete intake data per our published retention schedule. Do not submit another person’s data without permission. Contact [business contact] for access/deletion requests.”
Before launch publish contact, retention schedule, security controls, refund terms and review applicable Indian privacy/e-commerce obligations.

## Chart calculation
Use deterministic chart engine/library or verified ephemeris; never let the LLM invent placements. Document timezone, location coordinates, system/house assumptions and unknown-time handling. Cross-check known test charts independently. Separate calculation output from interpretive prose; record software version, not customer birth details. If chart engine is not verified, sell only a general educational report—not chart-specific predictions.

## Mini report (₹99–199; 3–5 pages)
Cover/disclaimer; data and system method; chart limitations; glossary; 2–3 traditional interpretations phrased as “one tradition/interpretation”; neutral reflection prompts; what it cannot guarantee; privacy/support/refund.

## Personalised report (₹499–1,499; 8–12 pages)
Cover/consent; method/version; placement table from deterministic engine; glossary; selected themes with multiple interpretations and uncertainty; reflection prompts; no professional advice/no guarantees; human reviewer/date; support and deletion instructions.

## Gates
Validate consent → calculate chart → draft from approved knowledge sources → safety validator → human review → payment verified through provider → PDF QA → private delivery → delete intake per retention policy. No auto-delivery without explicit human approval. Unsupported chart, missing consent, high-risk query, meta-output or safety failure goes to review/refund.
