from pathlib import Path
p=Path(__file__).parent/'product-stage-qa.cjs'
t=p.read_text(encoding='utf-8')
t=t.replace("const pass=a.width.every(x=>x<=w)&&a.headerBlur.includes('blur')", "const pass=a.width.every(x=>x<=w)&&a.headerBlur.includes('blur')")
# Save the assertion output itself as an evidence file alongside screenshots
t=t.replace("console.log(JSON.stringify({viewport:w,...a,themeFlip:flip,themeReload:persist,consoleErrors:errs,pass}));", "const line=JSON.stringify({viewport:w,...a,themeFlip:flip,themeReload:persist,consoleErrors:errs,pass});console.log(line);require('fs').appendFileSync('C:/Users/Mayank/Desktop/AstroLalKitab/website/review-screenshots/product-stage-assertions.jsonl',line+'\\n');")
p.write_text(t,encoding='utf-8')
