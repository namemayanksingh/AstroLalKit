from pathlib import Path
p=Path(r'C:\Users\Mayank\Desktop\AstroLalKitab\website\index.html')
s=p.read_text(encoding='utf-8')
s=s.replace('aria-label="Original Teva-inspired twelve-house symbolic chart"','aria-label="Closed twelve-house Kundli chart, symbolic illustration"').replace('>TEVA</text><text x="210" y="224" fill="#f4dfb8" font-size="12" text-anchor="middle">LENS</text>','>KUNDLI</text><text x="210" y="224" fill="#f4dfb8" font-size="10" text-anchor="middle">12 HOUSES</text>').replace('12 houses · Teva-inspired chart','12 houses · closed Kundli illustration')
s=s.replace('<a href="account-demo.html">Account & reading demo</a>','')
s=s.replace('<script src="premium-motion.js"></script><script>document.addEventListener("DOMContentLoaded",()=>{const s=document.getElementById("lensSplash"),b=document.getElementById("splashSkip");if(!s||matchMedia("(prefers-reduced-motion: reduce)").matches){s?.remove();return}const hide=()=>{s.classList.add("is-hidden");setTimeout(()=>s.remove(),260)};b?.addEventListener("click",hide);setTimeout(hide,1500);});</script>','''<script src="premium-motion.js"></script><script>
document.addEventListener("DOMContentLoaded",()=>{
 const theme=document.getElementById("themeBtn");
 const setTheme=dark=>{document.body.classList.toggle("dark-mode",dark);theme?.setAttribute("aria-pressed",String(dark));theme?.setAttribute("aria-label",dark?"Switch to light theme":"Switch to dark theme");};
 let dark=false;try{dark=localStorage.getItem("lkl-theme")==="dark"}catch(e){} setTheme(dark);
 theme?.addEventListener("click",()=>{dark=!document.body.classList.contains("dark-mode");setTheme(dark);try{localStorage.setItem("lkl-theme",dark?"dark":"light")}catch(e){}});
 const splash=document.getElementById("lensSplash"),skip=document.getElementById("splashSkip");
 if(splash){const hide=()=>{splash.classList.add("is-hidden");setTimeout(()=>splash.remove(),260)};skip?.addEventListener("click",hide);setTimeout(hide,900);}
});
</script>''')
p.write_text(s,encoding='utf-8')
ig=Path(r'C:\Users\Mayank\Desktop\AstroLalKitab\website\.vercelignore')
t=ig.read_text(encoding='utf-8')
for item in ['account-demo.html','bot-demo.html']:
 if item not in t:t+='\n'+item
ig.write_text(t,encoding='utf-8')
print('patched index: closed Kundli label, demo link removed, persistent dark theme; demo pages excluded from deployment')
