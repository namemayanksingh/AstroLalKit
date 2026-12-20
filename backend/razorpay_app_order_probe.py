import app as backend
backend.TEST_MODE=True
app=backend.app
c=app.test_client();c.environ_base['REMOTE_ADDR']='127.0.0.1'
q=c.post('/api/test-fixture/token').json
print('TOKEN_ISSUE',q)
v=c.post('/api/test-fixture/session',json={'token':q['token']})
print('FIXTURE_SESSION',v.status_code,v.json)
import app as backend
with backend.db() as d: print('REPORT_ROW',dict(d.execute('select id,owner_id,profile_id,status from reports where id=?',('rzp-provider-proof-report',)).fetchone() or {}))
r=c.post('/api/payments/razorpay/test-order',json={'tier':'mini','report_id':'rzp-provider-proof-report'})
print('APP_PROVIDER_ORDER_HTTP',r.status_code)
print('APP_PROVIDER_ORDER_FIELDS',sorted((r.json or {}).keys()))
print('PROVIDER_ORDER_PREFIX',str((r.json or {}).get('razorpay_order_id',''))[:6])
print('AMOUNT', (r.json or {}).get('amount'))
print('CHECKOUT_READY',r.status_code==201 and bool((r.json or {}).get('razorpay_order_id')))
