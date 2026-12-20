from app import app


def test_auth_otp_and_protected_routes():
    c=app.test_client()
    assert c.get('/api/health').status_code==200
    assert c.post('/api/intake').status_code==401
    assert c.get('/api/profiles/unknown/reports').status_code==401
    assert c.post('/api/payments/webhook-sim',json={'event_id':'x','state':'paid','order_id':'x'}).status_code in (401,403)
    r=c.post('/api/auth/otp/request',json={'phone':'9876543210'})
    assert r.status_code==200 and r.json['channel']=='SIMULATED_ONLY' and r.json['delivery']=='No WhatsApp/SMS sent'
    ch,code=r.json['challenge'],r.json['test_code']
    assert c.post('/api/auth/otp/verify',json={'challenge':ch,'code':'000000'}).status_code==401
    assert c.post('/api/auth/otp/verify',json={'challenge':ch,'code':code}).status_code==200
    assert c.get('/api/account/sessions').status_code==200
    assert c.post('/api/auth/otp/verify',json={'challenge':ch,'code':code}).status_code==401
