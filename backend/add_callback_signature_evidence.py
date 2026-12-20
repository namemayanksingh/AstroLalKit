from pathlib import Path
p=Path(r'C:\Users\Mayank\Desktop\AstroLalKitab\backend\app.py')
s=p.read_text(encoding='utf-8')
needle="@app.post('/api/payments/webhook-sim')\ndef webhook():\n"
insert="""@app.post('/api/payments/razorpay-checkout-callback')
def razorpay_checkout_callback():
 # Keep raw callback HMAC evidence: never store payment/order IDs beyond masked audit fields.
 body=request.get_data(cache=True)
 v=request.get_json(silent=True) or {}
 order_id=str(v.get('razorpay_order_id',''))
 payment_id=str(v.get('razorpay_payment_id',''))
 signature=str(v.get('razorpay_signature',''))
 secret=os.getenv('RAZORPAY_KEY_SECRET','')
 evidence={'body_sha256':hashlib.sha256(body).hexdigest(),'order_id_tail':order_id[-8:],
          'payment_id_tail':payment_id[-8:],'signature_present':bool(signature),
          'signature_length':len(signature),'received_at':int(time.time())}
 if not secret or not order_id or not payment_id or not signature:
  audit(None,'razorpay_checkout_callback',evidence['payment_id_tail'],'reject-missing-secret-or-fields')
  return jsonify(ok=False,error='Callback verification not configured or required fields missing',evidence=evidence),503
 expected=hmac.new(secret.encode(),(order_id+'|'+payment_id).encode(),hashlib.sha256).hexdigest()
 valid=hmac.compare_digest(expected,signature)
 evidence['hmac_valid']=valid
 audit(None,'razorpay_checkout_callback',evidence['payment_id_tail'],'verified' if valid else 'invalid-signature')
 if not valid:return jsonify(ok=False,error='Invalid checkout callback signature',evidence=evidence),401
 with db() as c:
  o=c.execute('SELECT * FROM orders WHERE provider_order_id=?',(order_id,)).fetchone()
  if not o:return jsonify(ok=False,error='Verified provider order not mapped to app order',evidence=evidence),404
  c.execute('UPDATE orders SET provider_payment_id=?,provider_status=? WHERE id=?',(payment_id,'callback-signature-verified',o['id']))
 return jsonify(ok=True,signature_verified=True,provider_payment_id_tail=payment_id[-8:],state='callback verified; payment capture/provider fetch still required'),200

"""
if needle not in s: raise SystemExit('route insertion anchor missing')
s=s.replace(needle,insert+needle,1)
p.write_text(s,encoding='utf-8')
print('added Razorpay callback signature verify + masked evidence logging')
