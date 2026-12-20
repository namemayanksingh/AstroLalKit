# Lal Kitab Lens — Lighthouse mobile performance snapshot
Date: 20 Dec 2026
Target: public preview https://lal-kitab-lens-public-preview.vercel.app
Tool: Lighthouse CLI mobile preset with simulated throttling; headless Chromium on desktop PC. Not a physical low-end Android run.

## Results
- Performance score: 98/100
- Largest Contentful Paint (LCP): 1.7 s
- First Contentful Paint (FCP): 1.7 s
- Cumulative Layout Shift (CLS): 0
- Total Blocking Time (TBT): 0 ms
- Speed Index: 3.2 s
- Time to Interactive (TTI): 1.7 s
- Main-thread work: 2.3 s total
- Network requests: 12

## Interpretation
Lighthouse's simulated mobile performance is strong for the current static prototype and meets common lab targets for LCP (<2.5 s), CLS (<0.1) and TBT (<200 ms). This does not prove real-world 30/60 FPS animation behavior or performance on a low-end Android device. The report template, FAQ, catalogue and bot pages need separate audits; splash/animation should be assessed with CPU/network throttling and interaction traces.

## Evidence
Raw JSON: website/review-screenshots/lighthouse-mobile.json
Report is generated against public preview and includes Vercel response / third-party font dependency. Repeat on physical device and after backend integration.
