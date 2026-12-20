from pathlib import Path
p=Path(__file__).parent.parent/'backend'/'app.py'
t=p.read_text(encoding='utf-8')
needle="@app.post('/api/payments/razorpay/test-order')"
route="""@app.post('/api/test/reports/<rid>/approve-review')
@auth
def test_review_gate(rid):
 if not TEST_MODE:return jsonify(error='Staging review gate is test-only'),403
 r=report_access(g.uid,rid)
 if not r or r['status']!='review_pending' or r['free']:return jsonify(error='Only owned unpaid private draft can be staged for test checkout'),403
 with db() as c:c.execute('UPDATE reports SET status=' + "'ready'" + ' WHERE id=?',(rid,))
 audit(g.uid,'test_review_gate',rid,'test-only-unpaid-ready')
 return jsonify(ok=True,status='test-only-ready-for-Razorpay-test-checkout',customer_delivery=False,production_review_required=True),200

"""
if needle not in t:raise SystemExit('anchor missing')
t=t.replace(needle,route+needle,1)
p.write_text(t,encoding='utf-8')
