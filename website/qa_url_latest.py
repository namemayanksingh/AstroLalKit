from pathlib import Path
p=Path(__file__).parent/'product-stage-qa.cjs'
t=p.read_text(encoding='utf-8').replace('website-7dkrwkqss-namemayanksingh-2334.vercel.app','website-q8mtt3hws-namemayanksingh-2334.vercel.app')
p.write_text(t,encoding='utf-8')
