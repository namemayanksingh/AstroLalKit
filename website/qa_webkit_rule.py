from pathlib import Path
p=Path(__file__).parent/'product-stage-qa.cjs'
t=p.read_text(encoding='utf-8')
t=t.replace("headerWebkit:getComputedStyle(h).getPropertyValue('-webkit-backdrop-filter'),", "headerWebkit:getComputedStyle(h).getPropertyValue('-webkit-backdrop-filter'),headerBlurWebkitRule:document.querySelector('header').classList.contains('glass')&&[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules].map(r=>r.cssText)}catch(e){return []}}).some(r=>r.includes('header')&&r.includes('-webkit-backdrop-filter')&&r.includes('blur')), ")
t.replace("a.headerBlur.includes('blur')&&a.pricingBlur.includes('blur')", "a.headerBlur.includes('blur')&&a.headerBlurWebkitRule&&a.pricingBlur.includes('blur')")
p.write_text(t,encoding='utf-8')
