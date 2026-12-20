"""Private local actual-chart report generator. Only called after backend intake consent; output remains private and unpaid until verified test entitlement."""
import json,uuid,time
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from app import DATA,REPORTS,db,dec,audit,ROOT
import sys
sys.path.insert(0,str(ROOT))
from chart_engine import chart
RULES=json.loads((ROOT/'rules_db.json').read_text(encoding='utf8'));MAP={(r['graha'],int(r['teva_house'])):r for r in RULES['rules'] if r.get('page_verified') and r.get('paid_report_eligible')}
BODY={'Sun':'Sun','Moon':'Moon','Mercury':'Mercury','Venus':'Venus','Mars':'Mars','Jupiter':'Jupiter','Saturn':'Saturn','Rahu_mean':'Rahu','Ketu_mean':'Ketu'}
def build_for_profile(profile_id,owner_id):
 with db() as c:p=c.execute('SELECT * FROM profiles WHERE id=? AND owner_id=? AND deleted=0',(profile_id,owner_id)).fetchone()
 if not p or not p['consent']:raise PermissionError('Consented owner/member profile required')
 b=dec(p['birth_enc']);geo_path=ROOT/'backend'/'city_coordinates_test.json';geo_path=geo_path if geo_path.exists() else ROOT/'city_coordinates_test.json';geo=json.loads(geo_path.read_text(encoding='utf8'))
 key=(b['city'].strip().lower(),b['country'].strip().lower());loc=geo.get('|'.join(key))
 if not loc:raise ValueError('City is not in approved coordinate table; fail closed. Do not geocode arbitrary free-text or infer coordinates.')
 facts=chart(b['date'],b['time'],loc['lat'],loc['lon'],loc.get('tz',5.5));matched=[]
 for body,graha in BODY.items():
  pos=facts['positions'][body];h=int(pos['lal_kitab_teva_house']);r=MAP.get((graha,h))
  if r:matched.append({'body':body,'graha':graha,'house':h,'rule':r})
 rid=str(uuid.uuid4());path=(REPORTS/(rid+'.pdf')).resolve();c=canvas.Canvas(str(path),pagesize=A4);w,h=A4;y=h-48
 def line(text,indent=0):
  nonlocal y
  from reportlab.lib.utils import simpleSplit
  for q in simpleSplit(str(text),'Helvetica',9,w-80-indent):
   c.drawString(40+indent,y,q);y-=14
   if y<55:c.showPage();y=h-48
 line('Lal Kitab Lens | Source-cited reflection reading');line('Private draft — unpaid; server entitlement required before customer download');line('Astrology is a traditional belief system for entertainment and reflection, not scientific prediction. No outcome is guaranteed.');line('');line('Chart method: Skyfield '+facts['engine_version']+' / NASA JPL DE440s; geocentric apparent ecliptic of date; linear Lahiri approximation; whole-sign houses from sidereal ascendant, Teva fixed-sign overlay Aries=1 through Pisces=12.');line('Birth time/location uncertainty can change ascendant and houses. City-coordinate lookup record: '+key[0]+', '+key[1]+'.');line('');line('Calculated chart facts')
 for body,pos in facts['positions'].items():line(body+': '+pos.get('sign','')+' '+str(pos.get('degree_in_sign',''))+'°, house '+str(pos.get('lal_kitab_teva_house','')))
 line('');line('Source-cited traditional themes (non-predictive reflection)')
 if not matched:line('No available page-located rule matches the chart; no doctrine is invented.')
 for m in matched:
  r=m['rule'];s=r['source'];u=s['original_urdu_edition_page'];line(m['graha']+' in Teva house '+str(m['house'])+' | '+r['rule_id']);line('Source summary: '+r['original_text_summary',] if False else 'Source summary: '+r['original_text_summary'],2);line('Reflection: '+r['safe_modern_interpretation'],2);line('1942 source page crosswalk: printed p.'+str(u['original_printed_page'])+', original Urdu scan PDF p.'+str(u['original_scan_pdf_page'])+' — '+u['original_scan_url'],2);line('Hindi transliteration cross-check: printed p.'+str(s['printed_page'])+', PDF p.'+str(s['pdf_page'])+' — '+s['pdf_page_url'],2);line('')
 line('Coverage: only available 36 planet-in-Teva-house paraphrases from 1942 source database; Urdu text/translation not independently collated; source rights clearance pending. Rin taxonomy, Pakka Ghar, aspects and remedies are not applied in this build.');line('No medical, financial, legal, marriage, fertility, lifespan, death, curse, guaranteed result or fear claim. Do not make major decisions solely from astrology.');line('Human review required before delivery. Birth data is stored encrypted; report remains private.');c.save()
 from private_storage import put_pdf
 stored_path,object_key,digest,size=put_pdf(path,rid)
 with db() as c:c.execute('INSERT INTO reports(id,profile_id,owner_id,order_id,free,status,path,created,object_key,sha256,size_bytes) VALUES(?,?,?,?,?,?,?,?,?,?,?)',(rid,profile_id,owner_id,None,0,'review_pending',stored_path,int(time.time()),object_key,digest,size))
 if object_key:path.unlink(missing_ok=True)
 audit(owner_id,'report_build',rid,'private-unpaid-source-cited-storage-'+('s3' if object_key else 'local-test'));return {'report_id':rid,'path':stored_path,'sha256':digest,'size_bytes':size,'storage':'private-s3' if object_key else 'local-test-only','chart_engine':facts['engine'],'rule_count':len(matched),'citation_count':len(matched)*2,'status':'review-pending-private','external_delivery':False}
if __name__=='__main__':print('Report builder module ready; call build_for_profile only for a consented synthetic/test profile. No CLI intake or external delivery.')
