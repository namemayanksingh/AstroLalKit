from pathlib import Path
p=Path(__file__).parent/'product-stage-qa.cjs'
t=p.read_text(encoding='utf-8').replace('website-kobsb1b41-namemayanksingh-2334.vercel.app','website-7dkrwkqss-namemayanksingh-2334.vercel.app')
p.write_text(t,encoding='utf-8')
