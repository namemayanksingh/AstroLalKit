import uuid
from app import app, db, phash


def login(client, phone):
    r=client.post('/api/auth/otp/request',json={'phone':phone}); assert r.status_code==200
    v=client.post('/api/auth/otp/verify',json={'challenge':r.json['challenge'],'code':r.json['test_code']}); assert v.status_code==200


def test_family_consent_access_and_revoke():
    owner,member,outsider=app.test_client(),app.test_client(),app.test_client()
    login(owner,'9876543210'); login(member,'9123456789')
    inv=owner.post('/api/family/invite',json={'phone':'9123456789','role':'member'})
    assert inv.status_code==200
    fid=inv.json['invite_id']
    assert member.post('/api/family/accept',json={'invite_id':fid,'consent':False}).status_code==400
    accepted=member.post('/api/family/accept',json={'invite_id':fid,'consent':True})
    assert accepted.status_code==200; pid=accepted.json['profile_id']
    assert member.get('/api/profiles/'+pid+'/reports').status_code==200
    assert owner.get('/api/profiles/'+pid+'/reports').status_code==200
    assert outsider.get('/api/profiles/'+pid+'/reports').status_code==401
    assert owner.post('/api/family/revoke',json={'invite_id':fid}).status_code==200
    assert member.post('/api/intake',json={'profile_id':pid,'consent':True,'birth':{'date':'1990-01-01','time':'12:00','city':'Delhi','country':'India'},'focus':'general'}).status_code==403
