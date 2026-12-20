import base64,hashlib,hmac,json,time
from provider_webhooks import verify_resend,verify_razorpay,RESEND_STATE

def test_resend_signature_and_timestamp():
 raw=json.dumps({'type':'email.bounced','data':{'email_id':'msg-1'}}).encode();sid='evt_1';ts=str(int(time.time()));key=b'whsec_testsecret';secret='whsec_'+base64.b64encode(key).decode()
 sig=base64.b64encode(hmac.new(key,(sid+'.'+ts+'.').encode()+raw,hashlib.sha256).digest()).decode()
 assert verify_resend(raw,{'svix-id':sid,'svix-timestamp':ts,'svix-signature':'v1,'+sig},secret)[0]
 assert not verify_resend(raw,{'svix-id':sid,'svix-timestamp':ts,'svix-signature':'v1,bad'},secret)[0]
 assert not verify_resend(raw,{'svix-id':sid,'svix-timestamp':'1','svix-signature':'v1,'+sig},secret)[0]

def test_resend_state_mapping_bounce_suppresses_and_delay_retries():
 assert RESEND_STATE['email.bounced']=='bounced'
 assert RESEND_STATE['email.complained']=='complained'
 assert RESEND_STATE['email.delivery_delayed']=='retry'
 assert RESEND_STATE['email.delivered']=='delivered'

def test_razorpay_raw_body_signature():
 body=b'{"event":"payment.captured"}';secret='staging-secret';sig=hmac.new(secret.encode(),body,hashlib.sha256).hexdigest()
 assert verify_razorpay(body,sig,secret)
 assert not verify_razorpay(body,sig+'x',secret)

def test_live_routes_fail_closed_by_default(monkeypatch):
 import app as backend
 monkeypatch.setenv('LKL_ENABLE_LIVE_PAYMENTS','0')
 monkeypatch.setenv('RAZORPAY_KEY_ID','rzp_live_notreal')
 monkeypatch.setenv('RAZORPAY_KEY_SECRET','x');monkeypatch.setenv('RAZORPAY_WEBHOOK_SECRET','x')
 c=backend.app.test_client()
 assert c.post('/api/payments/razorpay/live-order',json={}).status_code==401 # auth first
 assert c.post('/api/payments/razorpay/live-webhook',data=b'{}').status_code==503
 assert backend._razorpay_live_ready() is False
