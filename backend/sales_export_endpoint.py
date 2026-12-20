from pathlib import Path
p=Path(__file__).with_name("app.py")
s=p.read_text(encoding="utf-8")
if "@app.get('/api/admin/sales-export')" in s:
 print("Sales export route already exists; no change")
 raise SystemExit(0)
route="""

@app.get('/api/admin/sales-export')
def protected_sales_export():
 # Operational analytics only: no phone, birth data, report content, session IDs or secrets.
 token=os.getenv('LKL_SALES_EXPORT_TOKEN','')
 supplied=request.headers.get('Authorization','')
 if not token or not hmac.compare_digest(supplied,'Bearer '+token):
  return jsonify(error='Unauthorized export access'),401
 mode='test' if TEST_MODE else 'live'
 requested=request.args.get('mode',mode)
 if requested!=mode:return jsonify(error='Requested data mode is not available on this service',available_mode=mode),403
 with db() as c:
  orders=[dict(r) for r in c.execute('SELECT id AS order_id,report_id,tier,amount AS amount_paise,currency,status,created AS created_at,refunded FROM orders ORDER BY created')]
  reports=[dict(r) for r in c.execute('SELECT id AS report_id,profile_id,created AS created_at,free,status,order_id FROM reports ORDER BY created')]
  audits=[dict(r) for r in c.execute("SELECT action,target,result,created AS created_at FROM audit WHERE action LIKE 'razorpay_%' OR action LIKE 'report_%' OR action LIKE 'whatsapp_%' ORDER BY created")]
 # Stable anonymised analytics identifiers; no account/contact fields included.
 for r in orders:
  r['mode']=mode;r['amount_inr']=round((r.pop('amount_paise',0) or 0)/100,2)
 for r in reports:r['mode']=mode
 for r in audits:r['mode']=mode
 return jsonify(ok=True,mode=mode,generated_at=int(time.time()),orders=orders,payments=[],refunds=[r for r in orders if r.get('status')=='refunded'],reports=reports,whatsapp=[],audit_events=audits,notice='No PII, phone, birth data, PDF content, session IDs or provider secrets exported; payments/WhatsApp rows need provider-specific event tables to be complete.'),200
"""
s += route
p.write_text(s,encoding="utf-8")
print("Protected sales export endpoint appended")
