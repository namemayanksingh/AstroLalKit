from pathlib import Path
p=Path(__file__).parent/'index.html'
t=p.read_text(encoding='utf-8')
# add one-question welcome flow entry before current secure intake
t=t.replace('<section class="section form-section" id="mini">','<section class="section form-section" id="mini"><div class="section-head"><span class="eyebrow">Private, step-by-step</span><h2>One question at a time.</h2><p>Sign in, choose a reading, then enter birth details in the encrypted workspace. Your answers stay private and are not submitted from this marketing page.</p><a class="btn gold" href="account-demo.html">Open secure intake →</a></div>')
# Remove old placeholder-form from landing (disabled data collection not ideal); keep section copy but no disabled fake form
start=t.find('<div class="form-card"><form id="intake">')
end=t.find('</div></div></section>',start)
if start!=-1 and end!=-1:
 t=t[:start]+'<div class="form-card"><h3>Secure reading workspace</h3><p>Phone OTP sign-in, consented encrypted birth intake, chart calculation, free mini reading and paid report checkout are available in the workspace.</p><ul><li>Free mini with one source-cited theme</li><li>Mini report ₹149 / Personalised report ₹799</li><li>Private account and family access controls</li><li>Test payment, signed PDF and simulated WhatsApp delivery</li></ul><a class="btn" href="account-demo.html">Start secure reading →</a></div>'+t[end:]
p.write_text(t,encoding='utf-8')
