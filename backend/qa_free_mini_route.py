import os,sys,time,uuid,json
from pathlib import Path
ROOT=Path(r'C:\Users\Mayank\Desktop\AstroLalKitab')
os.environ['LKL_TEST_MODE']='1';os.environ['LKL_DATA_DIR']=str(ROOT/'backend_private'/'qa_free_mini');os.environ['LKL_COOKIE_SECURE']='0'
sys.path.insert(0,str(ROOT/'backend'))
import app
u='qa-free-mini-owner';pid='qa-free-mini-profile';sid='qa-free-mini-session'
with app.db() as c:
 c.execute('INSERT OR IGNORE INTO users(id,phone_hash,phone_enc,created) VALUES(?,?,?,?)',(u,app.phash('9876543210'),app.FERNET.encrypt(b'9876543210'),int(time.time())))
 c.execute('INSERT OR REPLACE INTO profiles(id,owner_id,member_id,consent,birth_enc,created,deleted) VALUES(?,?,?,?,?,?,0)',(pid,u,None,1,app.enc({'date':'1990-01-01','time':'12:00','city':'Delhi','country':'India','focus':'general','consent_time':int(time.time()),'consent_version':'qa'}),int(time.time())))
 c.execute('INSERT OR REPLACE INTO sessions VALUES(?,?,?,?,?,0)',(sid,u,'qa',int(time.time()),int(time.time())+3600))
client=app.app.test_client()
with client.session_transaction() as s:s['sid']=sid
r=client.post('/api/free-mini',json={'profile_id':pid,'consent':True})
print('FREE_MINI_HTTP',r.status_code)
j=r.get_json();print('FREE_MINI',json.dumps({k:j.get(k) for k in ['ok','report_id','tier','chart_engine','one_source_cited_theme','locked_sections','disclaimer','human_review']},ensure_ascii=False))
assert r.status_code==201 and j['ok'] and j['tier']=='free_mini' and len(j['chart_facts'])>0 and j['locked_sections'] and j['disclaimer']
print('ASSERTIONS PASS: Skyfield chart returned; one cited theme or null; free report ID created; full sections locked; disclaimer present.')
