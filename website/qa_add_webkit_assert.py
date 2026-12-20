from pathlib import Path
p=Path(__file__).parent/'product-stage-qa.cjs'
t=p.read_text(encoding='utf-8').replace("a.headerBlur.includes('blur')&&a.pricingBlur.includes('blur')", "a.headerBlur.includes('blur')&&a.headerBlurWebkitRule&&a.pricingBlur.includes('blur')")
p.write_text(t,encoding='utf-8')
