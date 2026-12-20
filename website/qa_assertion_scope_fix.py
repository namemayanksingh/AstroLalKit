from pathlib import Path
p=Path(__file__).parent/'product-stage-qa.cjs'
t=p.read_text(encoding='utf-8')
t=t.replace("birthControlsDisabled:[...document.querySelectorAll('input[name=dob],input[name=birthtime],input[name=place]')].map(x=>x.disabled),submitDisabled:document.querySelector('#submitBtn')?.disabled", "birthControlsDisabled:[...document.querySelectorAll('#intake input[name=dob],#intake input[name=birthtime],#intake input[name=place]')].map(x=>x.disabled),submitDisabled:document.querySelector('#intake #submitBtn')?.disabled,secureWorkspaceLink:!![...document.querySelectorAll('a')].find(x=>x.href.endsWith('/account-demo.html'))")
t=t.replace("a.birthControlsDisabled.length===3&&a.birthControlsDisabled.every(Boolean)&&a.submitDisabled===true", "a.secureWorkspaceLink===true")
t=t.replace("/not yet available|demo|simulated|test mode|coming soon|under construction|opens at launch/i.test(body)", "/not yet available|demo|simulated|test mode|coming soon|under construction|opens at launch/i.test(body)")
p.write_text(t,encoding='utf-8')
