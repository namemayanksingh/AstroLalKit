import app, time
from pathlib import Path
phone='9876543210'
c=app.app.test_client()
q=c.post('/api/auth/otp/request',json={'phone':phone}).json
c.post('/api/auth/otp/verify',json={'challenge':q['challenge'],'code':q['test_code']})
u=app.db().execute('select id from users where phone_hash=?',(app.phash(phone),)).fetchone()['id']
pid='rzp-provider-proof-profile'; rid='rzp-provider-proof-report'
pdf=next(Path(app.REPORTS).glob('*.pdf'))
d=app.db()
d.execute('insert or replace into profiles(id,owner_id,member_id,consent,birth_enc,created,deleted) values(?,?,?,?,?,?,0)',(pid,u,None,1,app.enc({'test_fixture':True}),int(time.time())))
d.execute('insert or replace into reports(id,profile_id,owner_id,order_id,free,status,path,created) values(?,?,?,?,?,?,?,?)',(rid,pid,u,None,0,'ready',str(pdf),int(time.time())))
d.commit()
print('READY_TEST_REPORT_SEEDED',rid,'PDF_EXISTS',pdf.is_file())
