import uuid
from reportlab.pdfgen import canvas
from app import app, db, REPORTS, phash


def login(client):
    r=client.post('/api/auth/otp/request',json={'phone':'9876543210'}); assert r.status_code==200
    v=client.post('/api/auth/otp/verify',json={'challenge':r.json['challenge'],'code':r.json['test_code']}); assert v.status_code==200


def test_signed_pdf_link_tamper_and_revoke():
    client=app.test_client(); login(client)
    with db() as conn:
        uid=conn.execute('select id from users where phone_hash=?',(phash('9876543210'),)).fetchone()['id']
        pid,rid='pytest-signed-profile-'+uuid.uuid4().hex,'pytest-signed-report-'+uuid.uuid4().hex
        path=(REPORTS/(rid+'.pdf')).resolve(); pdf=canvas.Canvas(str(path));pdf.drawString(50,800,'Synthetic signed-link test PDF');pdf.save()
        conn.execute('insert into profiles(id,owner_id,member_id,consent,birth_enc,created,deleted) values(?,?,?,?,?,?,0)',(pid,uid,None,1,b'{}',1))
        conn.execute('insert into reports(id,profile_id,owner_id,order_id,free,status,path,created) values(?,?,?,?,?,?,?,?)',(rid,pid,uid,None,0,'paid',str(path),1))
    issued=client.post('/api/reports/'+rid+'/signed-link');assert issued.status_code==200 and issued.json['expires_seconds']==900
    url=issued.json['url'];download=client.get(url);assert download.status_code==200 and download.data.startswith(b'%PDF-')
    assert client.get('/api/private-report/'+rid+'?token=bad').status_code==403
    with db() as conn:conn.execute('update reports set status=? where id=?',('revoked',rid))
    assert client.get(url).status_code==402
