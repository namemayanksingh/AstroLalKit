import sys,os,hmac,hashlib,json
sys.path.insert(0,r'C:\Users\Mayank\Desktop\AstroLalKitab\backend')
import app
cl=app.app.test_client()
payload={'razorpay_order_id':'order_test_signature_evidence','razorpay_payment_id':'pay_test_signature_evidence','razorpay_signature':'bad'}
raw=json.dumps(payload,separators=(',',':')).encode()
r=cl.post('/api/payments/razorpay-checkout-callback',data=raw,content_type='application/json')
print('missing_secret',r.status_code,r.json)
os.environ['RAZORPAY_KEY_SECRET']='qa_only_secret'
payload['razorpay_signature']=hmac.new(b'qa_only_secret',(payload['razorpay_order_id']+'|'+payload['razorpay_payment_id']).encode(),hashlib.sha256).hexdigest()
r=cl.post('/api/payments/razorpay-checkout-callback',json=payload)
print('valid_hmac_no_mapped_order',r.status_code,r.json)
payload['razorpay_signature']='f'*64
r=cl.post('/api/payments/razorpay-checkout-callback',json=payload)
print('invalid_hmac',r.status_code,r.json)
