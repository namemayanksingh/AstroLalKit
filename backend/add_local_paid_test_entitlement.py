from pathlib import Path
p=Path(__file__).parent.parent/'backend'/'app.py'
t=p.read_text(encoding='utf-8')
needle="@app.post('/api/test/reports/<rid>/approve-review')"
route="""@app.post('/api/reports/<rid>/paid-test-entitlement')
@auth
def paid_test_entitlement(rid):
 if not TEST_MODE:return jsonify(error='Test-only entitlement route disabled'),403
 r=report_access(g.uid,rid)
 if not r or r['status']!='ready' or r['free']:return jsonify(error='Owned ready paid-tier report required'),403
 v=request.get_json(silent=True) or {};tier=str(v.get('tier',''))
 if tier not in ('mini','personal'):return jsonify(error='Select Mini ₹149 or Personalised ₹799'),400
 oid=str(uuid.uuid4());amount=CATALOG[tier]
 with db() as c:
  c.execute('INSERT INTO orders(id,user_id,report_id,tier,amount,currency,status,created,refunded) VALUES(?,?,?,?,?,?,?,?,0)',(oid,g.uid,rid,tier,amount,'INR','paid',int(time.time())))
  c.execute('UPDATE reports SET status=?,order_id=? WHERE id=?',('paid',oid,rid))
 audit(g.uid,'test_entitlement',oid,'local-test-only-no-money')
 return jsonify(ok=True,entitlement='paid-test',order_id=oid,report_id=rid,tier=tier,amount_paise=amount,external_payment=False,production_ready=False),200

"""
if needle not in t:raise SystemExit('anchor missing')
t=t.replace(needle,route+needle,1)
p.write_text(t,encoding='utf-8')
