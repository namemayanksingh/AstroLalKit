from pathlib import Path
p=Path(r'C:\Users\Mayank\Desktop\AstroLalKitab\backend\app.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("TEST_MODE=os.getenv('LKL_TEST_MODE','1')=='1'", "TEST_MODE=os.getenv('LKL_TEST_MODE','0')=='1'")
needle="init()\ndef audit(actor,action,target,result):"
insert="""init()
@app.get('/')
def root():
 if TEST_MODE:return send_file(ROOT/'website'/'razorpay-test-checkout.html')
 return jsonify(service='Lal Kitab Lens local backend',status='ok'),200
@app.post('/api/test-fixture/session')
def test_fixture_session():
 if not TEST_MODE or request.remote_addr not in ('127.0.0.1','::1'):return jsonify(error='Local test fixture disabled'),403
 RATE.clear();CHALLENGES.clear();OTP_TRIES.clear();COOLDOWN.clear()
 phone='9876543210';u=phash(phone);uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'lkl-test-fixture:'+u))
 with db() as c:
  old=c.execute('SELECT id FROM users WHERE phone_hash=?',(u,)).fetchone()
  if old:uid=old['id']
  else:c.execute('INSERT INTO users(id,phone_hash,phone_enc,created) VALUES(?,?,?,?)',(uid,u,FERNET.encrypt(phone.encode()),int(time.time())))
  sid=secrets.token_urlsafe(32);c.execute('INSERT INTO sessions VALUES(?,?,?,?,?,0)',(sid,uid,'local test fixture',int(time.time()),int(time.time())+3600))
 session['sid']=sid;session.permanent=True;audit(uid,'test_fixture_session','localhost','test-only');return jsonify(ok=True,fixture='local-only',otp_rate_limit_reset=True),200
@app.get('/test-checkout')
def test_checkout_page():
 if not TEST_MODE:return jsonify(error='Test checkout disabled'),403
 return send_file(ROOT/'website'/'razorpay-test-checkout.html')
def audit(actor,action,target,result):"""
if needle not in s: raise SystemExit('patch anchor not found')
s=s.replace(needle,insert)
p.write_text(s,encoding='utf-8')
print('patched; TEST_MODE defaults OFF; local-only test fixture/root checkout gated by env')