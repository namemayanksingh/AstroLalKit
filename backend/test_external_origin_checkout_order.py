import app as backend


def test_external_origin_fixture_owned_report_razorpay_order_201(monkeypatch):
    monkeypatch.setenv('LKL_ALLOWED_ORIGINS','https://website-8nqirwh51-namemayanksingh-2334.vercel.app')
    monkeypatch.setattr(backend, 'TEST_MODE', True)
    monkeypatch.setattr(backend, '_razorpay_ready', lambda: True)
    monkeypatch.setattr(backend, '_razorpay_request', lambda method, path, payload=None: (201, {'id':'order_test_fixture','status':'created'}))
    c=backend.app.test_client();c.environ_base['REMOTE_ADDR']='127.0.0.1'
    token=c.post('/api/test-fixture/token').get_json()['token']
    fixture=c.post('/api/test-fixture/session',json={'token':token})
    assert fixture.status_code==200 and fixture.get_json()['report_id']=='rzp-provider-proof-report'
    response=c.post('/api/payments/razorpay/test-order',json={'tier':'mini','report_id':'rzp-provider-proof-report'},headers={'Origin':'https://website-8nqirwh51-namemayanksingh-2334.vercel.app'})
    assert response.status_code==201
    assert response.get_json()['amount']==14900 and response.get_json()['razorpay_order_id']=='order_test_fixture'
    assert response.headers.get('Access-Control-Allow-Origin')=='https://website-8nqirwh51-namemayanksingh-2334.vercel.app'
