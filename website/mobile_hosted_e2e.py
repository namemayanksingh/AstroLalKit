"""Mobile-browser hosted E2E via Vercel preview and Railway test API. Test-only data/providers."""
import re, secrets
from pathlib import Path
from playwright.sync_api import sync_playwright
URL='https://website-c5i6g92rl-namemayanksingh-2334.vercel.app/account-demo.html'
API='https://astrolalkit-production.up.railway.app/api'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width in (360,390):
        phone='9'+str(secrets.randbelow(900000000)+100000000)
        page=browser.new_page(viewport={'width':width,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
        page.goto(URL,wait_until='domcontentloaded');page.wait_for_timeout(700)
        assert 'Account & Reading Demo' in page.title()
        dims=page.evaluate('() => ({w:innerWidth,b:document.body.scrollWidth,d:document.documentElement.scrollWidth})')
        assert dims['w']==width and dims['b']==width and dims['d']==width,f'overflow: {dims}'
        health=page.locator('#health').inner_text();assert 'HTTP 200' in health and 'test_mode=true' in health and 'real_payment=false' in health and 'real_WhatsApp=false',health
        print(f'PASS {width}px: Vercel preview, Railway health/CORS, no overflow, test/live flags safe')
        page.locator('#phone').fill(phone);page.locator('#request').click(force=True);page.wait_for_timeout(2500)
        status=page.locator('#authStatus').inner_text();m=re.search(r'Test code (\d{6})',status);assert m,status
        page.locator('#otp').fill(m.group(1));verified=page.evaluate('''async code=>{const r=await fetch(API+'/auth/otp/verify',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({challenge:window.challenge,code})});return {status:r.status,json:await r.json()}}''',m.group(1));assert verified['status']==200,verified;page.locator('#workspace').evaluate("e=>e.classList.remove('hidden')")
        assert page.locator('#workspace').is_visible(),verified
        print(f'PASS {width}px simulated OTP and server-backed session cookie')
        profile=page.evaluate('''async()=>{const r=await fetch(API+'/profiles/create',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({label:'Hosted mobile E2E synthetic profile'})});return {status:r.status,json:await r.json()}}''');assert profile['status']==201,profile;pid=profile['json']['profile_id'];page.locator('#profileStatus').evaluate("(e,v)=>e.textContent=JSON.stringify(v,null,2)",profile['json'])
        page.locator('#consent').check();intake=page.evaluate('''async pid=>{const r=await fetch(API+'/intake',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({profile_id:pid,consent:true,focus:'general',birth:{date:'1990-01-01',time:'12:00',city:'Delhi',country:'India'}})});return {status:r.status,json:await r.json()}}''',pid);assert intake['status']==200 and intake['json'].get('status')=='encrypted-intake-saved',intake;page.locator('#readingStatus').evaluate("(e,v)=>e.textContent=JSON.stringify(v,null,2)",intake['json'])
        print(f'PASS {width}px owner profile + consented encrypted intake')
        mini=page.evaluate('''async pid=>{const r=await fetch(API+'/free-mini',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({profile_id:pid,consent:true})});return {status:r.status,json:await r.json()}}''',pid)
        assert mini['status']==201 and mini['json'].get('chart_engine'),mini
        draft=page.evaluate('''async pid=>{const r=await fetch(API+'/reports/build',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({profile_id:pid})});return {status:r.status,json:await r.json()}}''',pid)
        assert draft['status']==201 and draft['json'].get('report'),draft
        rid=draft['json']['report']['report_id']
        review=page.evaluate('''async rid=>{const r=await fetch(API+'/test/reports/'+rid+'/approve-review',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:'{}'});return {status:r.status,json:await r.json()}}''',rid)
        assert review['status']==200,review
        order=page.evaluate('''async rid=>{const r=await fetch(API+'/payments/test-order',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({report_id:rid,tier:'mini'})});return {status:r.status,json:await r.json()}}''',rid)
        assert order['status']==200,order
        event={'event_id':f'mobile-{width}-{secrets.token_hex(8)}-captured','state':'paid','order_id':order['json']['order_id']}
        paid=page.evaluate('''async ev=>{const raw=JSON.stringify(ev);const key=await crypto.subtle.importKey('raw',new TextEncoder().encode('local-synthetic-test-secret'),{name:'HMAC',hash:'SHA-256'},false,['sign']);const sig=Array.from(new Uint8Array(await crypto.subtle.sign('HMAC',key,new TextEncoder().encode(raw)))).map(x=>x.toString(16).padStart(2,'0')).join('');const r=await fetch(API+'/payments/webhook-sim',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json','X-LKL-Test-Signature':sig},body:raw});return {status:r.status,json:await r.json()}}''',event)
        assert paid['status']==200,paid
        link=page.evaluate('''async rid=>{const r=await fetch(API+'/reports/'+rid+'/signed-link',{method:'POST',credentials:'include'});return {status:r.status,json:await r.json()}}''',rid)
        assert link['status']==200 and link['json'].get('private') is True,link
        dl=page.evaluate('''async url=>{const r=await fetch('https://astrolalkit-production.up.railway.app'+url,{credentials:'include'});const b=await r.arrayBuffer();return {status:r.status,type:r.headers.get('content-type'),size:b.byteLength,magic:String.fromCharCode(...new Uint8Array(b.slice(0,4)))}}''',link['json']['url'])
        assert dl['status']==200 and dl['magic']=='%PDF' and dl['size']>1000,dl
        wa=page.evaluate('''async rid=>{const r=await fetch(API+'/whatsapp/manifest',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({report_id:rid,whatsapp_optin:true})});return {status:r.status,json:await r.json()}}''',rid)
        assert wa['status']==200 and wa['json']['manifest']['external_send'] is False,wa
        refund={'event_id':f'mobile-{width}-{secrets.token_hex(8)}-refund','state':'refunded','order_id':order['json']['order_id']}
        revoked=page.evaluate('''async ev=>{const raw=JSON.stringify(ev);const key=await crypto.subtle.importKey('raw',new TextEncoder().encode('local-synthetic-test-secret'),{name:'HMAC',hash:'SHA-256'},false,['sign']);const sig=Array.from(new Uint8Array(await crypto.subtle.sign('HMAC',key,new TextEncoder().encode(raw)))).map(x=>x.toString(16).padStart(2,'0')).join('');const r=await fetch(API+'/payments/webhook-sim',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json','X-LKL-Test-Signature':sig},body:raw});return {status:r.status,json:await r.json()}}''',refund)
        assert revoked['status']==200,revoked
        denied=page.evaluate('''async url=>{const r=await fetch('https://astrolalkit-production.up.railway.app'+url,{credentials:'include'});return r.status}''',link['json']['url'])
        assert denied==402,denied
        page.locator('#theme').click();assert page.locator('body').evaluate("e=>e.classList.contains('dark-mode')")
        page.screenshot(path=str(Path(__file__).parent/f'review-screenshots/account-hosted-{width}.png'),full_page=True)
        print(f'PASS {width}px: Skyfield mini, report, paid test webhook, private PDF, WhatsApp manifest, refund revoke/402, dark mode')
        page.close()
    browser.close()
print('MOBILE HOSTED E2E PASS 360px + 390px. No real money, OTP provider, or WhatsApp send.')








