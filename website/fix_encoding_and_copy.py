from pathlib import Path
p=Path(__file__).parent/'index.html'
t=p.read_text(encoding='utf-8')
# fix broken replacement dash/rupee/mojibake using explicit source strings
t=t.replace('Secure intake opens at launch - no birth details are collected on this page.','Secure intake opens at launch — no birth details are collected on this page.')
t=t.replace('Mini Reading - ?149','Mini Reading — ₹149').replace('Personalised Reading - ?799','Personalised Reading — ₹799')
t=t.replace('Lal Kitab-inspired \x07 Source-cited \x07 Human-reviewed','Lal Kitab-inspired • Source-cited • Human-reviewed')
t=t.replace('Lal Kitab Lens \x07 Source-cited','Lal Kitab Lens • Source-cited')
t=t.replace('Tradition \x07 Reflection \x07 Learning','Tradition • Reflection • Learning')
# customer-facing landing has functional account link, not disabled intake. retain transparent notice but direct user to secure workspace
t=t.replace('Secure intake opens at launch — no birth details are collected on this page.','Birth details are collected only in the secure reading workspace, after sign-in and consent.')
# add glass utility to hero card and pricing feature
t=t.replace('<div class="price-card" id="priceContent">','<div class="price-card glass" id="priceContent">')
# make all forms disabled copy not look like unfinished; the account demo has actual active intake
# remove redundant duplicate aria-label and update theme accessible label
t=t.replace('aria-label="Toggle dark mode" aria-pressed="false" aria-label="Toggle colour theme"','aria-label="Toggle colour theme" aria-pressed="false"')
# remove generic splash labels containing demo? no
p.write_text(t,encoding='utf-8')
