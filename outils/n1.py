from playwright.sync_api import sync_playwright
import os,mimetypes,json,io,re,subprocess,urllib.parse as U,zlib,struct
from PIL import Image
T='/home/claude/affut-tmp/';B='https://affut-nature.fr/';RP=os.environ.get('RP','/home/claude/affut/')
P=json.load(open(RP+'photos.json'));IDX=json.load(open(RP+'index-especes.json'))['s'];BY={r[0]:r for r in IDX}
SHA='27e3d82';g=lambda f:subprocess.run(['git','-C',T,'show',f'{SHA}:{f}'],capture_output=True).stdout
log=json.loads(g('out/log.json'));ix={k:i for i,k in enumerate(log['order'])};byf={v[0]:k for k,v in P['s'].items()};PL={}
def pic(url):
    k=byf.get(U.unquote(url.split('/thumb/',1)[1]).rsplit('/',1)[0]) if '/thumb/' in url else None;i=ix.get(k)
    if i is None:i=5
    if i//100 not in PL:PL[i//100]=Image.open(io.BytesIO(g('out/pl%02d.jpg'%(i//100))))
    n=i%100;x,y=(n%10)*154,(n//10)*102;o=io.BytesIO();PL[i//100].crop((x,y,x+150,y+84)).resize((330,185)).save(o,'JPEG');return o.getvalue()
def png(c):
    o=io.BytesIO();Image.new('RGBA',(256,256),c).save(o,'PNG');return o.getvalue()
TILE=png((214,226,205,255));CLEAR=png((0,0,0,0))
WFS={'patrinat_zps:zps':('LAC DU BOURGET-CHAUTAGNE-RHÔNE','FR8212004'),'patrinat_sic:sic':('Lac du Bourget-Chautagne-Rhône','FR8201771'),'patrinat_znieff1:znieff1':('Marais de Chautagne','8201'),'patrinat_znieff2:znieff2':('Ensemble fonctionnel du Rhône','8202'),'patrinat_ramsar:ramsar':('Le lac du Bourget et le marais de Chautagne','FR72'),'patrinat_rnn:rnn':('Delta de la Dranse','FR36'),'patrinat_pnr:pnr':('Massif des Bauges','FR80')}
CALLS=[]
def api(r):
    u=r.request.url;h=U.urlparse(u).hostname or '';q=U.parse_qs(U.urlparse(u).query);CALLS.append(u)
    J=lambda o:r.fulfill(body=json.dumps(o),content_type='application/json',headers={'access-control-allow-origin':'*'})
    if h=='unpkg.com':
        f='/home/claude/lib/package/dist/'+u.split('/dist/',1)[1];return r.fulfill(path=f,content_type=mimetypes.guess_type(f)[0])
    if 'gbif.org' in h:
        m=re.search(r'/species/(\d+)',u)
        if m:
            s=BY.get(int(m.group(1)));return J({'canonicalName':s[2],'order':s[6],'class':'Aves' if s[4]=='o' else 'Mammalia','results':[{'vernacularName':s[1],'language':'fra','source':'TAXREF'}]} if s else {})
        if 'coordinateUncertaintyInMeters' in q:return J({'count':0,'facets':[],'results':[]})   # positions larges : aucune
        t=(q.get('taxonKey') or [''])[0];grp={'212':'o','359':'m'}.get(t);l=[x for x in IDX if x[4]==(grp or 'o')][:40]
        fa=(q.get('facet') or [''])[0]
        if fa=='month':return J({'count':100,'facets':[{'counts':[{'name':str(i+1),'count':(i*7)%13+2} for i in range(12)]}]})
        if fa=='year':return J({'count':9,'facets':[{'counts':[{'name':'2025','count':3}]}]})
        return J({'count':9999,'facets':[{'counts':[{'name':str(x[0]),'count':300-i*7} for i,x in enumerate(l)]}],'results':[]})
    if 'wikipedia.org' in h:
        t=(q.get('titles') or [''])[0];return J({'query':{'pages':{'1':{'title':t,'extract':t+' est une espèce commune en Europe. Elle se nourrit surtout d’insectes et de graines.','fullurl':'https://fr.wikipedia.org/wiki/'+U.quote(t),'thumbnail':{'source':'https://upload.wikimedia.org/x/thumb/a/aa/X.jpg/330px-X.jpg'},'pageimage':'X.jpg'}}}})
    if 'commons.wikimedia.org' in h:return J({'query':{'pages':{'1':{'title':'File:X.jpg','imageinfo':[{'extmetadata':{'Artist':{'value':'Quelqu’un'},'LicenseShortName':{'value':'CC BY 4.0'}}}]}}}})
    if 'wikimedia.org' in h:return r.fulfill(body=pic(u),content_type='image/jpeg')
    if 'geopf' in h and '/wfs' in u:
        n=WFS.get((q.get('TYPENAMES') or [''])[0]);return J({'type':'FeatureCollection','features':[{'type':'Feature','geometry':None,'properties':{'nom_site':n[0],'url_fiche':'https://inpn.mnhn.fr/x','gest_site':'','id_mnhn':n[1]}}] if n else []})
    if 'geo.admin.ch' in h and 'identify' in u:return J({'results':[{'layerBodId':'ch.bafu.bundesinventare-vogelreservate','featureId':3,'layerName':"Réserves d'oiseaux d'eau et de migrateurs",'attributes':{'label':'Les Grangettes'}}]})
    if 'open-meteo' in h and 'geocoding' in h:return J({'results':[]})
    if 'open-meteo' in h:
        d=['2026-12-29','2026-12-30','2026-12-31','2027-01-01'];hr=[f'{x}T{i:02d}:00' for x in d for i in range(24)]
        return J({'daily':{'time':d,'sunrise':[x+'T08:12' for x in d],'sunset':[x+'T16:50' for x in d],'weather_code':[3]*4,'temperature_2m_max':[4]*4,'temperature_2m_min':[-1]*4,'precipitation_sum':[0]*4,'wind_speed_10m_max':[12]*4},'hourly':{'time':hr,'temperature_2m':[2]*96,'weather_code':[3]*96,'wind_speed_10m':[8]*96,'precipitation':[0]*96,'precipitation_probability':[10]*96,'cloud_cover':[50]*96},'current':{}})
    if 'biodiv-sports' in h:return J({'type':'FeatureCollection','features':[],'results':[],'next':None})
    if 'hubeau' in h:return J({'data':[],'count':0})
    if h.startswith('fonts'):return r.fulfill(body='',content_type='text/css')
    if 'wms' in u.lower():return r.fulfill(body=CLEAR,content_type='image/png')
    if r.request.resource_type=='image':return r.fulfill(body=TILE,content_type='image/png')
    return r.fulfill(status=503,body='')
def setup(p,w=390,h=844,dark=False,st=None,book=None,start='map',ua=None):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);o={}
    if ua:o['user_agent']=ua
    ctx=b.new_context(viewport={'width':w,'height':h},service_workers='block',locale='fr-FR',timezone_id='Europe/Paris',color_scheme='dark' if dark else 'light',has_touch=w<700,is_mobile=w<700,permissions=['clipboard-read','clipboard-write'],**o)
    def hh(r):
        u=r.request.url
        if u.startswith(B):
            f=RP+(U.urlparse(u).path[1:] or 'index.html');return r.fulfill(path=f,content_type=mimetypes.guess_type(f)[0] or 'application/json') if os.path.isfile(f) else r.fulfill(status=404)
        return api(r)
    ctx.route('**/*',hh);ss={'qskip':1,'hsAsk':1,'start':start,'v2':1,'v3':1};ss.update(st or {})
    if st is not False:ctx.add_init_script("try{if(!localStorage['affut.set.v1'])localStorage.setItem('affut.set.v1',%s);if(!localStorage['affut.book.v1'])localStorage.setItem('affut.book.v1',%s)}catch(e){}"%(json.dumps(json.dumps(ss)),json.dumps(json.dumps(book or {}))))
    pg=ctx.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.on('dialog',lambda d:d.accept());return b,ctx,pg,er
def mont(fs,o):
    im=[Image.open(f) for f in fs];c=Image.new('RGB',(sum(i.width for i in im)+10*len(im),max(i.height for i in im)),'white');x=0
    for i in im:c.paste(i,(x,0));x+=i.width+10
    c.save(o)
