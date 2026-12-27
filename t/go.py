import json, os, urllib.parse, urllib.request
os.makedirs('out',exist_ok=True)
def get(u,h={}):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Affut/1.0',**h}),timeout=60) as r: return r.status,dict(r.headers),r.read().decode('utf8','replace')
    except Exception as e: return 0,{},str(e)
B='https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST='
_,_,t=get(B+'GetFeature&TYPENAMES=patrinat_pn2:pn&OUTPUTFORMAT=application/json&PROPERTYNAME=nom_site,id_mnhn,surf_off,cd_sig,area_sig&COUNT=40')
open('out/pn.txt','w').write('\n'.join(str(f['properties']) for f in json.loads(t)['features']))
s,h,b=get('https://api.gbif.org/v1/species/2490719');open('out/h.txt','w').write(str(h))
s,h,b=get('https://www.goatcounter.com/help/pixel');open('out/pixel.html','w').write(b)
s,h,b=get('https://www.goatcounter.com/privacy');open('out/priv.html','w').write(b)
