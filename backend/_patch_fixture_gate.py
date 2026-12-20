from pathlib import Path
p=Path(r"C:\Users\Mayank\Desktop\AstroLalKitab\backend\app.py")
s=p.read_text(encoding="utf-8")
s=s.replace("RATE={};CHALLENGES={};OTP_TRIES={};COOLDOWN={}", "RATE={};CHALLENGES={};OTP_TRIES={};COOLDOWN={};FIXTURE_TOKENS={};FIXTURE_TOKEN_ISSUES={}")
old="""@app.post('/api/test-fixture/session')
def test_fixture_session():
 if not TEST_MODE or request.remote_addr not in ('127.0.0.1','::1'):return jsonify(error='Local test fixture disabled'),403
 RATE.clear();CHALLENGES.clear();OTP_TRIES.clear();COOLDOWN.clear()
 phone='9876543210';u=phash(phone);uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'lkl-test-fixture:'+u))
"""
new="""@app.post('/api/test-fixture/token')
def test_fixture_token():
 if not TEST_MODE or request.remote_addr not in ('127.0.0.1','::1'):return jsonify(error='Local test token issuer disabled'),403
 ip=str(request.remote_addr);now=time.time();issued=[x for x in FIXTURE_TOKEN_ISSUES.get(ip,[]) if now-x<3600]
 if len(issued)>=5:return jsonify(error='Token issuance rate limit reached'),429
 issued.append(now);FIXTURE_TOKEN_ISSUES[ip]=issued
 raw=secrets.token_urlsafe(32);digest=hashlib.sha256(raw.encode()).hexdigest()
 FIXTURE_TOKENS[digest]={'expires':now+1800,'used':False}
 audit(None,'fixture_token_issue',digest[:16],'test-only-30min-single-use')
 return jsonify(ok=True,token=raw,expires_in=1800,usage='Put token in checkout URL fragment; client POSTs it once to fixture session'),200
@app.post('/api/test-fixture/session')
def test_fixture_session():
 if not TEST_MODE:return jsonify(error='Test fixture disabled'),403
 v=request.get_json(silent=True) or {};raw=str(v.get('token',''));digest=hashlib.sha256(raw.encode()).hexdigest();entry=FIXTURE_TOKENS.get(digest);now=time.time()
 if not raw or not entry or entry.get('used') or now>entry.get('expires',0):
  audit(None,'fixture_session_gate',digest[:16] if raw else 'missing','denied-invalid-expired-or-replayed')
  return jsonify(error='Fixture token invalid, expired or already used'),403
 entry['used']=True
 audit(None,'fixture_session_gate',digest[:16],'accepted-single-use-test-token')
 phone='9876543210';u=phash(phone);uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'lkl-test-fixture:'+u))
"""
if old not in s: raise SystemExit("fixture route source not found")
s=s.replace(old,new)
p.write_text(s,encoding="utf-8")
html=Path(r"C:\Users\Mayank\Desktop\AstroLalKitab\website\razorpay-test-checkout.html")
h=html.read_text(encoding="utf-8")
h=h.replace("const API='http://127.0.0.1:5057/api';","const API='/api';")
h=h.replace("Starting local-only test fixture session…","Starting secure test fixture session…")
h=h.replace("const f=await fetch(API+'/test-fixture/session',{method:'POST',credentials:'include'});","const token=location.hash.slice(1);history.replaceState(null,'',location.pathname+location.search);if(!token){say('Missing one-time fixture token. Use the locally issued 30-minute test link.');return}const f=await fetch(API+'/test-fixture/session',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:JSON.stringify({token})});")
h=h.replace("Local test session established. Ready test report loaded.","One-time test fixture session established. Ready test report loaded.")
h=h.replace("Creating order on your local server…","Creating order on the same-origin test server…")
h=h.replace("Could not connect to local API: ","Could not connect to same-origin API: ")
html.write_text(h,encoding="utf-8")
