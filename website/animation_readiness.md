# Website animation readiness — hold visual finalisation

**Current status:** structure and stable hooks prepared only. Do not finalize website/Reel visual design, palette, motion style, easing, speed, animation sequence, or interaction polish until Mayank supplies the saved design reels and must-have checklist.

## Animation slots / no-rebuild intent
- Hero: `#hero`, `[data-animation-slot=hero-motion]`, `data-motion=reveal`
- Chart reveal: `#chart-explainer`, layered chart slots (`base-grid`, `houses`, `placements`, `labels`), `data-motion=chart-reveal`
- Report generation: `#report-flow`, steps Intake → Calculation → Sources → Human Review → Delivery; `data-motion=report-progress`
- Payment states: summary/pending/success/failure slots, `data-motion=payment-state`
- Buttons: stable `data-motion=button` micro-interaction hook
- Page/section transitions: `data-motion=transition`, `data-animation-slot=page-transitions`
- Reel compositions: keep voice, captions, source card, disclaimer and CTA as separate components/layers so the future animation system can change visuals without rewriting approved copy or audio.

## Guardrails
- `animation-ready-hooks.css` contains neutral hook behavior, not the final motion system.
- `animation-ready-structure.html` is a structure-only scaffold and does not replace or alter the current live prototype `index.html`.
- Respect `prefers-reduced-motion`; no flashing, motion-only meaning, or forced autoplay with sound.
- Chart animation must not imply certainty; report progress must never imply that AI has approved doctrine; payment animation must be state-driven and not imply payment success before server confirmation.
- After reference reels arrive: map checklist → component slot → motion spec → accessibility fallback → test; then integrate into existing markup rather than rebuilding the site.
