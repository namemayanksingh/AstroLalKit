from pathlib import Path
p=Path(__file__).parent/'index.html'
t=p.read_text(encoding='utf-8')
t=t.replace('html.dark-mode body{','html[data-theme="dark"] body{').replace('html.dark-mode header{','html[data-theme="dark"] header{')
t=t.replace('document.documentElement.dataset.theme=n;try{localStorage.setItem("lkl-theme",n)}catch(e){}sync()','document.documentElement.dataset.theme=n;document.documentElement.classList.toggle("dark-mode",n==="dark");try{localStorage.setItem("lkl-theme",n)}catch(e){}sync()')
t=t.replace('const sync=()=>theme?.setAttribute("aria-pressed",document.documentElement.dataset.theme==="dark");','const sync=()=>{const d=document.documentElement.dataset.theme==="dark";document.documentElement.classList.toggle("dark-mode",d);theme?.setAttribute("aria-pressed",d)};')
p.write_text(t,encoding='utf-8')
