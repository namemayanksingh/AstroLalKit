"""Resend-first transactional email provider adapter. Secrets supplied only via env."""
import os, json, urllib.request, urllib.error

def send(to, subject, html, text):
    provider=os.getenv('LKL_EMAIL_PROVIDER','resend').lower()
    key=os.getenv('LKL_EMAIL_API_KEY',''); sender=os.getenv('LKL_EMAIL_FROM','')
    if provider not in ('resend','postmark') or not key or not sender:
        raise RuntimeError('Email provider not configured')
    if provider=='resend':
        url='https://api.resend.com/emails'; headers={'Authorization':'Bearer '+key}
        payload={'from':sender,'to':[to],'subject':subject,'html':html,'text':text}
    else:
        url='https://api.postmarkapp.com/email';headers={'X-Postmark-Server-Token':key}
        payload={'From':sender,'To':to,'Subject':subject,'HtmlBody':html,'TextBody':text,'MessageStream':os.getenv('LKL_POSTMARK_STREAM','outbound')}
    req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={**headers,'Content-Type':'application/json'},method='POST')
    try:
        with urllib.request.urlopen(req,timeout=20) as res:
            body=json.loads(res.read().decode());return body.get('id') or body.get('MessageID')
    except urllib.error.HTTPError as e:
        detail=e.read().decode(errors='replace')[:500]
        raise RuntimeError(f'Email provider HTTP {e.code}: {detail}') from e
