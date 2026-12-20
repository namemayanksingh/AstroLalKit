"""Resend or Gmail SMTP adapter; secrets supplied only via environment."""
import os,json,urllib.request,urllib.error,smtplib
from email.message import EmailMessage

def send(to,subject,html,text):
 provider=os.getenv('LKL_EMAIL_PROVIDER','resend').lower();sender=os.getenv('LKL_EMAIL_FROM','')
 if provider=='gmail_smtp':
  user=os.getenv('LKL_GMAIL_USER','');password=os.getenv('LKL_GMAIL_APP_PASSWORD','');sender=sender or user
  if not user or not password or sender!=user:raise RuntimeError('Gmail SMTP requires configured account, app password and matching sender')
  msg=EmailMessage();msg['From']=sender;msg['To']=to;msg['Subject']=subject;msg.set_content(text);msg.add_alternative(html,subtype='html')
  with smtplib.SMTP_SSL('smtp.gmail.com',465,timeout=25) as server:server.login(user,password);server.send_message(msg)
  return 'gmail-smtp-accepted'
 key=os.getenv('LKL_EMAIL_API_KEY','')
 if provider not in ('resend','postmark') or not key or not sender:raise RuntimeError('Email provider not configured')
 if provider=='resend':url='https://api.resend.com/emails';headers={'Authorization':'Bearer '+key};payload={'from':sender,'to':[to],'subject':subject,'html':html,'text':text}
 else:url='https://api.postmarkapp.com/email';headers={'X-Postmark-Server-Token':key};payload={'From':sender,'To':to,'Subject':subject,'HtmlBody':html,'TextBody':text,'MessageStream':os.getenv('LKL_POSTMARK_STREAM','outbound')}
 req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={**headers,'Content-Type':'application/json'},method='POST')
 try:
  with urllib.request.urlopen(req,timeout=20) as res:body=json.loads(res.read().decode());return body.get('id') or body.get('MessageID')
 except urllib.error.HTTPError as e:raise RuntimeError(f'Email provider HTTP {e.code}: {e.read().decode(errors="replace")[:500]}') from e
