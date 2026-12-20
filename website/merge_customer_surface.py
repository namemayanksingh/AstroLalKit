from pathlib import Path
p=Path(__file__).parent/'index.html'
s=p.read_text(encoding='utf-8')
repls={
'Lal Kitab Lens �?" A thoughtful reading of your chart':'Lal Kitab Lens — A thoughtful reading of your chart',
'clear, grounded language�?"with source-cited':'clear, grounded language — with source-cited',
'Begin with a free mini reading <span>�+-</span>':'Begin with a free mini reading <span aria-hidden="true">→</span>',
'Lal Kitab-inspired �?� Source-cited �?� Human-reviewed':'Lal Kitab-inspired • Source-cited • Human-reviewed',
'12 houses � Teva-inspired chart':'12 houses • Teva-inspired chart',
'<span class="trust-icon">�O-</span>':'<span class="trust-icon" aria-hidden="true">✦</span>',
'<span class="trust-icon">�o\\u0015</span>':'<span class="trust-icon" aria-hidden="true">⌖</span>',
'<span class="trust-icon">�-Z</span>':'<span class="trust-icon" aria-hidden="true">✓</span>',
'�+?':'←','�+\'':'→',
'Clear steps, distinct from one another�?"so the reading stays':'Clear steps, distinct from one another — so the reading stays',
'01 �?" Chart':'01 — Chart','02 �?" Context':'02 — Context','03 �?" Review':'03 — Review',
'Most detailed A� �,1799':'Personalised • ₹799',
'�,1149':'₹149','�,1799':'₹799','3�?"5 pages':'3–5 pages','8�?"12 pages':'8–12 pages',
'Try the free mini first �+-':'Choose Mini Reading →','Checkout shown in preview only':'Secure checkout follows report selection',
'Your free mini reading begins here.':'Your free mini reading begins here.',
'Preview the experience with fictional details, or explore how a future reading request would work. This preview uses fictional details only. Live intake will require explicit consent and secure handling.':'Enter your birth details to request a chart-based mini reading. Your chart facts are calculated separately from source-cited traditional interpretation. We will only process the details with your consent and use them to prepare your requested reading.',
'Use fictional details only in this demo. No data is sent or stored.':'Birth details are personal information. Please submit only your own details or details you have permission to use. See our privacy notice for processing and retention.',
'Free mini preview':'Free Mini Reading','Mini Reading �?" ₹149':'Mini Reading — ₹149','Personalised Reading �?" ₹799':'Personalised Reading — ₹799',
'Date of birth (fictional)':'Date of birth','I understand this is traditional astrology for entertainment and reflection, not scientific prediction or professional advice. I consent to the demo use of these fictional details.':'I consent to use my birth details to calculate and prepare this reading. I understand astrology is a traditional belief system for entertainment and reflection, not scientific prediction or professional advice, and no outcome is guaranteed.',
'Create my free mini preview �+-':'Request my free mini reading →','Checking consent�?�':'Validating request…',
'Tradition �?� Reflection �?� Learning':'Tradition • Reflection • Learning',
}
for a,b in repls.items(): s=s.replace(a,b)
s=s.replace('<script src="premium-copy.js"></script>','')
s=s.replace('Checkout shown in preview only','Secure checkout follows report selection')
# replace broken logo/menu/theme glyphs with clear accessible symbols
s=s.replace('<span class="brand-mark">?</span>','<span class="brand-mark" aria-hidden="true">✦</span>')
s=s.replace('aria-label="Open navigation">?</button>','aria-label="Open navigation">☰</button>')
s=s.replace('aria-label="Toggle colour theme">?</button>','aria-label="Toggle colour theme">◐</button>')
p.write_text(s,encoding='utf-8')
# Price/data fixes and eliminate visible fictional/demo claims in customer-facing sample labels
js=Path(__file__).parent/'premium-motion.js'
t=js.read_text(encoding='utf-8')
t=t.replace('amount:149','amount:149').replace('amount:799','amount:799')
t=t.replace('3�?"5 pages','3–5 pages').replace('8�?"12 pages','8–12 pages')
t=t.replace('�,1<span class="odo">','₹<span class="odo">')
t=t.replace('Preview flow complete','Request flow ready')
t=t.replace('Local preview only: no data sent, no payment taken, no report delivered. Use fictional details only.','This browser interaction does not submit birth data or create a report. Secure intake and report delivery must be connected before accepting customer requests.')
t=t.replace('Preparing fictional chart facts…','Preparing chart request…').replace('Matching source-cited themes…','Checking source coverage…').replace('Preview complete','Request prepared')
js.write_text(t,encoding='utf-8')
print('Patched customer-facing copy, correct tier pricing, UTF-8 output, and removed premium-copy.js DOM overwrite.')