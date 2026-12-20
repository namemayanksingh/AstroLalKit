import uuid
from app import app, db, phash


def test_forged_order_and_unpaid_download_are_denied():
    c=app.test_client();r=c.post('/api/auth/otp/request',json={'phone':'9876543210'});assert r.status_code==200
    assert c.post('/api/auth/otp/verify',json={'challenge':r.json['challenge'],'code':r.json['test_code']}).status_code==200
    assert c.post('/api/payments/test-order',json={'tier':'mini','report_id':'fake'}).status_code==403
    assert c.post('/api/payments/webhook-sim',json={'event_id':'evt-'+uuid.uuid4().hex,'state':'paid','order_id':'fake'}).status_code==401
    with db() as conn:
        uid=conn.execute('select id from users where phone_hash=?',(phash('9876543210'),)).fetchone()['id']
        pid,rid='pytest-ent-profile-'+uuid.uuid4().hex,'pytest-ent-report-'+uuid.uuid4().hex
        conn.execute('insert into profiles(id,owner_id,member_id,consent,birth_enc,created,deleted) values(?,?,?,?,?,?,0)',(pid,uid,None,1,b'{}',1))
        conn.execute('insert into reports(id,profile_id,owner_id,order_id,free,status,path,created) values(?,?,?,?,?,?,?,?)',(rid,pid,uid,None,0,'ready',str((__import__('app').REPORTS/'notbuilt.pdf').resolve()),1))
    assert c.get('/api/reports/'+rid+'/download').status_code==402
    with db() as conn:assert conn.execute('select status from reports where id=?',(rid,)).fetchone()['status']=='ready'
