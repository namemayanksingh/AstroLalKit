from pathlib import Path
import re
p=Path(__file__).parent/'premium-motion.js';s=p.read_text(encoding='utf8')
s=re.sub(r"\$\('#priceAmount'\)\.innerHTML=.*?;", "$('#priceAmount').innerHTML='₹<span class=\\\"odo\\\">0</span> <small>one-time</small>';", s)
s=s.replace("if(!reduce){const span=$('.odo'),start=performance.now(),n=d.amount;function tick(t){let p=Math.min(1,(t-start)/320),v=Math.round(n*(1-Math.pow(1-p,3)));span.textContent=v;if(p<1)requestAnimationFrame(tick)}requestAnimationFrame(tick)}", "if(!reduce){const span=$('.odo'),start=performance.now(),n=d.amount;function tick(t){let p=Math.min(1,(t-start)/520),v=Math.round(n*(1-Math.pow(1-p,3)));span.textContent=v;if(p<1)requestAnimationFrame(tick)}requestAnimationFrame(tick)}else $('.odo').textContent=d.amount;")
s=s.replace("menu.textContent='?';", "menu.textContent='☰';").replace("menu.textContent=open?'x':'?';", "menu.textContent=open?'×':'☰';").replace("menu.textContent='�~�';", "menu.textContent='☰';").replace("menu.textContent=open?'A-':'�~�';", "menu.textContent=open?'×':'☰';")
p.write_text(s,encoding='utf8');print('price counter corrected, menu glyph corrected')
