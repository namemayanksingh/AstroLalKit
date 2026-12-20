from pathlib import Path
p=Path(__file__).parent/'index.html'
s=p.read_text(encoding='utf-8')
s=s.replace('href="#mini"','href="account-demo.html"')
s=s.replace('<a href="faq.html">FAQ</a>','<a href="faq.html">FAQ</a><a href="catalogue.html">Astro catalogue</a><a href="account-demo.html">My reading</a>')
s=s.replace('Hero note remains a preview.','Hero note remains a preview.')
p.write_text(s,encoding='utf-8')
