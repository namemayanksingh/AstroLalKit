import sys,time,secrets,json
sys.path.insert(0,r'C:\Users\Mayank\Desktop\AstroLalKitab\backend')
import app
uid='1f0745c0-a71a-4808-ab42-bbe2f1cf9a6a'
sid=secrets.token_urlsafe(32)
with app.db() as c:
 c.execute('INSERT INTO sessions VALUES(?,?,?,?,?,0)',(sid,uid,'end-to-end synthetic QA',int(time.time()),int(time.time())+600))
cl=app.app.test_client()
with cl.session_transaction() as s:s['sid']=sid;s['_permanent']=True
p=cl.post('/api/profiles/create',json={'label':'Synthetic QA only'});print('PROFILE',p.status_code,p.json);pid=p.json['profile_id']
i=cl.post('/api/intake',json={'profile_id':pid,'consent':True,'focus':'general','birth':{'date':'1992-08-14','time':'10:30','city':'Delhi','country':'India'}});print('INTAKE',i.status_code,i.json)
b=cl.post('/api/reports/build',json={'profile_id':pid});print('REPORT_BUILD',b.status_code,b.json)
if b.status_code==201:
 rid=b.json['report']['report_id']
 with app.db() as c:c.execute("UPDATE reports SET status='paid' WHERE id=?",(rid,))
 wa=cl.post('/api/whatsapp/manifest',json={'report_id':rid,'whatsapp_optin':True});print('WA_MANIFEST',wa.status_code,wa.json)
 opt=cl.post('/api/whatsapp/opt-out',json={});print('WA_OPTOUT',opt.status_code,opt.json)
 print('FINAL_REPORT',[dict(x) for x in app.db().execute('SELECT id,status,path FROM reports WHERE id=?',(rid,)).fetchall()])
