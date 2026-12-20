from pathlib import Path
p=Path(r'C:\Users\Mayank\Desktop\AstroLalKitab\website\premium-motion.js')
s=p.read_text(encoding='utf-8')
s=s.replace("theme?.addEventListener('click',toggleTheme);", '')
s=s.replace("document.body.classList.contains('dark-mode')", "document.documentElement.dataset.theme==='dark'")
a=s.find('function toggleTheme(){')
b=s.find('menu?.addEventListener',a)
if a>=0 and b>a:
    s=s[:a]+"function toggleTheme(){const n=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=n;try{localStorage.setItem('lkl-theme',n)}catch(e){}theme?.setAttribute('aria-pressed',String(n==='dark'));syncMenuTheme()}"+s[b:]
i=s.find('/* Theme preference persistence + clear disabled state */')
if i>=0:s=s[:i]
p.write_text(s,encoding='utf-8')
print('Legacy theme logic cleaned')