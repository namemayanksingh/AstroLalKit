import requests,json
BASE='https://rate-contributor-jeffrey-ellen.trycloudflare.com/api'; ORIGIN='https://website-8nqirwh51-namemayanksingh-2334.vercel.app';s=requests.Session();h={'Origin':ORIGIN}
r=s.get(BASE+'/health',headers=h);print('health',r.status_code,r.json(),'cors',r.headers.get('Access-Control-Allow-Origin'))
r=s.post(BASE+'/auth/otp/request',json={'phone':'9876543210'},headers=h);print('otp_request',r.status_code);j=r.json();print('otp channel',j.get('channel'),'delivery',j.get('delivery'),'test code available',bool(j.get('test_code')))
r=s.post(BASE+'/auth/otp/verify',json={'challenge':j['challenge'],'code':j['test_code']},headers=h);print('otp_verify',r.status_code,r.json(),'cookies',bool(s.cookies))
r=s.post(BASE+'/profiles/create',json={'label':'Public preview integration smoke'},headers=h);print('profile_create',r.status_code,r.json());pid=r.json().get('profile_id')
r=s.post(BASE+'/bot/turn',json={'message':'How does report generation work?'},headers=h);print('bot',r.status_code,r.json())
r=s.post(BASE+'/intake',json={'profile_id':pid,'consent':True,'focus':'general','birth':{'date':'1990-01-01','time':'12:00','city':'Delhi','country':'India'}},headers=h);print('intake',r.status_code,r.json())
r=s.post(BASE+'/reports/build',json={'profile_id':pid},headers=h);print('report_build',r.status_code,r.json());
if r.status_code==201:
 rid=r.json()['report']['report_id'];r=s.post(BASE+'/whatsapp/manifest',json={'report_id':rid,'whatsapp_optin':True},headers=h);print('whatsapp_manifest',r.status_code,r.json())
print('external_whatsapp_sent=false; real_payment=false; no customer-facing entitlement claimed')
