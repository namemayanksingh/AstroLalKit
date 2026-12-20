"""Provider webhook verification helpers; pure functions for tests."""
import base64, hashlib, hmac, time

def verify_resend(raw, headers, secret, now=None, tolerance=300):
    sid=headers.get('svix-id',''); ts=headers.get('svix-timestamp',''); sig=headers.get('svix-signature','')
    if not sid or not ts or not sig or not secret: return False, sid
    try:
        stamp=int(ts)
        if abs((time.time() if now is None else now)-stamp)>tolerance: return False,sid
        key=base64.b64decode(secret.removeprefix('whsec_'))
        digest=base64.b64encode(hmac.new(key,(sid+'.'+ts+'.').encode()+raw,hashlib.sha256).digest()).decode()
        valid=any(part=='v1,'+digest for part in sig.split())
        return valid,sid
    except Exception: return False,sid

def verify_razorpay(raw, signature, secret):
    if not secret or not signature:return False
    return hmac.compare_digest(hmac.new(secret.encode(),raw,hashlib.sha256).hexdigest(),signature)

RESEND_STATE={'email.delivered':'delivered','email.bounced':'bounced','email.complained':'complained','email.delivery_delayed':'retry'}
