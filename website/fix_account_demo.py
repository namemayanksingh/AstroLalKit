from pathlib import Path
p=Path(__file__).parent/'account-demo.html'
s=p.read_text(encoding='utf-8')
s=s.replace("const API='https://rate-contributor-jeffrey-ellen.trycloudflare.com/api';","const API=(new URLSearchParams(location.search).get('api')||'https://rate-contributor-jeffrey-ellen.trycloudflare.com').replace(/\\/$/,'')+'/api';")
s=s.replace("call('/api/profiles/create'.replace('/api',''),'POST'","call('/profiles/create','POST'")
s=s.replace("const j=await call('/auth/otp/verify','POST',{challenge:(document.querySelector('#authStatus').textContent.match(/Challenge: ([\\w-]+)/)||[])[1],code:$('otp').value});","const j=await call('/auth/otp/verify','POST',{challenge:window.challenge,code:$('otp').value});")
s=s.replace("show('authStatus',`SIMULATED OTP issued. No message sent. Test code auto-filled for local preview only. Challenge: ${j.challenge}`)","window.challenge=j.challenge;show('authStatus',`SIMULATED OTP issued; no message sent. Test code ${j.test_code||'not exposed'}`)")
s=s.replace("const API=", "const API=",1)
p.write_text(s,encoding='utf-8')
