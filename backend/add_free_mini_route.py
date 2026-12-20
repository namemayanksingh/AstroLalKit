from pathlib import Path
p=Path(__file__).parent.parent/'backend'/'app.py'
t=p.read_text(encoding='utf-8')
needle="@app.post('/api/payments/test-order')"
route="""@app.post('/api/free-mini')
@auth
def free_mini():
 v=request.get_json(silent=True) or {};pid=str(v.get('profile_id',''));p=profile_access(g.uid,pid,True)
 if not p or p['role']=='view':return jsonify(error='Profile access denied'),403
 if v.get('consent') is not True or not p['consent']:return jsonify(error='Consented intake required'),400
 b=dec(p['birth_enc'])
 if not b.get('date') or not b.get('time'):return jsonify(error='Complete birth date/time and consent first'),400
 geo=json.loads((ROOT/'backend'/'city_coordinates_test.json').read_text(encoding='utf8'))
 key=(b['city'].strip().lower(),b['country'].strip().lower());loc=geo.get('|'.join(key))
 if not loc:return jsonify(error='Birth city is not in the reviewed coordinate list; no location is guessed.'),409
 try:
  from chart_engine import chart
  facts=chart(b['date'],b['time'],loc['lat'],loc['lon'],loc.get('tz',5.5))
  rules=json.loads((ROOT/'rules_db.json').read_text(encoding='utf8'))
  eligible={(r['graha'],int(r['teva_house'])):r for r in rules['rules'] if r.get('page_verified') and r.get('paid_report_eligible')}
  body_map={'Sun':'Sun','Moon':'Moon','Mercury':'Mercury','Venus':'Venus','Mars':'Mars','Jupiter':'Jupiter','Saturn':'Saturn','Rahu_mean':'Rahu','Ketu_mean':'Ketu'}
  match=None
  for body,graha in body_map.items():
   pos=facts['positions'].get(body,{})
   rule=eligible.get((graha,int(pos.get('lal_kitab_teva_house',0))))
   if rule:match={'graha':graha,'house':int(pos['lal_kitab_teva_house']),'rule':rule};break
  rid=str(uuid.uuid4())
  with db() as c:c.execute('INSERT INTO reports(id,profile_id,owner_id,order_id,free,status,path,created) VALUES(?,?,?,?,?,?,?,?)',(rid,pid,g.uid,None,1,'ready',None,int(time.time())))
  audit(g.uid,'free_mini_build',rid,'chart-calculated-one-source-match-or-none')
  theme=None
  if match:
   r=match['rule'];src=r['source'];u=src['original_urdu_edition_page']
   theme={'title':match['graha']+' in Teva house '+str(match['house']),'tradition_summary':r['original_text_summary'],'reflection':r['safe_modern_interpretation'],'citation':{'edition':'1942 original Urdu edition','printed_page':u['original_printed_page'],'scan_pdf_page':u['original_scan_pdf_page'],'url':u['original_scan_url']}}
  return jsonify(ok=True,report_id=rid,tier='free_mini',chart_engine=facts['engine'],chart_facts=facts['positions'],one_source_cited_theme=theme,locked_sections=['full planetary interpretation','cross-theme synthesis','extended reflection journal','downloadable paid PDF'],disclaimer='Traditional astrology reflection only, not scientific prediction or professional advice. No outcome is guaranteed.',human_review='Editorial review pending; free mini is an automated preview.'),201
 except (ValueError,KeyError,TypeError) as e:return jsonify(error='Chart or source interpretation unavailable; fail closed',reason=str(e)[:180]),409

"""
if needle not in t: raise SystemExit('insertion anchor missing')
t=t.replace(needle,route+needle,1)
p.write_text(t,encoding='utf-8')
