from pathlib import Path
p=Path(__file__).parent/'index.html'
t=p.read_text(encoding='utf-8').replace('Secure intake opens at launch ? no birth details are collected on this page.','Secure intake opens at launch — no birth details are collected on this page.')
t=t.replace('Reports and checkout open at launch','Continue to secure reading workspace')
p.write_text(t,encoding='utf-8')
p=Path(__file__).parent/'premium-motion.css'
t=p.read_text(encoding='utf-8')+'\n/* Mobile viewport guard for intro overlay */\n#lensSplash{width:100vw;max-width:100vw;left:0;right:0;overflow:hidden}\n'
p.write_text(t,encoding='utf-8')
