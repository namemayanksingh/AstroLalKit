from pathlib import Path
p=Path(__file__).parent.parent/'backend'/'app.py'
t=p.read_text(encoding='utf-8')
needle="@app.post('/api/payments/razorpay/test-order')"
route="""@app.post('/api/test/reports/<rid>/approve-review')
@auth
def test_approve_review(rid):
 if not TEST_MODE:return jsonify(error='Test review route disabled outside test mode'),403
 with db() as c:r=c.execute('SELECT * FROM reports WHERE id=? AND owner_id=? AND status=\'review_pending\'',(rid,g.uid)).fetchone()
 if not r:return jsonify(error='Owned review-pending report required'),404
 with db() as c:c.execute('UPDATE reports SET status=\'ready\' WHERE id=?',(rid,))
 audit(g.uid,'test_report_review',rid,'synthetic-test-only-ready-for-checkout')
 return jsonify(ok=True,report_id=rid,status='ready',test_only=True,review='Test-only synthetic approval; not editorial signoff.'),200

"""
if needle not in t: raise SystemExit('anchor missing')
t=t.replace(needle,route+needle,1)
p.write_text(t,encoding='utf-8')
