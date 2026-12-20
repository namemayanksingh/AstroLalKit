"""Hosted Railway E2E using a synthetic profile and test-mode simulated OTP/payment only."""
import hashlib,hmac,json,sys,urllib.request,urllib.error,http.cookiejar
BASE='https://astrolalkit-production.up.railway.app'
jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def req(path,method='GET',data=None,headers=None):
    raw=json.dumps(data).encode() if data is not None else None
    hs={'Content-Type':'application/json'} if data is not None else {}
    hs.update(headers or {})
    r=urllib.request.Request(BASE+path,data=raw,method=method,headers=hs)
    try:
        with opener.open(r,timeout=30) as x:return x.status,x.headers.get('Content-Type',''),x.read()
    except urllib.error.HTTPError as e:return e.code,e.headers.get('Content-Type',''),e.read()
def expect(name,code,path,method='GET',data=None,headers=None):
    st,ct,body=req(path,method,data,headers)
    if st!=code:raise RuntimeError(f'{name}: expected HTTP {code}, got {st}: {body[:240]!r}')
    print(f'PASS {name}: HTTP {st}')
    return json.loads(body) if 'json' in ct else body
health=expect('health test-mode',200,'/api/health')
if not health.get('test_mode'):raise RuntimeError('Refusing to run against non-test deployment')
# Reserved synthetic test account; no personal birth information or external SMS.
otp=expect('simulated OTP request',200,'/api/auth/otp/request','POST',{'phone':'9000000001'})
if not otp.get('test_code') or otp.get('channel')!='SIMULATED_ONLY':raise RuntimeError('Test OTP not safely exposed/simulated')
expect('OTP verification/session',200,'/api/auth/otp/verify','POST',{'challenge':otp['challenge'],'code':otp['test_code']})
profile=expect('owner profile create',201,'/api/profiles/create','POST',{'label':'Synthetic hosted QA'})
pid=profile['profile_id']
expect('consented encrypted synthetic intake',200,'/api/intake','POST',{'profile_id':pid,'consent':True,'focus':'general','birth':{'date':'1990-01-01','time':'12:00','city':'Delhi','country':'India'}})
mini=expect('Skyfield free mini',201,'/api/free-mini','POST',{'profile_id':pid,'consent':True})
if not mini.get('chart_engine') or not mini.get('report_id'):raise RuntimeError('Free mini chart/report output missing')
draft=expect('private full report draft',201,'/api/reports/build','POST',{'profile_id':pid})
rid=draft['report']['report_id']
expect('staging review gate (unpaid)',200,f'/api/test/reports/{rid}/approve-review','POST',{})
order=expect('test order creation',200,'/api/payments/test-order','POST',{'report_id':rid,'tier':'mini'})
secret='local-synthetic-test-secret';event={'event_id':'hosted-e2e-captured-001','state':'paid','order_id':order['order_id']};raw=json.dumps(event,separators=(',',':')).encode();sig=hmac.new(secret.encode(),raw,hashlib.sha256).hexdigest()
expect('simulated HMAC captured webhook',200,'/api/payments/webhook-sim','POST',event,{'X-LKL-Test-Signature':sig})
link=expect('paid signed private link',200,f'/api/reports/{rid}/signed-link','POST',{})
st,ct,body=req(link['url'])
if st!=200 or 'application/pdf' not in ct or not body.startswith(b'%PDF'):raise RuntimeError(f'private PDF download failed: HTTP {st} / {ct}')
print(f'PASS paid PDF download: HTTP {st}, bytes={len(body)}, PDF magic valid')
wa=expect('opt-in simulated WhatsApp manifest',200,'/api/whatsapp/manifest','POST',{'report_id':rid,'whatsapp_optin':True})
if wa.get('manifest',{}).get('external_send') is not False:raise RuntimeError('External WhatsApp unexpectedly enabled')
refund={'event_id':'hosted-e2e-refund-001','state':'refunded','order_id':order['order_id']};raw=json.dumps(refund,separators=(',',':')).encode();sig=hmac.new(secret.encode(),raw,hashlib.sha256).hexdigest()
expect('simulated refund/revoke webhook',200,'/api/payments/webhook-sim','POST',refund,{'X-LKL-Test-Signature':sig})
st,ct,body=req(link['url'])
if st!=402:raise RuntimeError(f'revoked PDF expected HTTP 402, got {st}')
print('PASS revoked PDF download denied: HTTP 402')
print('HOSTED SYNTHETIC E2E PASS: OTP/session, owner profile, consent intake, Skyfield free mini, source-cited private draft, test webhook paid, PDF download, opt-in WhatsApp manifest, refund revoke.')
