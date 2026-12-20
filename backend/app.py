from __future__ import annotations
import os,json,hmac,hashlib,secrets,time,uuid,re,sqlite3
from pathlib import Path
from datetime import timedelta
from functools import wraps
from flask import Flask,request,jsonify,session,send_file,g
from cryptography.fernet import Fernet
from werkzeug.security import generate_password_hash
APP_DIR=Path(__file__).resolve().parent;ROOT=APP_DIR if (APP_DIR/'rules_db.json').exists() else APP_DIR.parent;DATA=Path(os.getenv('LKL_DATA_DIR',str(ROOT/'backend_private'))).resolve();REPORTS=DATA/'reports';DB=DATA/'lkl.sqlite3';DATABASE_URL=os.getenv('DATABASE_URL','');DATA.mkdir(parents=True,exist_ok=True);REPORTS.mkdir(parents=True,exist_ok=True)
TEST_MODE=os.getenv('LKL_TEST_MODE','0')=='1'
if not TEST_MODE and (not os.getenv('LKL_SESSION_SECRET') or not os.getenv('LKL_DATA_KEY') or os.getenv('LKL_COOKIE_SECURE')!='1' or not os.getenv('LKL_ALLOWED_ORIGINS')): raise RuntimeError('Production fail-closed: session/data keys, secure cookie and allowed origins are required')
app=Flask(__name__);app.secret_key=os.getenv('LKL_SESSION_SECRET') or secrets.token_hex(32);app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SECURE=os.getenv('LKL_COOKIE_SECURE','0')=='1',SESSION_COOKIE_SAMESITE='None' if TEST_MODE else 'Lax',PERMANENT_SESSION_LIFETIME=timedelta(days=7),MAX_CONTENT_LENGTH=64*1024)
KEY_FILE=DATA/'local_fernet.key';DATA_KEY=os.getenv('LKL_DATA_KEY').encode() if os.getenv('LKL_DATA_KEY') else (KEY_FILE.read_bytes() if KEY_FILE.exists() else Fernet.generate_key());KEY_FILE.write_bytes(DATA_KEY) if not KEY_FILE.exists() else None;os.chmod(KEY_FILE,0o600);FERNET=Fernet(DATA_KEY);TEST_MODE=os.getenv('LKL_TEST_MODE','0')=='1';CATALOG={'mini':14900,'personal':79900,'Mini':14900,'Personalised':79900};RATE={};CHALLENGES={};OTP_TRIES={};COOLDOWN={};FIXTURE_TOKENS={};FIXTURE_TOKEN_ISSUES={}
class PgCompat:
 def __init__(self, conn): self.conn=conn
 def __enter__(self): return self
 def __exit__(self, typ, value, tb):
  if typ: self.conn.rollback()
  else: self.conn.commit()
  self.conn.close()
 def execute(self, sql, params=()):
  sql=sql.replace('INSERT OR IGNORE INTO','INSERT INTO')
  if sql.lstrip().upper().startswith('INSERT INTO') and 'ON CONFLICT' not in sql.upper(): sql=sql.rstrip().rstrip(';')+' ON CONFLICT DO NOTHING'
  return self.conn.execute(sql.replace('?','%s'),params)
 def executescript(self, sql):
  sql='\n'.join(line for line in sql.splitlines() if not line.lstrip().startswith('--'))
  for statement in sql.split(';'):
   if statement.strip(): self.execute(statement)
def db():
 if DATABASE_URL:
  import psycopg
  from psycopg.rows import dict_row
  return PgCompat(psycopg.connect(DATABASE_URL,connect_timeout=10,row_factory=dict_row))
 c=sqlite3.connect(DB,timeout=15);c.row_factory=sqlite3.Row;c.execute('PRAGMA foreign_keys=ON');return c
def init():
 if DATABASE_URL:
  sql=(Path(__file__).parent/'migrations'/'001_initial_postgres.sql').read_text(encoding='utf-8')
  with db() as c:c.executescript(sql)
 else:
  with db() as c:c.executescript('''CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,phone_hash TEXT UNIQUE,phone_enc BLOB,created INT,password_hash TEXT,pin_hash TEXT);CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY,user_id TEXT,device TEXT,created INT,expires INT,revoked INT DEFAULT 0);CREATE TABLE IF NOT EXISTS profiles(id TEXT PRIMARY KEY,owner_id TEXT,member_id TEXT,consent INT,birth_enc BLOB,created INT,deleted INT DEFAULT 0);CREATE TABLE IF NOT EXISTS family(id TEXT PRIMARY KEY,owner_id TEXT,invite_phone_hash TEXT,role TEXT,consent INT DEFAULT 0,member_id TEXT,created INT,revoked INT DEFAULT 0);CREATE TABLE IF NOT EXISTS reports(id TEXT PRIMARY KEY,profile_id TEXT,owner_id TEXT,order_id TEXT,free INT,status TEXT,path TEXT,created INT,object_key TEXT,sha256 TEXT,size_bytes INT);CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY,user_id TEXT,report_id TEXT,tier TEXT,amount INT,currency TEXT,status TEXT,created INT,refunded INT DEFAULT 0,provider_order_id TEXT UNIQUE,provider_payment_id TEXT UNIQUE,provider_status TEXT);CREATE TABLE IF NOT EXISTS webhook_events(id TEXT PRIMARY KEY,body_hash TEXT,state TEXT,created INT);CREATE TABLE IF NOT EXISTS audit(id TEXT PRIMARY KEY,actor TEXT,action TEXT,target TEXT,result TEXT,created INT);CREATE TABLE IF NOT EXISTS email_delivery(id TEXT PRIMARY KEY,owner_id TEXT,report_id TEXT,email_hash TEXT,status TEXT,attempts INT DEFAULT 0,last_error TEXT,provider_id TEXT,created INT,updated INT,consent INT DEFAULT 1,recipient_enc BLOB,UNIQUE(id));CREATE TABLE IF NOT EXISTS whatsapp_delivery_manifest(id TEXT PRIMARY KEY,owner_id TEXT,report_id TEXT,consent INT,status TEXT,external_send INT DEFAULT 0,created INT,opted_out INT DEFAULT 0);''')
init()
if not DATABASE_URL:
 with db() as _c:
  _report_cols={x[1] for x in _c.execute('PRAGMA table_info(reports)').fetchall()}
  for _name,_typ in [('object_key','TEXT'),('sha256','TEXT'),('size_bytes','INT')]:
   if _name not in _report_cols:_c.execute(f'ALTER TABLE reports ADD COLUMN {_name} {_typ}')
@app.get('/')
def root():
 return jsonify(service='Lal Kitab Lens backend',status='ok',test_mode=TEST_MODE,health='/api/health'),200
@app.post('/api/test-fixture/token')
def test_fixture_token():
 if not TEST_MODE or request.remote_addr not in ('127.0.0.1','::1'):return jsonify(error='Local test token issuer disabled'),403
 ip=str(request.remote_addr);now=time.time();issued=[x for x in FIXTURE_TOKEN_ISSUES.get(ip,[]) if now-x<3600]
 if len(issued)>=5:return jsonify(error='Token issuance rate limit reached'),429
 issued.append(now);FIXTURE_TOKEN_ISSUES[ip]=issued
 raw=secrets.token_urlsafe(32);digest=hashlib.sha256(raw.encode()).hexdigest()
 FIXTURE_TOKENS[digest]={'expires':now+3600,'used':False}
 audit(None,'fixture_token_issue',digest[:16],'test-only-60min-single-use')
 return jsonify(ok=True,token=raw,expires_in=3600,usage='Put token in checkout URL fragment; client POSTs it once to fixture session'),200
@app.post('/api/test-fixture/session')
def test_fixture_session():
 if not TEST_MODE:return jsonify(error='Test fixture disabled'),403
 v=request.get_json(silent=True) or {};raw=str(v.get('token',''));digest=hashlib.sha256(raw.encode()).hexdigest();entry=FIXTURE_TOKENS.get(digest);now=time.time()
 if not raw or not entry or entry.get('used') or now>entry.get('expires',0):
  audit(None,'fixture_session_gate',digest[:16] if raw else 'missing','denied-invalid-expired-or-replayed')
  return jsonify(error='Fixture token invalid, expired or already used'),403
 entry['used']=True
 audit(None,'fixture_session_gate',digest[:16],'accepted-single-use-test-token')
 phone='9876543210';u=phash(phone);uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'lkl-test-fixture:'+u));pid='rzp-provider-proof-profile';rid='rzp-provider-proof-report'
 with db() as c:
  old=c.execute('SELECT id FROM users WHERE phone_hash=?',(u,)).fetchone()
  if old:uid=old['id']
  else:c.execute('INSERT INTO users(id,phone_hash,phone_enc,created) VALUES(?,?,?,?)',(uid,u,FERNET.encrypt(phone.encode()),int(time.time())))
  c.execute('INSERT OR IGNORE INTO profiles(id,owner_id,member_id,consent,birth_enc,created,deleted) VALUES(?,?,?,?,?,?,0)',(pid,uid,None,1,enc({'test_fixture':True}),int(time.time())))
  c.execute('UPDATE profiles SET owner_id=?,consent=1,deleted=0 WHERE id=?',(uid,pid))
  report=c.execute('SELECT id FROM reports WHERE id=?',(rid,)).fetchone()
  if not report:
   pdf=next((x for x in REPORTS.glob('*.pdf') if x.is_file()),None)
   if pdf:c.execute('INSERT INTO reports(id,profile_id,owner_id,order_id,free,status,path,created) VALUES(?,?,?,?,?,?,?,?)',(rid,pid,uid,None,0,'ready',str(pdf),int(time.time())))
  else:c.execute('UPDATE reports SET profile_id=?,owner_id=?,status=\'ready\',free=0 WHERE id=?',(pid,uid,rid))
  sid=secrets.token_urlsafe(32);c.execute('INSERT INTO sessions VALUES(?,?,?,?,?,0)',(sid,uid,'local test fixture',int(time.time()),int(time.time())+3600))
 session['sid']=sid;session.permanent=True;audit(uid,'test_fixture_session','localhost','test-only-owned-ready-report');return jsonify(ok=True,fixture='local-only',otp_rate_limit_reset=True,report_id=rid),200
@app.get('/test-checkout')
def test_checkout_page():
 if not TEST_MODE:return jsonify(error='Test checkout disabled'),403
 return send_file(ROOT/'website'/'razorpay-test-checkout.html')
def audit(actor,action,target,result):
 with db() as c:c.execute('INSERT INTO audit VALUES(?,?,?,?,?,?)',(str(uuid.uuid4()),actor,action,target,result,int(time.time())))
def phash(p):return hashlib.sha256(('LKL-phone-v1:'+p).encode()).hexdigest()
def enc(v):return FERNET.encrypt(json.dumps(v,separators=(',',':')).encode())
def dec(v):return json.loads(FERNET.decrypt(v).decode())
def limited(key,n=10,w=60):
 now=time.time();a=[x for x in RATE.get(key,[]) if now-x<w]
 if len(a)>=n:return False
 a.append(now);RATE[key]=a;return True
def user():
 sid=session.get('sid')
 if not sid:return None
 with db() as c:r=c.execute('SELECT user_id FROM sessions WHERE id=? AND revoked=0 AND expires>?',(sid,int(time.time()))).fetchone()
 return r['user_id'] if r else None
def auth(fn):
 @wraps(fn)
 def f(*a,**k):
  u=user()
  if not u:return jsonify(error='Sign-in required'),401
  g.uid=u;return fn(*a,**k)
 return f
def profile_access(uid,pid,write=False):
 with db() as c:r=c.execute('SELECT p.*,f.role FROM profiles p LEFT JOIN family f ON f.member_id=p.member_id AND f.owner_id=p.owner_id AND f.revoked=0 WHERE p.id=? AND p.deleted=0',(pid,)).fetchone()
 if not r:return None
 if uid in (r['owner_id'],r['member_id']):return r
 if r['role']=='view' and not write:return r
 return None
def report_access(uid,rid):
 with db() as c:r=c.execute('SELECT r.*,p.owner_id po,p.member_id pm FROM reports r JOIN profiles p ON p.id=r.profile_id WHERE r.id=? AND r.status IN (\'review_pending\',\'ready\',\'paid\')',(rid,)).fetchone()
 return r if r and uid in (r['owner_id'],r['po'],r['pm']) else None
@app.after_request
def headers(r):r.headers.update({'X-Content-Type-Options':'nosniff','Referrer-Policy':'strict-origin-when-cross-origin','Cache-Control':'no-store','X-Frame-Options':'DENY'});return r
@app.get('/api/health')
def health():return jsonify(service='Lal Kitab Lens local backend',test_mode=TEST_MODE,production_ready=False,real_otp=False,real_payment=False,real_whatsapp=False)
@app.post('/api/auth/otp/request')
def otp_request():
 v=request.get_json(silent=True) or {};p=re.sub(r'\D','',str(v.get('phone','')))
 if not re.fullmatch(r'[6-9]\d{9}',p):return jsonify(error='Valid Indian phone required'),400
 key=phash(p)
 if not limited('ip:'+str(request.remote_addr),8,3600) or not limited('phone:'+key,4,3600):return jsonify(error='Rate limit reached'),429
 if time.time()<COOLDOWN.get(key,0):return jsonify(error='Resend cooldown active'),429
 code=f'{secrets.randbelow(1000000):06d}';ch=secrets.token_urlsafe(24);CHALLENGES[ch]={'p':p,'h':hashlib.sha256((ch+code).encode()).hexdigest(),'exp':time.time()+600,'tries':0,'used':False};COOLDOWN[key]=time.time()+45;audit(None,'otp_request',key,'local-simulated')
 return jsonify(challenge=ch,expires_in=600,resend_after=45,channel='SIMULATED_ONLY',test_code=code if TEST_MODE else None,delivery='No WhatsApp/SMS sent')
@app.post('/api/auth/otp/verify')
def otp_verify():
 v=request.get_json(silent=True) or {};ch=str(v.get('challenge',''));q=CHALLENGES.get(ch);code=str(v.get('code',''))
 if not q or q['used'] or time.time()>q['exp']:return jsonify(error='Code expired/invalid'),401
 tries=OTP_TRIES.get(q['p'],[]);tries=[x for x in tries if time.time()-x<600]
 if len(tries)>=5 or q['tries']>=5:return jsonify(error='Attempt limit reached'),429
 q['tries']+=1;tries.append(time.time());OTP_TRIES[q['p']]=tries
 if not hmac.compare_digest(hashlib.sha256((ch+code).encode()).hexdigest(),q['h']):audit(None,'otp_verify',phash(q['p']),'denied');return jsonify(error='Incorrect code'),401
 q['used']=True;u=str(uuid.uuid4());
 with db() as c:
  old=c.execute('SELECT id FROM users WHERE phone_hash=?',(phash(q['p']),)).fetchone()
  if old:u=old['id']
  else:c.execute('INSERT INTO users(id,phone_hash,phone_enc,created) VALUES(?,?,?,?)',(u,phash(q['p']),FERNET.encrypt(q['p'].encode()),int(time.time())))
  sid=secrets.token_urlsafe(32);c.execute('INSERT INTO sessions VALUES(?,?,?,?,?,0)',(sid,u,'local test device',int(time.time()),int(time.time())+604800))
 session['sid']=sid;session.permanent=True;audit(u,'login',sid,'ok');return jsonify(ok=True,account_created=not bool(old),session='server-backed HttpOnly cookie')
@app.post('/api/auth/logout-all')
@auth
def logout_all():
 with db() as c:c.execute('UPDATE sessions SET revoked=1 WHERE user_id=?',(g.uid,))
 session.clear();return jsonify(ok=True)
@app.post('/api/auth/password')
@auth
def password():
 p=str((request.get_json(silent=True) or {}).get('password',''))
 if len(p)<12:return jsonify(error='Password must be at least 12 characters'),400
 with db() as c:c.execute('UPDATE users SET password_hash=? WHERE id=?',(generate_password_hash(p,method='scrypt'),g.uid))
 return jsonify(ok=True,hash='scrypt; breach/common-password check not connected')
@app.post('/api/auth/pin')
@auth
def pin():
 p=str((request.get_json(silent=True) or {}).get('pin',''))
 if not re.fullmatch(r'\d{6}',p):return jsonify(error='Six digit PIN required'),400
 with db() as c:c.execute('UPDATE users SET pin_hash=? WHERE id=?',(generate_password_hash(p,method='scrypt'),g.uid))
 return jsonify(ok=True,hash='scrypt; device-bound unlock and lockout need hardening')
@app.post('/api/family/invite')
@auth
def invite():
 v=request.get_json(silent=True) or {};p=re.sub(r'\D','',str(v.get('phone','')));role=v.get('role')
 if not re.fullmatch(r'[6-9]\d{9}',p) or role not in ('member','view'):return jsonify(error='Invalid phone or role'),400
 fid=str(uuid.uuid4())
 with db() as c:c.execute('INSERT INTO family(id,owner_id,invite_phone_hash,role,created) VALUES(?,?,?,?,?)',(fid,g.uid,phash(p),role,int(time.time())))
 audit(g.uid,'family_invite',fid,'pending-member-verify-consent');return jsonify(invite_id=fid,status='pending',external_send=False)
@app.post('/api/family/accept')
@auth
def accept():
 v=request.get_json(silent=True) or {};fid=str(v.get('invite_id',''))
 if v.get('consent') is not True:return jsonify(error='Explicit member consent required'),400
 with db() as c:
  u=c.execute('SELECT phone_hash FROM users WHERE id=?',(g.uid,)).fetchone();i=c.execute('SELECT * FROM family WHERE id=? AND revoked=0 AND member_id IS NULL',(fid,)).fetchone()
  if not u or not i or u['phone_hash']!=i['invite_phone_hash']:return jsonify(error='Invite does not match verified phone'),403
  c.execute('UPDATE family SET member_id=?,consent=1 WHERE id=?',(g.uid,fid));pid=str(uuid.uuid4());c.execute('INSERT INTO profiles VALUES(?,?,?,?,?,?,0)',(pid,i['owner_id'],g.uid,1,enc({'empty':True}),int(time.time())))
 audit(g.uid,'family_accept',fid,'consented');return jsonify(ok=True,profile_id=pid,role=i['role'])
@app.post('/api/family/revoke')
@auth
def revoke():
 fid=str((request.get_json(silent=True) or {}).get('invite_id',''))
 with db() as c:
  i=c.execute('SELECT id FROM family WHERE id=? AND owner_id=?',(fid,g.uid)).fetchone()
  if not i:return jsonify(error='Not found'),404
  c.execute('UPDATE family SET revoked=1 WHERE id=?',(fid,));c.execute('UPDATE profiles SET deleted=1 WHERE member_id=(SELECT member_id FROM family WHERE id=?)',(fid,))
 audit(g.uid,'family_revoke',fid,'revoked');return jsonify(ok=True)
@app.post('/api/intake')
@auth
def intake():
 v=request.get_json(silent=True) or {};pid=str(v.get('profile_id',''));p=profile_access(g.uid,pid,True)
 if not p or p['role']=='view':return jsonify(error='Profile access denied'),403
 if v.get('consent') is not True:return jsonify(error='Reading consent required'),400
 b=v.get('birth') or {};d=str(b.get('date',''));t=str(b.get('time',''));city=str(b.get('city',''));country=str(b.get('country',''))
 if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',d) or not re.fullmatch(r'\d{2}:\d{2}',t) or len(city)>100 or len(country)>80:return jsonify(error='Date, time and birth city/country required; no street address'),400
 if v.get('focus') not in ('general','self_reflection','traditional_overview'):return jsonify(error='Invalid focus'),400
 payload={'date':d,'time':t,'city':city,'country':country,'focus':v['focus'],'consent_time':int(time.time()),'consent_version':'birth-reading-v1'}
 with db() as c:c.execute('UPDATE profiles SET birth_enc=?,consent=1 WHERE id=?',(enc(payload),pid))
 audit(g.uid,'birth_intake',pid,'encrypted-consented');return jsonify(ok=True,status='encrypted-intake-saved',chart='blocked until approved city-coordinate resolver is configured')
@app.post('/api/reports/build')
@auth
def build():
 v=request.get_json(silent=True) or {};p=profile_access(g.uid,str(v.get('profile_id','')),True)
 if not p or p['role']=='view':return jsonify(error='Profile access denied'),403
 b=dec(p['birth_enc'])
 if not b.get('date') or not p['consent']:return jsonify(error='Consented intake required'),400
 try:
  from build_actual_report import build_for_profile
  result=build_for_profile(str(v.get('profile_id','')),g.uid)
  return jsonify(ok=True,report=result,entitlement='unpaid-private',review='human review required before customer delivery'),201
 except (ValueError,PermissionError) as e:return jsonify(error=str(e),stage='blocked-fail-closed'),409
@app.post('/api/free-mini')
@auth
def free_mini():
 v=request.get_json(silent=True) or {};pid=str(v.get('profile_id',''));p=profile_access(g.uid,pid,True)
 if not p or p['role']=='view':return jsonify(error='Profile access denied'),403
 if v.get('consent') is not True or not p['consent']:return jsonify(error='Consented intake required'),400
 b=dec(p['birth_enc'])
 if not b.get('date') or not b.get('time'):return jsonify(error='Complete birth date/time and consent first'),400
 geo_path=ROOT/'backend'/'city_coordinates_test.json';geo_path=geo_path if geo_path.exists() else ROOT/'city_coordinates_test.json';geo=json.loads(geo_path.read_text(encoding='utf8'))
 key=(b['city'].strip().lower(),b['country'].strip().lower());loc=geo.get('|'.join(key))
 if not loc:return jsonify(error='Birth city is not in the reviewed coordinate list; no location is guessed.'),409
 try:
  import sys
  sys.path.insert(0,str(ROOT))
  from chart_engine import chart
  facts=chart(b['date'],b['time'],loc['lat'],loc['lon'],loc.get('tz',5.5))
  rules=json.loads((ROOT/'rules_db.json').read_text(encoding='utf8'))
  eligible={(r['graha'],int(r['teva_house'])):r for r in rules['rules'] if r.get('page_verified') and r.get('paid_report_eligible')}
  body_map={'Sun':'Sun','Moon':'Moon','Mercury':'Mercury','Venus':'Venus','Mars':'Mars','Jupiter':'Jupiter','Saturn':'Saturn','Rahu_mean':'Rahu','Ketu_mean':'Ketu'}
  match=None
  for body,graha in body_map.items():
   pos=facts['positions'].get(body,{})
   rule=eligible.get((graha,int(pos.get('lal_kitab_teva_house',0))))
   if rule:match={'graha':graha,'house':int(pos['lal_kitab_teva_house']),'rule':rule};break
  rid=str(uuid.uuid4())
  with db() as c:c.execute('INSERT INTO reports(id,profile_id,owner_id,order_id,free,status,path,created) VALUES(?,?,?,?,?,?,?,?)',(rid,pid,g.uid,None,1,'ready',None,int(time.time())))
  audit(g.uid,'free_mini_build',rid,'chart-calculated-one-source-match-or-none')
  theme=None
  if match:
   r=match['rule'];src=r['source'];u=src['original_urdu_edition_page']
   theme={'title':match['graha']+' in Teva house '+str(match['house']),'tradition_summary':r['original_text_summary'],'reflection':r['safe_modern_interpretation'],'citation':{'edition':'1942 original Urdu edition','printed_page':u['original_printed_page'],'scan_pdf_page':u['original_scan_pdf_page'],'url':u['original_scan_url']}}
  return jsonify(ok=True,report_id=rid,tier='free_mini',chart_engine=facts['engine'],chart_facts=facts['positions'],one_source_cited_theme=theme,locked_sections=['full planetary interpretation','cross-theme synthesis','extended reflection journal','downloadable paid PDF'],disclaimer='Traditional astrology reflection only, not scientific prediction or professional advice. No outcome is guaranteed.',human_review='Editorial review pending; free mini is an automated preview.'),201
 except (ValueError,KeyError,TypeError) as e:return jsonify(error='Chart or source interpretation unavailable; fail closed',reason=str(e)[:180]),409

@app.post('/api/payments/test-order')
@auth
def order():
 v=request.get_json(silent=True) or {};tier=str(v.get('tier',''));rid=str(v.get('report_id',''));r=report_access(g.uid,rid)
 if tier not in CATALOG:return jsonify(error='Unknown tier'),400
 if not r or r['status']!='ready':return jsonify(error='Ready owned report required'),403
 oid=str(uuid.uuid4());amt=CATALOG[tier]
 with db() as c:c.execute('INSERT INTO orders(id,user_id,report_id,tier,amount,currency,status,created,refunded) VALUES(?,?,?,?,?,?,?,?,0)',(oid,g.uid,rid,tier,amt,'INR','created',int(time.time())))
 return jsonify(order_id=oid,amount_paise=amt,currency='INR',checkout='Local simulator only; Razorpay test keys/provider not configured')
@app.post('/api/payments/razorpay-checkout-callback')
def razorpay_checkout_callback():
 # Keep raw callback HMAC evidence: never store payment/order IDs beyond masked audit fields.
 body=request.get_data(cache=True)
 v=request.get_json(silent=True) or {}
 order_id=str(v.get('razorpay_order_id',''))
 payment_id=str(v.get('razorpay_payment_id',''))
 signature=str(v.get('razorpay_signature',''))
 secret=os.getenv('RAZORPAY_KEY_SECRET','')
 evidence={'body_sha256':hashlib.sha256(body).hexdigest(),'order_id_tail':order_id[-8:],
          'payment_id_tail':payment_id[-8:],'signature_present':bool(signature),
          'signature_length':len(signature),'received_at':int(time.time())}
 if not secret or not order_id or not payment_id or not signature:
  audit(None,'razorpay_checkout_callback',evidence['payment_id_tail'],'reject-missing-secret-or-fields')
  return jsonify(ok=False,error='Callback verification not configured or required fields missing',evidence=evidence),503
 expected=hmac.new(secret.encode(),(order_id+'|'+payment_id).encode(),hashlib.sha256).hexdigest()
 valid=hmac.compare_digest(expected,signature)
 evidence['hmac_valid']=valid
 audit(None,'razorpay_checkout_callback',evidence['payment_id_tail'],'verified' if valid else 'invalid-signature')
 if not valid:return jsonify(ok=False,error='Invalid checkout callback signature',evidence=evidence),401
 with db() as c:
  o=c.execute('SELECT * FROM orders WHERE provider_order_id=?',(order_id,)).fetchone()
  if not o:return jsonify(ok=False,error='Verified provider order not mapped to app order',evidence=evidence),404
  c.execute('UPDATE orders SET provider_payment_id=?,provider_status=? WHERE id=?',(payment_id,'callback-signature-verified',o['id']))
 return jsonify(ok=True,signature_verified=True,provider_payment_id_tail=payment_id[-8:],state='callback verified; payment capture/provider fetch still required'),200

@app.post('/api/payments/webhook-sim')
def webhook():
 if not TEST_MODE:return jsonify(error='Test simulator disabled'),403
 body=request.get_data(cache=True);secret=os.getenv('LKL_TEST_WEBHOOK_SECRET','local-synthetic-test-secret');sig=request.headers.get('X-LKL-Test-Signature','');want=hmac.new(secret.encode(),body,hashlib.sha256).hexdigest()
 if not hmac.compare_digest(want,sig):return jsonify(error='Invalid HMAC'),401
 v=request.get_json(silent=True) or {};event=str(v.get('event_id',''));state=str(v.get('state',''));oid=str(v.get('order_id',''))
 if not event or state not in ('paid','refunded'):return jsonify(error='Invalid event'),400
 with db() as c:
  if c.execute('SELECT id FROM webhook_events WHERE id=?',(event,)).fetchone():return jsonify(ok=True,duplicate=True)
  o=c.execute('SELECT * FROM orders WHERE id=?',(oid,)).fetchone()
  if not o:return jsonify(error='Unknown order'),404
  if state=='paid':c.execute('UPDATE orders SET status=\'paid\' WHERE id=?',(oid,));c.execute('UPDATE reports SET status=\'paid\',order_id=? WHERE id=?',(oid,o['report_id']))
  else:c.execute('UPDATE orders SET status=\'refunded\',refunded=1 WHERE id=?',(oid,));c.execute('UPDATE reports SET status=\'revoked\' WHERE id=?',(o['report_id'],))
  c.execute('INSERT INTO webhook_events VALUES(?,?,?,?)',(event,hashlib.sha256(body).hexdigest(),state,int(time.time())))
 audit(o['user_id'],'payment_'+state,oid,'simulated');return jsonify(ok=True,entitlement=state,test_only=True)
@app.post('/api/reports/<rid>/signed-link')
@auth
def signed_link(rid):
 from itsdangerous import URLSafeTimedSerializer
 r=report_access(g.uid,rid)
 if not r:return jsonify(error='Report not found/unauthorized'),404
 if not r['free'] and r['status']!='paid':return jsonify(error='Payment entitlement required'),402
 token=URLSafeTimedSerializer(app.secret_key,salt='lkl-private-report-v1').dumps({'report':rid,'user':g.uid})
 return jsonify(url='/api/private-report/'+rid+'?token='+token,expires_seconds=900,revocable='session/order entitlement check at download',private=True)
@app.get('/api/private-report/<rid>')
def private_link_download(rid):
 from itsdangerous import URLSafeTimedSerializer,BadSignature,SignatureExpired
 token=request.args.get('token','')
 try:data=URLSafeTimedSerializer(app.secret_key,salt='lkl-private-report-v1').loads(token,max_age=900)
 except (BadSignature,SignatureExpired):return jsonify(error='Signed report link expired or invalid'),403
 if data.get('report')!=rid:return jsonify(error='Report link mismatch'),403
 with db() as c:r=c.execute('SELECT * FROM reports WHERE id=?',(rid,)).fetchone()
 if not r or data.get('user') not in (r['owner_id'],):return jsonify(error='Report ownership denied'),403
 if not r['free'] and r['status']!='paid':return jsonify(error='Entitlement revoked or unpaid'),402
 from private_storage import read_pdf
 artifact=read_pdf(r['path']) if r['path'] else None
 if artifact is None:return jsonify(error='Private artifact unavailable'),404
 return send_file(artifact,as_attachment=True,download_name='Lal-Kitab-Lens-Report.pdf',mimetype='application/pdf')
@app.get('/api/reports/<rid>/download')
@auth
def download(rid):
 r=report_access(g.uid,rid)
 if not r:return jsonify(error='Report not found/unauthorized'),404
 if not r['free'] and r['status']!='paid':return jsonify(error='Payment entitlement required'),402
 from private_storage import read_pdf
 artifact=read_pdf(r['path']) if r['path'] else None
 if artifact is None:return jsonify(error='Private report unavailable'),404
 return send_file(artifact,as_attachment=True,download_name='Lal-Kitab-Lens-Report.pdf',mimetype='application/pdf')
@app.post('/api/profiles/<pid>/delete')
@auth
def delete_profile(pid):
 v=request.get_json(silent=True) or {}
 if v.get('confirm') is not True:return jsonify(error='Explicit deletion confirmation required'),400
 p=profile_access(g.uid,pid,True)
 if not p or p['role']=='view':return jsonify(error='Profile deletion denied'),403
 with db() as c:c.execute('UPDATE profiles SET deleted=1,birth_enc=? WHERE id=?',(enc({'deleted':True,'deleted_at':int(time.time())}),pid));c.execute('UPDATE reports SET status=\'revoked\' WHERE profile_id=?',(pid,))
 audit(g.uid,'profile_delete',pid,'birth data erased from application record; backups/retention policy need production enforcement');return jsonify(ok=True,deleted=True,report_access='revoked',backup_retention='production policy not yet configured')
@app.get('/api/profiles/<pid>/reports')
@auth
def reports(pid):
 if not profile_access(g.uid,pid):return jsonify(error='Profile access denied'),404
 with db() as c:a=c.execute('SELECT id,status,free,created FROM reports WHERE profile_id=?',(pid,)).fetchall()
 return jsonify(reports=[dict(x) for x in a])
@app.get('/api/account/sessions')
@auth
def sessions():
 with db() as c:a=c.execute('SELECT id,device,created,expires,revoked FROM sessions WHERE user_id=?',(g.uid,)).fetchall()
 return jsonify(sessions=[dict(x) for x in a])
@app.get('/api/account/audit')
@auth
def audit_view():
 with db() as c:a=c.execute('SELECT action,target,result,created FROM audit WHERE actor=? ORDER BY created DESC LIMIT 100',(g.uid,)).fetchall()
 return jsonify(events=[dict(x) for x in a])
@app.post('/api/bot/turn')
@auth
def bot():
 q=str((request.get_json(silent=True) or {}).get('message','')).lower();answers={'price':'Free mini, Ã¢â€šÂ¹149 Mini, Ã¢â€šÂ¹799 Personalised. Flat prices; test checkout only.','refund':'Refund terms are shown before checkout; test refund revokes report entitlement.','catalogue':'Traditional terms are belief-based reflection. No cure or guaranteed money/outcome claims.','intake':'I guide birth date/time and birth city/country. Consent is required; no street address needed.','payment':'Paid PDFs require server verified entitlement; browser callbacks cannot unlock them.','report':'Report generation is blocked until city coordinates, chart validation and cited source coverage are verified.'};k=next((x for x in answers if x in q),None);return jsonify(answer=answers.get(k,'I can explain intake, prices, privacy and source catalogue. I will not invent doctrine; personal interpretation needs verified sources and human review.'),guardrail='No medical/financial advice, guaranteed outcomes or invented doctrine',human_escalation='Support referral',mode='local rule-based test bot')
# Email-first PDF delivery. Provider sends are disabled until verified opt-in + provider config + live gate.
@app.post('/api/reports/<rid>/email-delivery')
@auth
def email_delivery(rid):
 v=request.get_json(silent=True) or {};r=report_access(g.uid,rid)
 if not r or (not r['free'] and r['status']!='paid'):return jsonify(error='Owned entitled report required'),403
 addr=str(v.get('email','')).strip().lower()
 if not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",addr) or v.get('email_optin') is not True:return jsonify(error='Valid email and explicit email delivery consent required'),400
 if not TEST_MODE and os.getenv('LKL_ENABLE_EMAIL_DELIVERY','0')!='1':return jsonify(error='Email delivery disabled pending production approval'),503
 delivery=str(uuid.uuid4());status='queued_test' if TEST_MODE else 'queued'
 with db() as c:
  c.execute("INSERT INTO email_delivery(id,owner_id,report_id,email_hash,status,attempts,created,updated,recipient_enc) VALUES(?,?,?,?,?,?,?,?,?)",(delivery,g.uid,rid,hashlib.sha256(addr.encode()).hexdigest(),status,0,int(time.time()),int(time.time()),FERNET.encrypt(addr.encode())))
 audit(g.uid,'email_delivery_request',delivery,'explicit-optin-queued-no-secret-or-address-in-audit')
 return jsonify(ok=True,delivery_id=delivery,status=status,channel='email',external_send=False if TEST_MODE else 'provider_not_connected',report_download='/api/reports/'+rid+'/signed-link',consent_recorded=True),202

@app.post('/api/email/provider-send-test')
def email_provider_send_test():
 if not TEST_MODE:return jsonify(error='Test-only provider probe disabled'),403
 # No send: verify configuration presence without exposing sender/API key values.
 provider=os.getenv('LKL_EMAIL_PROVIDER','')
 key=os.getenv('LKL_EMAIL_API_KEY','')
 return jsonify(provider_configured=provider in ('resend','postmark','ses'),credential_present=bool(key),sender_configured=bool(os.getenv('LKL_EMAIL_FROM','')),external_send=False,mode='test'),200

@app.post('/api/email/provider-dispatch')
@auth
def email_provider_dispatch():
 v=request.get_json(silent=True) or {};did=str(v.get('delivery_id',''))
 with db() as c:
  d=c.execute('SELECT * FROM email_delivery WHERE id=? AND owner_id=?',(did,g.uid)).fetchone()
 if not d:return jsonify(error='Delivery not found'),404
 if d['status'] not in ('queued','queued_test','retry') or d['attempts']>=5:return jsonify(error='Delivery not retryable'),409
 if TEST_MODE:
  # Explicit real-provider test send is allowed only to a fixed owner-approved recipient allowlist.
  # It cannot send to customer addresses and is independently disabled by default.
  if os.getenv('LKL_TEST_EMAIL_REAL_SEND','0')!='1':return jsonify(ok=True,status='test_dispatch_accepted',external_send=False,attempt=d['attempts']+1),202
  allow={x.strip().lower() for x in os.getenv('LKL_TEST_EMAIL_ALLOWLIST','').split(',') if x.strip()}
  with db() as c: enc_addr=c.execute('SELECT recipient_enc FROM email_delivery WHERE id=?',(did,)).fetchone()['recipient_enc']
  addr=FERNET.decrypt(enc_addr).decode().lower()
  if not allow or addr not in allow:return jsonify(error='Test provider send blocked: recipient not in owner allowlist'),403
  if os.getenv('LKL_EMAIL_PROVIDER','').lower() not in ('gmail_smtp','resend','postmark'):return jsonify(error='Test email provider not supported'),503
  if os.getenv('LKL_EMAIL_PROVIDER','').lower()=='gmail_smtp' and (not os.getenv('LKL_GMAIL_USER') or not os.getenv('LKL_GMAIL_APP_PASSWORD')):return jsonify(error='Gmail SMTP credentials missing'),503
  if os.getenv('LKL_EMAIL_PROVIDER','').lower() in ('resend','postmark') and (not os.getenv('LKL_EMAIL_API_KEY') or not os.getenv('LKL_EMAIL_FROM')):return jsonify(error='Email API provider credentials missing'),503
  from email_provider import send
  try:
   r=report_access(g.uid,d['report_id'])
   if not r or (not r['free'] and r['status']!='paid'):return jsonify(error='Report entitlement revoked; no email sent'),403
   from itsdangerous import URLSafeTimedSerializer
   token=URLSafeTimedSerializer(app.secret_key,salt='lkl-private-report-v1').dumps({'report':d['report_id'],'user':g.uid})
   base=os.getenv('LKL_PUBLIC_BASE_URL','').rstrip('/')
   if not base.startswith('https://'):raise RuntimeError('HTTPS public base URL required')
   link=base+'/api/private-report/'+d['report_id']+'?token='+token
   msgid=send(addr,'AstroLalKit staging provider test',f'<p>Owner-approved staging test email.</p><p><a href=\"{link}\">Open test report link</a></p><p>No birth details included.</p>',f'Staging provider test email. Report link: {link}. No birth details included.')
   with db() as c:c.execute('UPDATE email_delivery SET attempts=attempts+1,status=?,provider_id=?,last_error=NULL,updated=? WHERE id=?',('sent',msgid,int(time.time()),did))
   audit(g.uid,'email_provider_test_send',did,'allowlisted-test-recipient-provider-accepted')
   return jsonify(ok=True,status='sent',provider_message_id=msgid,external_send=True,test_only=True,attempt=d['attempts']+1),202
  except Exception as e:
   with db() as c:c.execute('UPDATE email_delivery SET attempts=attempts+1,status=?,last_error=?,updated=? WHERE id=?',('failed',str(e)[:300],int(time.time()),did))
   audit(g.uid,'email_provider_test_error',did,'failed-redacted')
   return jsonify(error='Test provider send failed',status='failed'),502
 if os.getenv('LKL_ENABLE_EMAIL_DELIVERY')!='1' or os.getenv('LKL_EMAIL_PROVIDER','resend').lower() not in ('resend','gmail_smtp') or (os.getenv('LKL_EMAIL_PROVIDER','resend').lower()=='resend' and (not os.getenv('LKL_EMAIL_API_KEY') or not os.getenv('LKL_EMAIL_FROM'))) or (os.getenv('LKL_EMAIL_PROVIDER','resend').lower()=='gmail_smtp' and (not os.getenv('LKL_GMAIL_USER') or not os.getenv('LKL_GMAIL_APP_PASSWORD'))):return jsonify(error='Email provider not configured or disabled'),503
 # Live provider dispatch: address is encrypted at rest, only transiently decrypted for this send.
 from itsdangerous import URLSafeTimedSerializer
 from email_provider import send
 try:
  with db() as c:
   c.execute('UPDATE email_delivery SET attempts=attempts+1,updated=? WHERE id=?',(int(time.time()),did))
   d=c.execute('SELECT * FROM email_delivery WHERE id=? AND owner_id=?',(did,g.uid)).fetchone()
  r=report_access(g.uid,d['report_id'])
  if not r or (not r['free'] and r['status']!='paid'):return jsonify(error='Report entitlement revoked; no email sent'),403
  with db() as c:
   enc_addr=c.execute('SELECT recipient_enc FROM email_delivery WHERE id=?',(did,)).fetchone()['recipient_enc']
  addr=FERNET.decrypt(enc_addr).decode()
  token=URLSafeTimedSerializer(app.secret_key,salt='lkl-private-report-v1').dumps({'report':d['report_id'],'user':g.uid})
  base=os.getenv('LKL_PUBLIC_BASE_URL','').rstrip('/')
  if not base.startswith('https://'):raise RuntimeError('HTTPS public base URL required')
  link=base+'/api/private-report/'+d['report_id']+'?token='+token
  msgid=send(addr,'Your Lal Kitab Lens report',f'<p>Your requested report is ready.</p><p><a href="{link}">Download your private PDF report</a></p><p>Link expires in 15 minutes. Sign in again to request a new one.</p>',f'Your report is ready: {link} (link expires in 15 minutes)')
  with db() as c:c.execute('UPDATE email_delivery SET status=?,provider_id=?,last_error=NULL,updated=? WHERE id=?',('sent',msgid,int(time.time()),did))
  audit(g.uid,'email_provider_send',did,'provider-accepted;no-birth-data-in-message')
  return jsonify(ok=True,status='sent',provider_message_id=msgid,attempt=d['attempts']+1),202
 except Exception as e:
  with db() as c:
   row=c.execute('SELECT attempts FROM email_delivery WHERE id=?',(did,)).fetchone();attempts=row['attempts'] if row else 0
   retry=attempts<5 and ('HTTP 429' in str(e) or 'HTTP 5' in str(e) or 'timed out' in str(e).lower() or 'urlopen' in str(e).lower())
   c.execute('UPDATE email_delivery SET status=?,last_error=?,updated=? WHERE id=?',('retry' if retry else 'failed',str(e)[:300],int(time.time()),did))
  audit(g.uid,'email_provider_error',did,'retryable' if retry else 'failed-redacted')
  return jsonify(error='Provider send failed',status='retry' if retry else 'failed',attempt=attempts),502

@app.post('/api/email/provider-events')
def email_provider_events():
 if TEST_MODE and os.getenv('LKL_TEST_WEBHOOK_EVENTS','0')!='1':return jsonify(ok=True,test_only=True,external_send=False),200
 from provider_webhooks import verify_resend,RESEND_STATE
 raw=request.get_data(cache=True);ok,eid=verify_resend(raw,request.headers,os.getenv('LKL_EMAIL_WEBHOOK_SECRET',''))
 if not ok:return jsonify(error='Invalid or stale Resend webhook signature'),401
 try:v=json.loads(raw);event=v.get('type','');data=v.get('data') or {};provider_id=str(data.get('email_id') or data.get('id') or '')
 except Exception:return jsonify(error='Invalid event body'),400
 state=RESEND_STATE.get(event)
 if not state or not provider_id:return jsonify(error='Unsupported event or missing email id'),400
 with db() as c:
  if c.execute('SELECT id FROM webhook_events WHERE id=?',(eid,)).fetchone():return jsonify(ok=True,duplicate=True),200
  d=c.execute('SELECT id,attempts,status FROM email_delivery WHERE provider_id=?',(provider_id,)).fetchone()
  if not d:return jsonify(error='Provider message not mapped'),404
  next_state='retry' if state=='retry' and d['attempts']<5 else ('failed' if state=='retry' else state)
  c.execute('UPDATE email_delivery SET status=?,last_error=?,updated=? WHERE id=?',(next_state,'provider_'+event,int(time.time()),d['id']))
  c.execute('INSERT INTO webhook_events VALUES(?,?,?,?)',(eid,hashlib.sha256(raw).hexdigest(),event,int(time.time())))
 audit(None,'resend_webhook_'+event,d['id'],'verified-idempotent-state-update')
 return jsonify(ok=True,event=event,status=next_state),200

@app.post('/api/whatsapp/manifest')
@auth
def wa():
 v=request.get_json(silent=True) or {};r=report_access(g.uid,str(v.get('report_id','')))
 if not r or r['status']!='paid':return jsonify(error='Paid owned report required'),403
 if v.get('whatsapp_optin') is not True:return jsonify(error='Explicit WhatsApp opt-in required'),400
 delivery_id=str(uuid.uuid4())
 with db() as c:c.execute('INSERT INTO whatsapp_delivery_manifest(id,owner_id,report_id,consent,status,external_send,created,opted_out) VALUES(?,?,?,?,?,?,?,0)',(delivery_id,g.uid,r['id'],1,'SIMULATED_QUEUED',0,int(time.time())))
 audit(g.uid,'whatsapp_manifest',delivery_id,'explicit-optin-simulated-no-external-send')
 return jsonify(manifest={'delivery_id':delivery_id,'report_id':r['id'],'template':'lkl_report_ready_v1','status':'SIMULATED_QUEUED','consent':True,'external_send':False,'signed_link':'server-authorized report endpoint only; no direct object URL','opt_out':'/api/whatsapp/opt-out'})
@app.post('/api/whatsapp/opt-out')
@auth
def wa_out():
 with db() as c:c.execute('UPDATE whatsapp_delivery_manifest SET opted_out=1,status=\'OPTED_OUT\' WHERE owner_id=?',(g.uid,))
 audit(g.uid,'whatsapp_optout',g.uid,'manifest-optout-recorded');return jsonify(ok=True,external_send=False)
@app.errorhandler(413)
def large(e):return jsonify(error='Request too large'),413
# Razorpay TEST gateway integration (provider-backed test mode only)
def _load_local_env():
 envfile=Path(__file__).resolve().parent/'.env'
 if envfile.exists():
  for line in envfile.read_text(encoding='utf-8').splitlines():
   line=line.strip()
   if not line or line.startswith('#') or '=' not in line: continue
   k,v=line.split('=',1);k=k.strip();v=v.strip().strip('"').strip("'")
   if k and k not in os.environ: os.environ[k]=v
_load_local_env()
if not DATABASE_URL:
 with db() as _c:
  _cols={x[1] for x in _c.execute('PRAGMA table_info(orders)').fetchall()}
  for _name,_typ in [('provider_order_id','TEXT'),('provider_payment_id','TEXT'),('provider_status','TEXT')]:
   if _name not in _cols: _c.execute(f'ALTER TABLE orders ADD COLUMN {_name} {_typ}')
def _razorpay_ready():
 return bool(os.getenv('RAZORPAY_KEY_ID','').startswith('rzp_test_') and os.getenv('RAZORPAY_KEY_SECRET','') and os.getenv('RAZORPAY_WEBHOOK_SECRET',''))
def _razorpay_request(method,path,payload=None):
 import urllib.request,urllib.error,base64
 authz=base64.b64encode((os.getenv('RAZORPAY_KEY_ID','')+':'+os.getenv('RAZORPAY_KEY_SECRET','')).encode()).decode()
 data=json.dumps(payload).encode() if payload is not None else None
 req=urllib.request.Request('https://api.razorpay.com/v1/'+path,data=data,method=method,headers={'Authorization':'Basic '+authz,'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=20) as res:return res.status,json.loads(res.read().decode())
 except urllib.error.HTTPError as e:
  try: body=json.loads(e.read().decode())
  except Exception: body={'error':{'description':'Provider error; response redacted'}}
  return e.code,body
@app.post('/api/reports/<rid>/paid-test-entitlement')
@auth
def paid_test_entitlement(rid):
 if not TEST_MODE:return jsonify(error='Test-only entitlement route disabled'),403
 r=report_access(g.uid,rid)
 if not r or r['status']!='ready' or r['free']:return jsonify(error='Owned ready paid-tier report required'),403
 v=request.get_json(silent=True) or {};tier=str(v.get('tier',''))
 if tier not in ('mini','personal'):return jsonify(error='Select Mini â‚¹149 or Personalised â‚¹799'),400
 oid=str(uuid.uuid4());amount=CATALOG[tier]
 with db() as c:
  c.execute('INSERT INTO orders(id,user_id,report_id,tier,amount,currency,status,created,refunded) VALUES(?,?,?,?,?,?,?,?,0)',(oid,g.uid,rid,tier,amount,'INR','paid',int(time.time())))
  c.execute('UPDATE reports SET status=?,order_id=? WHERE id=?',('paid',oid,rid))
 audit(g.uid,'test_entitlement',oid,'local-test-only-no-money')
 return jsonify(ok=True,entitlement='paid-test',order_id=oid,report_id=rid,tier=tier,amount_paise=amount,external_payment=False,production_ready=False),200

@app.post('/api/test/reports/<rid>/approve-review')
@auth
def test_review_gate(rid):
 if not TEST_MODE:return jsonify(error='Staging review gate is test-only'),403
 r=report_access(g.uid,rid)
 if not r or r['status']!='review_pending' or r['free']:return jsonify(error='Only owned unpaid private draft can be staged for test checkout'),403
 with db() as c:c.execute('UPDATE reports SET status=' + "'ready'" + ' WHERE id=?',(rid,))
 audit(g.uid,'test_review_gate',rid,'test-only-unpaid-ready')
 return jsonify(ok=True,status='test-only-ready-for-Razorpay-test-checkout',customer_delivery=False,production_review_required=True),200

@app.post('/api/payments/razorpay/test-order')
@auth
def razorpay_test_order():
 if not _razorpay_ready():return jsonify(error='Razorpay test credentials or webhook secret missing; local env presence check only'),503
 v=request.get_json(silent=True) or {};tier=str(v.get('tier',''));rid=str(v.get('report_id',''));r=report_access(g.uid,rid)
 if tier not in CATALOG or not r or r['status']!='ready':return jsonify(error='Valid tier and ready owned report required'),403
 oid=str(uuid.uuid4());amt=CATALOG[tier]
 with db() as c:c.execute('INSERT INTO orders(id,user_id,report_id,tier,amount,currency,status,created,refunded) VALUES(?,?,?,?,?,?,?,?,0)',(oid,g.uid,rid,tier,amt,'INR','provider_pending',int(time.time())))
 status,provider=_razorpay_request('POST','orders',{'amount':amt,'currency':'INR','receipt':oid,'notes':{'internal_order_id':oid,'report_id':rid,'tier':tier}})
 if status not in (200,201) or not provider.get('id'):
  with db() as c:c.execute('UPDATE orders SET status=?,provider_status=? WHERE id=?',('provider_failed','create_failed',oid))
  return jsonify(error='Razorpay test order creation failed',provider_http=status,provider_error=provider.get('error',{}).get('description','redacted')),502
 with db() as c:c.execute('UPDATE orders SET provider_order_id=?,provider_status=?,status=? WHERE id=?',(provider['id'],provider.get('status','created'),'created',oid))
 return jsonify(internal_order_id=oid,razorpay_order_id=provider['id'],amount=amt,currency='INR',key_id=os.getenv('RAZORPAY_KEY_ID'),checkout='Razorpay Checkout.js test mode; client must call this server endpoint first'),201
@app.post('/api/payments/razorpay/verify-test-payment')
@auth
def razorpay_verify_test_payment():
 if not _razorpay_ready():return jsonify(error='Razorpay test credentials or webhook secret missing'),503
 v=request.get_json(silent=True) or {};oid=str(v.get('internal_order_id',''));po=str(v.get('razorpay_order_id',''));pp=str(v.get('razorpay_payment_id',''));sig=str(v.get('razorpay_signature',''))
 with db() as c:o=c.execute('SELECT * FROM orders WHERE id=? AND user_id=?',(oid,g.uid)).fetchone()
 if not o or not po or not pp or po!=o['provider_order_id']:return jsonify(error='Order ownership/provider order mismatch'),403
 expected=hmac.new(os.getenv('RAZORPAY_KEY_SECRET','').encode(),(po+'|'+pp).encode(),hashlib.sha256).hexdigest()
 if not hmac.compare_digest(expected,sig):return jsonify(error='Invalid checkout signature'),401
 st,payment=_razorpay_request('GET','payments/'+pp)
 if st!=200 or payment.get('order_id')!=po or payment.get('amount')!=o['amount'] or payment.get('currency')!='INR' or payment.get('status') not in ('captured','authorized'):
  return jsonify(error='Provider payment state/amount/currency mismatch; entitlement not granted'),409
 with db() as c:c.execute('UPDATE orders SET status=?,provider_payment_id=?,provider_status=? WHERE id=?',('paid',pp,payment.get('status'),oid));c.execute('UPDATE reports SET status=?,order_id=? WHERE id=?',('paid',oid,o['report_id']))
 audit(g.uid,'razorpay_test_paid',oid,'provider-api-verified');return jsonify(ok=True,entitlement='paid',provider='Razorpay test mode',report_id=o['report_id']),200
@app.post('/api/payments/razorpay/test-webhook')
def razorpay_test_webhook():
 secret=os.getenv('RAZORPAY_WEBHOOK_SECRET','');body=request.get_data(cache=True);sig=request.headers.get('X-Razorpay-Signature','')
 if not secret:return jsonify(error='Webhook secret not configured'),503
 expected=hmac.new(secret.encode(),body,hashlib.sha256).hexdigest()
 if not hmac.compare_digest(expected,sig):return jsonify(error='Invalid Razorpay webhook signature'),401
 v=request.get_json(silent=True) or {};event_id=str(v.get('id',''));event=str(v.get('event',''));pay=((v.get('payload') or {}).get('payment') or {}).get('entity') or {};po=str(pay.get('order_id',''));pp=str(pay.get('id',''));amt=pay.get('amount');currency=pay.get('currency');state=pay.get('status')
 if not event_id or event not in ('payment.captured','order.paid','payment.failed','payment.refunded'):return jsonify(error='Unsupported event'),400
 with db() as c:
  if c.execute('SELECT id FROM webhook_events WHERE id=?',(event_id,)).fetchone():return jsonify(ok=True,duplicate=True),200
  o=c.execute('SELECT * FROM orders WHERE provider_order_id=?',(po,)).fetchone()
  if not o:return jsonify(error='Provider order not mapped to internal order'),404
  if event in ('payment.captured','order.paid'):
   if amt!=o['amount'] or currency!='INR' or state!='captured':return jsonify(error='Amount/currency/status mismatch'),409
   c.execute('UPDATE orders SET status=?,provider_payment_id=?,provider_status=? WHERE id=?',('paid',pp,state,o['id']));c.execute('UPDATE reports SET status=?,order_id=? WHERE id=?',('paid',o['id'],o['report_id']))
  elif event=='payment.refunded':
   c.execute('UPDATE orders SET status=?,refunded=1,provider_status=? WHERE id=?',('refunded',state,o['id']));c.execute('UPDATE reports SET status=? WHERE id=?',('revoked',o['report_id']))
  else:c.execute('UPDATE orders SET status=?,provider_status=? WHERE id=?',('failed',state,o['id']))
  c.execute('INSERT INTO webhook_events VALUES(?,?,?,?)',(event_id,hashlib.sha256(body).hexdigest(),event,int(time.time())))
 audit(o['user_id'],'razorpay_webhook_'+event,o['id'],'signature-verified-test');return jsonify(ok=True,event=event,entitlement='updated'),200

@app.post('/api/profiles/create')
@auth
def create_profile():
 v=request.get_json(silent=True) or {};name=str(v.get('label','My reading'))[:60]
 pid=str(uuid.uuid4())
 with db() as c:c.execute('INSERT INTO profiles(id,owner_id,member_id,consent,birth_enc,created,deleted) VALUES(?,?,?,?,?,?,0)',(pid,g.uid,None,0,enc({'label':name,'empty':True}),int(time.time())))
 audit(g.uid,'profile_create',pid,'owner-created-empty-profile');return jsonify(ok=True,profile_id=pid,label=name,status='empty-consent-required'),201


@app.after_request
def preview_cors(response):
 # Exact origin allowlist from managed environment; never trust arbitrary *.vercel.app previews.
 allowed={x.strip().rstrip('/') for x in os.getenv('LKL_ALLOWED_ORIGINS','').split(',') if x.strip()}
 origin=request.headers.get('Origin','').rstrip('/')
 if origin and origin in allowed:
  response.headers['Access-Control-Allow-Origin']=origin
  response.headers['Access-Control-Allow-Credentials']='true'
  response.headers['Access-Control-Allow-Methods']='GET, POST, OPTIONS'
  response.headers['Access-Control-Allow-Headers']='Content-Type, X-Razorpay-Signature, X-LKL-Test-Signature' if TEST_MODE else 'Content-Type, X-Razorpay-Signature'
  response.headers['Vary']='Origin'
 return response

@app.before_request
def api_options_preflight():
 if request.method=='OPTIONS' and request.path.startswith('/api/'):
  return ('',204)





@app.get('/api/admin/sales-export')
def protected_sales_export():
 # Operational analytics only: no phone, birth data, report content, session IDs or secrets.
 token=os.getenv('LKL_SALES_EXPORT_TOKEN_TEST','') if TEST_MODE else os.getenv('LKL_SALES_EXPORT_TOKEN','')
 supplied=request.headers.get('Authorization','')
 if not token or not hmac.compare_digest(supplied,'Bearer '+token):
  return jsonify(error='Unauthorized export access'),401
 mode='test' if TEST_MODE else 'live'
 requested=request.args.get('mode',mode)
 if requested!=mode:return jsonify(error='Requested data mode is not available on this service',available_mode=mode),403
 with db() as c:
  orders=[dict(r) for r in c.execute('SELECT id AS order_id,report_id,tier,amount AS amount_paise,currency,status,created AS created_at,refunded FROM orders ORDER BY created')]
  reports=[dict(r) for r in c.execute('SELECT r.id AS report_id,p.owner_id AS user_id,r.profile_id,r.created AS created_at,r.free,r.status,r.order_id FROM reports r JOIN profiles p ON p.id=r.profile_id ORDER BY r.created')]
  audits=[dict(r) for r in c.execute("SELECT action,target,result,created AS created_at FROM audit WHERE substr(action,1,8)='razorpay' OR substr(action,1,6)='report' OR substr(action,1,9)='whatsapp' ORDER BY created")]
  payments=[dict(r) for r in c.execute("SELECT id AS order_id,provider_payment_id AS payment_id,created AS paid_at,amount,status FROM orders WHERE status IN ('paid','captured')")]
  refunds=[dict(r) for r in c.execute("SELECT id AS refund_id,id AS order_id,created AS refunded_at,amount,status FROM orders WHERE status='refunded' OR refunded=1")]
 for r in payments:r['mode']=mode;r['provider']='Razorpay' if r.get('payment_id') else 'local-test';r['amount_inr']=round((r.pop('amount',0) or 0)/100,2)
 for r in refunds:r['mode']=mode;r['amount_inr']=round((r.pop('amount',0) or 0)/100,2)

 # Stable anonymised analytics identifiers; no account/contact fields included.
 for r in orders:
  r['mode']=mode;r['amount_inr']=round((r.pop('amount_paise',0) or 0)/100,2)
 for r in reports:r['mode']=mode
 for r in audits:r['mode']=mode
 return jsonify(ok=True,mode=mode,generated_at=int(time.time()),orders=orders,payments=payments,refunds=refunds,reports=reports,whatsapp=[],audit_events=audits,notice='No PII, phone, birth data, PDF content, session IDs or provider secrets exported; payments/WhatsApp rows need provider-specific event tables to be complete.'),200

if __name__=='__main__':app.run(host='127.0.0.1',port=int(os.getenv('LKL_PORT','5057')),debug=False)



# Production Razorpay integration: explicitly disabled until owner enables it in Railway.
def _razorpay_live_ready():
 return os.getenv('LKL_ENABLE_LIVE_PAYMENTS','0')=='1' and os.getenv('RAZORPAY_KEY_ID','').startswith('rzp_live_') and bool(os.getenv('RAZORPAY_KEY_SECRET')) and bool(os.getenv('RAZORPAY_WEBHOOK_SECRET'))

@app.post('/api/payments/razorpay/live-order')
@auth
def razorpay_live_order():
 if not _razorpay_live_ready():return jsonify(error='Live payments fail-closed; feature flag and live credentials required'),503
 v=request.get_json(silent=True) or {};tier=str(v.get('tier',''));rid=str(v.get('report_id',''));r=report_access(g.uid,rid)
 if tier not in ('mini','personal') or not r or r['status']!='ready' or r['free']:return jsonify(error='Owned reviewed paid report and valid tier required'),403
 oid=str(uuid.uuid4());amt=CATALOG[tier]
 with db() as c:c.execute('INSERT INTO orders(id,user_id,report_id,tier,amount,currency,status,created,refunded) VALUES(?,?,?,?,?,?,?,?,0)',(oid,g.uid,rid,tier,amt,'INR','provider_pending',int(time.time())))
 st,provider=_razorpay_request('POST','orders',{'amount':amt,'currency':'INR','receipt':oid,'notes':{'internal_order_id':oid,'report_id':rid,'tier':tier}})
 if st not in (200,201) or not provider.get('id'):
  with db() as c:c.execute('UPDATE orders SET status=?,provider_status=? WHERE id=?',('provider_failed','create_failed',oid))
  return jsonify(error='Provider order creation failed'),502
 with db() as c:c.execute('UPDATE orders SET provider_order_id=?,provider_status=?,status=? WHERE id=?',(provider['id'],provider.get('status','created'),'created',oid))
 return jsonify(internal_order_id=oid,razorpay_order_id=provider['id'],amount=amt,currency='INR',key_id=os.getenv('RAZORPAY_KEY_ID'),checkout='Razorpay Checkout.js; use returned order_id/key_id'),201

@app.post('/api/payments/razorpay/live-verify')
@auth
def razorpay_live_verify():
 if not _razorpay_live_ready():return jsonify(error='Live payments fail-closed'),503
 v=request.get_json(silent=True) or {};oid=str(v.get('internal_order_id',''));po=str(v.get('razorpay_order_id',''));pp=str(v.get('razorpay_payment_id',''));sig=str(v.get('razorpay_signature',''))
 with db() as c:o=c.execute('SELECT * FROM orders WHERE id=? AND user_id=?',(oid,g.uid)).fetchone()
 if not o or po!=o['provider_order_id'] or not pp:return jsonify(error='Order ownership/provider mapping mismatch'),403
 expected=hmac.new(os.getenv('RAZORPAY_KEY_SECRET','').encode(),(po+'|'+pp).encode(),hashlib.sha256).hexdigest()
 if not hmac.compare_digest(expected,sig):return jsonify(error='Invalid Checkout signature'),401
 st,payment=_razorpay_request('GET','payments/'+pp)
 if st!=200 or payment.get('order_id')!=po or payment.get('amount')!=o['amount'] or payment.get('currency')!='INR' or payment.get('status')!='captured':return jsonify(error='Provider capture/amount/currency verification failed; no entitlement'),409
 with db() as c:c.execute('UPDATE orders SET status=?,provider_payment_id=?,provider_status=? WHERE id=?',('paid',pp,'captured',oid));c.execute('UPDATE reports SET status=?,order_id=? WHERE id=?',('paid',oid,o['report_id']))
 audit(g.uid,'razorpay_live_paid',oid,'provider-fetch-verified');return jsonify(ok=True,entitlement='paid',report_id=o['report_id']),200

@app.post('/api/payments/razorpay/live-webhook')
def razorpay_live_webhook():
 if not _razorpay_live_ready():return jsonify(error='Live payments fail-closed'),503
 from provider_webhooks import verify_razorpay
 raw=request.get_data(cache=True);sig=request.headers.get('X-Razorpay-Signature','')
 if not verify_razorpay(raw,sig,os.getenv('RAZORPAY_WEBHOOK_SECRET','')):return jsonify(error='Invalid webhook signature'),401
 try:v=json.loads(raw);eid=str(v.get('id',''));event=str(v.get('event',''));pay=((v.get('payload') or {}).get('payment') or {}).get('entity') or {};refund=((v.get('payload') or {}).get('refund') or {}).get('entity') or {}
 except Exception:return jsonify(error='Invalid event body'),400
 if not eid or event not in ('payment.captured','payment.failed','refund.processed'):return jsonify(error='Unsupported event'),400
 po=str(pay.get('order_id') or '');pp=str(pay.get('id') or '')
 with db() as c:
  if c.execute('SELECT id FROM webhook_events WHERE id=?',(eid,)).fetchone():return jsonify(ok=True,duplicate=True),200
  o=c.execute('SELECT * FROM orders WHERE provider_order_id=?',(po,)).fetchone() if po else None
  if event=='refund.processed':
   pp=str(refund.get('payment_id') or '');o=c.execute('SELECT * FROM orders WHERE provider_payment_id=?',(pp,)).fetchone()
  if not o:return jsonify(error='Provider order/payment unmapped'),404
  if event=='payment.captured':
   if pay.get('amount')!=o['amount'] or pay.get('currency')!='INR' or pay.get('status')!='captured':return jsonify(error='Payment amount/state mismatch'),409
   c.execute('UPDATE orders SET status=?,provider_payment_id=?,provider_status=? WHERE id=?',('paid',pp,'captured',o['id']));c.execute('UPDATE reports SET status=?,order_id=? WHERE id=?',('paid',o['id'],o['report_id']))
  elif event=='payment.failed':c.execute('UPDATE orders SET status=?,provider_status=? WHERE id=?',('failed',pay.get('status','failed'),o['id']))
  else:c.execute('UPDATE orders SET status=?,refunded=1,provider_status=? WHERE id=?',('refunded','refund.processed',o['id']));c.execute('UPDATE reports SET status=? WHERE id=?',('revoked',o['report_id']))
  c.execute('INSERT INTO webhook_events VALUES(?,?,?,?)',(eid,hashlib.sha256(raw).hexdigest(),event,int(time.time())))
 audit(o['user_id'],'razorpay_live_webhook_'+event,o['id'],'signature-verified-idempotent');return jsonify(ok=True,event=event),200
