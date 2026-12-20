"""Lal Kitab Lens chart facts: Skyfield + JPL DE440s, Lahiri sidereal.
No interpretation model can modify astronomical facts.
Convention chosen: retain each planet's whole-sign house number counted from the sidereal ascendant, then overlay the fixed Lal Kitab Teva sequence Aries=house 1, Taurus=2 ... Pisces=12. Natal sign is kept as a separate fact; Teva fixed sign is a house-position label. This matches the ascendant-based Teva convention used in main source summaries; the alternative sign-number-as-house convention is recorded as excluded.
"""
from __future__ import annotations
import datetime, json, math, pathlib
from skyfield.api import load
from skyfield.framelib import ecliptic_frame

ROOT = pathlib.Path(__file__).resolve().parent
EPHEM = ROOT / 'de440s.bsp'  # JPL DE440 short, 1849-2150; downloaded once if absent
SIGNS = ['Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces']
BODIES = {'Sun':'Sun','Moon':'Moon','Mercury':'Mercury','Venus':'Venus','Mars':'Mars Barycenter','Jupiter':'Jupiter Barycenter','Saturn':'Saturn Barycenter'}
# Lahiri/Chitrapaksha ayanamsha: standard linear precession approximation around J2000.
# Anchor 2000-01-01.5: 23°51′25.5″; rate 50.290966 arcsec/year.
def lahiri_ayanamsha_deg(jd_tt):
    years=(jd_tt-2451545.0)/365.25
    return (23 + 51/60 + 25.5/3600) + years*(50.290966/3600)
def wrap(x): return x % 360.0
def sign_fields(lon):
    lon=wrap(lon); s=int(lon//30)
    return {'longitude_deg':round(float(lon),8),'sign':SIGNS[s],'degree_in_sign':round(float(lon-30*s),8),'lal_kitab_teva_house':int(s+1)}
def ascendant_tropical_deg(gmst_deg, longitude_deg, latitude_deg, obliquity_deg):
    theta=math.radians(wrap(gmst_deg+longitude_deg)); phi=math.radians(latitude_deg); eps=math.radians(obliquity_deg)
    # Ascendant intersection of ecliptic and eastern horizon, normalized 0..360.
    lam=math.degrees(math.atan2(math.cos(theta),-(math.sin(theta)*math.cos(eps)+math.tan(phi)*math.sin(eps))))
    return wrap(lam)
def chart(date_iso,time_iso,lat,lon,timezone_offset_hours=5.5,ephemeris_path=None):
    local=datetime.datetime.fromisoformat(date_iso+'T'+time_iso)
    utc=local-datetime.timedelta(hours=float(timezone_offset_hours))
    from skyfield.api import Loader
    loader=Loader(str(ROOT))
    chosen=pathlib.Path(ephemeris_path) if ephemeris_path else EPHEM
    eph=loader(str(chosen)) if chosen.exists() else loader('de440s.bsp')
    ts=loader.timescale(); t=ts.utc(utc.year,utc.month,utc.day,utc.hour,utc.minute,utc.second+utc.microsecond/1e6)
    earth=eph['Earth']; frame=ecliptic_frame
    ay=lahiri_ayanamsha_deg(t.tt)
    positions={}
    for name,key in BODIES.items():
        body=eph[key]
        # Apparent geocentric position, ecliptic of date; astrological longitudes conventionally use geocentric apparent.
        apparent=earth.at(t).observe(body).apparent()
        lat_ecl,lon_ecl,distance=apparent.frame_latlon(frame)
        tropical=wrap(lon_ecl.degrees)
        sid=wrap(tropical-ay)
        f=sign_fields(sid)
        f.update({'retrograde':False,'motion_method':'daily finite-difference geocentric longitude'})
        positions[name]=f
    # mean node from Meeus low-order lunar ascending node formula; Ketu opposite.
    T=(t.tt-2451545.0)/36525.0
    rahu_trop=wrap(125.04452-1934.136261*T+0.0020708*T*T+T*T*T/450000.0)
    rahu=wrap(rahu_trop-ay); ketu=wrap(rahu+180.0)
    positions['Rahu_mean']=sign_fields(rahu); positions['Ketu_mean']=sign_fields(ketu)
    # Compute apparent sidereal-time ascendant from Earth rotation / local longitude.
    # GMST polynomial evaluated at UT1≈UTC; good for degree-level historical cross-check.
    jd_ut=2440587.5+(utc-datetime.datetime(1970,1,1)).total_seconds()/86400.0
    d=jd_ut-2451545.0; T_ut=d/36525.0
    gmst=wrap(280.46061837+360.98564736629*d+0.000387933*T_ut*T_ut-T_ut*T_ut*T_ut/38710000.0)
    # Mean obliquity of date (arcseconds polynomial).
    U=T/100.0
    eps_arcsec=84381.448-4680.93*U-1.55*U*U+1999.25*U**3-51.38*U**4-249.67*U**5-39.05*U**6+7.12*U**7+27.87*U**8+5.79*U**9+2.45*U**10
    asc_trop=ascendant_tropical_deg(gmst,lon,lat,eps_arcsec/3600.0)
    asc_sid=wrap(asc_trop-ay); asc=sign_fields(asc_sid); asc['retrograde']=False
    positions['Ascendant']=asc
    asc_sign=int(asc_sid//30)
    for name,p in positions.items():
        if name=='Ascendant':
            p['vedic_whole_sign_house']=1; p['lal_kitab_teva_house']=1; p['teva_fixed_sign']='Aries'; continue
        h=((int(p['longitude_deg']//30)-asc_sign)%12)+1
        p['vedic_whole_sign_house']=h
        p['lal_kitab_teva_house']=h
        p['natal_sign_number']=int(p['longitude_deg']//30)+1
        p['teva_fixed_sign']=SIGNS[h-1]
    # Planet motion direction from positions ±30 min, deterministic numerical derivative.
    for name,key in BODIES.items():
        body=eph[key]; t0=ts.utc(utc.year,utc.month,utc.day,utc.hour,utc.minute,utc.second+utc.microsecond/1e6-1800)
        t1=ts.utc(utc.year,utc.month,utc.day,utc.hour,utc.minute,utc.second+utc.microsecond/1e6+1800)
        def sl(tt):
            aa=earth.at(tt).observe(body).apparent(); _,ll,_=aa.frame_latlon(frame); return wrap(ll.degrees-lahiri_ayanamsha_deg(tt.tt))
        delta=(sl(t1)-sl(t0)+180)%360-180
        positions[name]['retrograde']=bool(delta<0)
    return {'engine':'Skyfield (MIT) + NASA/JPL DE440s','engine_version':__import__('skyfield').__version__,'ephemeris':'JPL DE440s','ephemeris_range':'1849-2150','system':'geocentric apparent ecliptic of date; Lahiri sidereal approximation; standard Vedic whole-sign houses + Lal Kitab Teva fixed zodiac mapping','ayanamsha_deg':round(ay,8),'birth_input':{'date':date_iso,'time':time_iso,'lat':lat,'lon':lon,'timezone_offset_hours':timezone_offset_hours,'utc':utc.isoformat()},'positions':positions,'conventions':{'vedic_whole_sign_house':'count houses from sidereal ascendant sign','lal_kitab_teva_house':'retain whole-sign house counted from ascendant; overlay fixed Teva sign sequence Aries=house1 through Pisces=house12; natal sign kept separately; chosen ascendant-based convention; sign-number-as-house alternative excluded','nodes':'mean Rahu from Meeus low-order ascending-node formula; Ketu exactly opposite','ayanamsha':'linear Lahiri precession approximation anchored J2000; not a full published Indian almanac algorithm'},'disclaimer':'Traditional astrology for entertainment/reflection; astronomy positions are calculated, interpretations are belief-based.'}
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser(); ap.add_argument('--date',default='1990-01-01'); ap.add_argument('--time',default='12:00'); ap.add_argument('--lat',type=float,default=28.6139); ap.add_argument('--lon',type=float,default=77.2090); ap.add_argument('--tz',type=float,default=5.5); ap.add_argument('--out'); a=ap.parse_args(); r=chart(a.date,a.time,a.lat,a.lon,a.tz); s=json.dumps(r,indent=2); print(s)
 if a.out: open(a.out,'w',encoding='utf8').write(s)
