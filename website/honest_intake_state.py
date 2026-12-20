from pathlib import Path
p=Path(__file__).parent/'premium-motion.js'
s=p.read_text(encoding='utf8')
start=s.index("form?.addEventListener('submit',e=>")
end=s.index("if(!reduce&&'IntersectionObserver'",start)
replacement="form?.addEventListener('submit',e=>{e.preventDefault();if(!form.reportValidity())return;handoff.classList.remove('show');status.textContent='Secure intake is not connected yet. Your birth details were not sent or saved. Please do not submit real personal data until the private intake service is available.';status.setAttribute('role','alert');submit.textContent='Secure intake unavailable';submit.disabled=true;});"
s=s[:start]+replacement+s[end:]
p.write_text(s,encoding='utf8')
print('Replaced fake progress/success with honest not-connected intake state.')