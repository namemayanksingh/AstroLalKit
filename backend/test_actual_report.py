import json,uuid
from pathlib import Path
from app import app,db,FERNET,phash
from build_actual_report import build_for_profile


def test_actual_skyfield_report_is_private_unpaid_and_pdf():
    c=app.test_client();r=c.post('/api/auth/otp/request',json={'phone':'9876543210'});assert r.status_code==200
    assert c.post('/api/auth/otp/verify',json={'challenge':r.json['challenge'],'code':r.json['test_code']}).status_code==200
    with db() as conn:
        uid=conn.execute('select id from users where phone_hash=?',(phash('9876543210'),)).fetchone()['id']
        pid='pytest-chart-profile-'+uuid.uuid4().hex
        birth={'date':'1990-01-01','time':'12:00','city':'Delhi','country':'India','focus':'general','consent_time':1}
        conn.execute('insert into profiles(id,owner_id,member_id,consent,birth_enc,created,deleted) values(?,?,?,?,?,?,0)',(pid,uid,None,1,FERNET.encrypt(json.dumps(birth).encode()),1))
    result=build_for_profile(pid,uid)
    assert result['status']=='review-pending-private' and 'Skyfield' in result['chart_engine']
    path=Path(result['path']);assert path.is_file() and path.read_bytes().startswith(b'%PDF-')
    assert c.get('/api/reports/'+result['report_id']+'/download').status_code in (402,404)
    assert c.post('/api/payments/test-order',json={'tier':'mini','report_id':result['report_id']}).status_code==403
