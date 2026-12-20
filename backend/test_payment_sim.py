import json, hmac, hashlib, os, uuid
from reportlab.pdfgen import canvas
from app import app, db, REPORTS, phash


def test_simulated_paid_artifact_download_and_refund():
    client = app.test_client()
    req = client.post('/api/auth/otp/request', json={'phone':'9876543210'})
    assert req.status_code == 200 and req.json['channel'] == 'SIMULATED_ONLY'
    verify = client.post('/api/auth/otp/verify', json={'challenge':req.json['challenge'], 'code':req.json['test_code']})
    assert verify.status_code == 200
    with db() as conn:
        user = conn.execute('select id from users where phone_hash=?',(phash('9876543210'),)).fetchone()['id']
        pid, rid = 'pytest-payment-profile-'+uuid.uuid4().hex, 'pytest-payment-report-'+uuid.uuid4().hex
        artifact = (REPORTS/(rid+'.pdf')).resolve()
        pdf = canvas.Canvas(str(artifact)); pdf.drawString(60,780,'Synthetic private test report; no personal birth data'); pdf.save()
        conn.execute('insert into profiles(id,owner_id,member_id,consent,birth_enc,created,deleted) values(?,?,?,?,?,?,0)',(pid,user,None,1,b'{}',1))
        conn.execute('insert into reports(id,profile_id,owner_id,order_id,free,status,path,created) values(?,?,?,?,?,?,?,?)',(rid,pid,user,None,0,'ready',str(artifact),1))
    assert client.get('/api/reports/'+rid+'/download').status_code == 402
    order = client.post('/api/payments/test-order',json={'tier':'mini','report_id':rid})
    assert order.status_code == 200 and order.json['amount_paise'] == 14900
    oid=order.json['order_id']
    body=json.dumps({'event_id':'pytest-paid-'+uuid.uuid4().hex,'state':'paid','order_id':oid}).encode()
    secret=os.getenv('LKL_TEST_WEBHOOK_SECRET','local-synthetic-test-secret')
    sig=hmac.new(secret.encode(),body,hashlib.sha256).hexdigest()
    paid=client.post('/api/payments/webhook-sim',data=body,headers={'X-LKL-Test-Signature':sig},content_type='application/json')
    assert paid.status_code == 200 and paid.json['entitlement']=='paid'
    download=client.get('/api/reports/'+rid+'/download')
    assert download.status_code == 200 and download.mimetype=='application/pdf' and download.data.startswith(b'%PDF-')
    duplicate=client.post('/api/payments/webhook-sim',data=body,headers={'X-LKL-Test-Signature':sig},content_type='application/json')
    assert duplicate.status_code==200 and duplicate.json['duplicate'] is True
    refund_body=json.dumps({'event_id':'pytest-refund-'+uuid.uuid4().hex,'state':'refunded','order_id':oid}).encode()
    refund_sig=hmac.new(secret.encode(),refund_body,hashlib.sha256).hexdigest()
    refund=client.post('/api/payments/webhook-sim',data=refund_body,headers={'X-LKL-Test-Signature':refund_sig},content_type='application/json')
    assert refund.status_code==200
    assert client.get('/api/reports/'+rid+'/download').status_code in (402,404)
    with db() as conn: assert conn.execute('select status from reports where id=?',(rid,)).fetchone()['status']=='revoked'
