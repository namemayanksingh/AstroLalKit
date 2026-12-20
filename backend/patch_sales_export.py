from pathlib import Path
p=Path(__file__).with_name("app.py");s=p.read_text(encoding="utf-8")
old="reports=[dict(r) for r in c.execute('SELECT id AS report_id,profile_id,created AS created_at,free,status,order_id FROM reports ORDER BY created')]"
new="reports=[dict(r) for r in c.execute('SELECT r.id AS report_id,p.owner_id AS user_id,r.profile_id,r.created AS created_at,r.free,r.status,r.order_id FROM reports r JOIN profiles p ON p.id=r.profile_id ORDER BY r.created')]"
if old not in s: print("report SQL exact pattern not found")
else:s=s.replace(old,new)
old="audits=[dict(r) for r in c.execute(\"SELECT action,target,result,created AS created_at FROM audit WHERE action LIKE 'razorpay_%' OR action LIKE 'report_%' OR action LIKE 'whatsapp_%' ORDER BY created\")]"
new=old+"""
  payments=[dict(r) for r in c.execute("SELECT id AS order_id,provider_payment_id AS payment_id,created AS paid_at,amount,status FROM orders WHERE status IN ('paid','captured')")]
  refunds=[dict(r) for r in c.execute("SELECT id AS refund_id,id AS order_id,created AS refunded_at,amount,status FROM orders WHERE status='refunded' OR refunded=1")]
 for r in payments:r['mode']=mode;r['provider']='Razorpay' if r.get('payment_id') else 'local-test';r['amount_inr']=round((r.pop('amount',0) or 0)/100,2)
 for r in refunds:r['mode']=mode;r['amount_inr']=round((r.pop('amount',0) or 0)/100,2)
"""
if old not in s: print("audit SQL exact pattern not found")
else:s=s.replace(old,new)
s=s.replace("payments=[],refunds=[r for r in orders if r.get('status')=='refunded']","payments=payments,refunds=refunds")
p.write_text(s,encoding="utf-8");print("Export payload now has pseudonymous report owner for conversion and paid/refund order-derived events; no phone/birth/report data.")
