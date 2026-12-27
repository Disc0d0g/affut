import json, os, urllib.parse, urllib.request
os.makedirs('out',exist_ok=True)
def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Affut/1.0'}),timeout=60) as r: return r.read().decode('utf8','replace')
    except Exception as e:
        try: return 'ERR '+str(e)+' '+e.read().decode('utf8','replace')[:500]
        except Exception: return 'ERR '+str(e)
B='https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST='
L=['patrinat_pn2:pn','patrinat_rnc:pnm','patrinat_cdl2:cdl','patrinat_rncfs:rncfs','patrinat_rnn:rnn','patrinat_pnr:pnr','patrinat_ramsar:ramsar','patrinat_rb:rb','patrinat_sic:sic','patrinat_znieff2:znieff2','patrinat_cen:cen','patrinat_zps:zps','patrinat_apb:apb','patrinat_rnr:rnr','patrinat_znieff1:znieff1','patrinat_pn:parc_national']
o={}
for l in L:
    d=get(B+f'DescribeFeatureType&TYPENAMES={l}&OUTPUTFORMAT=application/json')
    try: o[l]=[p['name']+':'+p.get('localType','') for p in json.loads(d)['featureTypes'][0]['properties']]
    except Exception: o[l]=d[:300]
    x=get(B+f'GetFeature&TYPENAMES={l}&OUTPUTFORMAT=application/json&PROPERTYNAME=nom_site,url_fiche,gest_site,id_mnhn&COUNT=1'); o[l+' ex']=x[:400]
def cql(lng,lat):
    d=.0003;a,b,c,e=[f'{v:.5f}' for v in (lng-d,lat-d,lng+d,lat+d)]
    return urllib.parse.quote(f'INTERSECTS(geom,SRID=4326;POLYGON(({a} {b},{c} {b},{c} {e},{a} {e},{a} {b})))')
P={'vanoise':(6.75,45.38,'patrinat_pn2:pn'),'scandola':(8.57,42.37,'patrinat_rnc:pnm'),'cdl':(4.60,43.42,'patrinat_cdl2:cdl'),'camargue':(4.55,43.52,'patrinat_ramsar:ramsar'),'orlu':(1.98,42.65,'patrinat_rncfs:rncfs'),'bauges':(6.2,45.65,'patrinat_rncfs:rncfs')}
for k,(x,y,l) in P.items(): o[k]=get(B+f'GetFeature&TYPENAMES={l}&OUTPUTFORMAT=application/json&PROPERTYNAME=nom_site,url_fiche,gest_site,id_mnhn&CQL_FILTER={cql(x,y)}&COUNT=5')[:900]
json.dump(o,open('out/wfs.json','w'),ensure_ascii=False,indent=1)
