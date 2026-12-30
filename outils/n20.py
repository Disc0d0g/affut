# Retours du 30/12/2026, 18 h 30 : raretés sur la carte, zones de quiétude triées, accueil sans spot proche.
# python3 n20.py <suffixe> <largeur> <sombre> <captures> <blocs : rare,quiet,vide>
import os,sys
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'n19.py')).read();exec(s[:s.index('def s_avis')].replace("__file__",repr(os.path.abspath(__file__))))
def box(la,ln,d=.012):return {'type':'Polygon','coordinates':[[[ln-d,la-d],[ln+d,la-d],[ln+d,la+d],[ln-d,la+d],[ln-d,la-d]]]}
M=lambda l:[i+1 in l for i in range(12)]
HIV=M([12,1,2,3,4,5,6]);SX='Zone de quiétude de la faune sauvage dans la Réserve naturelle nationale de la Haute Chaîne du Jura. '
QZ=[('Zone de quiétude de la faune sauvage La Calame',None,HIV,SX+'Du 15 décembre au 30 juin, cette zone est interdite à toute personne.<br>',45.970,6.340),
 ('Zone de quiétude de la faune sauvage Les Brûlats',None,HIV,SX+"Du 15 décembre au 30 juin, il est interdit de sortir des sentiers de randonnée spécifiquement balisés pour cette période, à pied, en raquettes ou à ski.",45.975,6.358),
 ('Réserve naturelle nationale de la Haute-Chaîne du Jura',None,M(range(1,13)),'Sont interdits : les chiens même tenus en laisse, la cueillette.',45.972,6.345),
 ('APPB Corniches',None,M([2,3,4,5,6]),"Dans ce périmètre, est interdit pendant la période de reproduction (du 15/02 au 01/07) : la pratique de l'escalade.",45.985,6.350),
 ('APPB du Marais',None,M(range(1,13)),'Les feux sont interdits.',45.98,6.33),
 ('Grand tétras - hiver',53,HIV,'Le Grand Tétras est une espèce emblématique.',45.97,6.35)]
QF=[{'type':'Feature','id':900+i,'geometry':box(la,ln,.03 if sp else .009),'properties':{'name':n,'species_id':sp,'period':pe,'description':d,'info_url':'https://www.rnn-hautechainedujura.fr/reglementation/','structure':4}} for i,(n,sp,pe,d,la,ln) in enumerate(QZ)]
api19=api
def api(r):
    u=r.request.url;J=lambda o:r.fulfill(body=json.dumps(o),content_type='application/json',headers={'access-control-allow-origin':'*'})
    if 'biodiv-sports' in u:return J({'type':'FeatureCollection','features':QF,'next':None})
    if 'api.gbif.org' in u and 'occurrence/search' in u:
        q=U.parse_qs(U.urlparse(u).query);B0=[x for x in IDX if x[4]=='o'][:40]
        if '1200' in (q.get('facetLimit') or []):return J({'count':90000,'facets':[{'counts':[{'name':str(x[0]),'count':(3+i if i<7 else 900)} for i,x in enumerate(B0)]}]})
        if q.get('limit')==['300']:
            OCC.append(q);k=q['taxonKey'];res=[]
            for i,x in enumerate(k):
                for j in range(2+i%3):res.append({'speciesKey':int(x),'decimalLatitude':45.955+.006*((i*3+j)%7),'decimalLongitude':6.32+.009*((i*5+j)%8),'coordinateUncertaintyInMeters':[25,None,3535,800][(i+j)%4],'eventDate':['2024-05-1%d'%j,'2019','2022-06-01T08:00:00'][(i+j)%3]})
            return J({'count':len(res),'endOfRecords':True,'results':res})
    return api19(r)
OCC=[]
from PIL import Image as _I;import io as _io
def pix(pg,rgb,tol=14,go=False,x0=0):
    im=_I.open(_io.BytesIO(pg.screenshot())).convert('RGB');w,h=im.size;W=pg.viewport_size['width'];k=w/W;P=[(x,y) for y in range(int(130*k),h-int(120*k),2) for x in range(int(x0*k),w,2) if all(abs(a-b)<tol for a,b in zip(im.getpixel((x,y)),rgb))]
    if go and P:x,y=P[len(P)//2];pg.mouse.click(x/k,y/k);pg.wait_for_timeout(900)
    return len(P)
def s_rare(pg,chk,clk):
    pg.wait_for_timeout(1500);clk('#drawer [data-a=hrare]');pg.wait_for_timeout(2500);print('raretés',TX(pg,'#hRare',260));pg.evaluate("document.querySelector('#hRare').scrollIntoView()");chk('rare liste')
    print('ordre accueil',PR(pg,'#drawer .db h3'),'| dernier bloc',TX(pg,'#drawer .db>*:last-child',60))
    clk('[data-rmap]');pg.wait_for_timeout(1800);print('barre',TX(pg,'#rarebar'),'| tiroir fermé',pg.evaluate("document.querySelector('#drawer').hidden"),'| toast',TX(pg,'#toast'));print('requête',len(OCC),OCC and {k:(v if k!='taxonKey' else len(v)) for k,v in OCC[-1].items()});chk('rare carte')
    print('points roses',pix(pg,(190,24,93),go=True));print('bulle',TX(pg,'.leaflet-popup',300));chk('rare bulle')
    clk('.leaflet-popup [data-rsp]');pg.wait_for_timeout(1500);print('fiche',TX(pg,'#spot h2'));clk('#rarebar button');pg.wait_for_timeout(300);print('effacé',pg.evaluate("document.querySelector('#rarebar').hidden"),pix(pg,(190,24,93)))
    clk('#spot [data-a=spxclose]');pg.wait_for_timeout(300)
    pg.evaluate("location.hash='#s=n10072469888@45.9713,6.3468'");pg.wait_for_timeout(2500);clk('#spot [data-spv=sp]');pg.wait_for_timeout(1200);clk('#spot [data-a=cls][data-v=rare]');pg.wait_for_timeout(2500);print('fiche du spot',TX(pg,'#spBox',120));chk('rare spot')
    clk('#spot [data-rmap]');pg.wait_for_timeout(1800);print('barre',TX(pg,'#rarebar'),pg.evaluate("document.querySelector('#spot').className"));chk('rare spot carte')
def s_quiet(pg,chk,clk):
    pg.evaluate("location.hash='#s=n10072469888@45.9713,6.3468'");pg.wait_for_timeout(2500);print('bon à savoir',TX(pg,'#spQ'));chk('quiet fiche');clk('#spQ button');pg.wait_for_timeout(1500);print('liste',TX(pg,'#quietBox',900));chk('quiet liste')
    put(pg,{'zinfo':'bio'});print('explication',TX(pg,'#lexBox .gshp',900));chk('quiet info');pg.evaluate("document.querySelector('#lexBox [data-ov=bio],#lexBox [data-ovg=bio]').click()");pg.wait_for_timeout(300);clk('#lexBox .x')
    pg.evaluate("[...document.querySelectorAll('#spot button')].find(b=>b.textContent.trim()==='×').click()");pg.wait_for_timeout(1800);chk('quiet carte');print('rouge',pix(pg,(153,27,27),go=True));print('bulle',TX(pg,'.leaflet-popup',500));chk('quiet bulle')
def s_vide(pg,chk,clk):
    pg.wait_for_timeout(2500);print('spots',TX(pg,'#hSpots',300));pg.evaluate("document.querySelector('#hSpots').scrollIntoView()");chk('vide accueil');clk('[data-a=hsais]');pg.wait_for_timeout(1500);print('saison',TX(pg,'#drawer .dh',80),'| zone',TX(pg,'#zoneSp',120));chk('vide saison')
BL=(sys.argv[5] if len(sys.argv)>5 else 'rare,quiet,vide').split(',')
with sync_playwright() as p:
    ST={'int':['bird','mam'],'cls':'bird','hs':'a','pl':'home'}
    if 'rare' in BL:run(p,'rare',{'home':{'lat':45.97,'lng':6.34,'name':'Dingy'}},ST,s_rare,'home')
    if 'quiet' in BL:run(p,'quiet',{},ST,s_quiet,'map')
    if 'vide' in BL:run(p,'vide',{'home':{'lat':47.30,'lng':1.30,'name':'Ailleurs'}},ST,s_vide,'home');run(p,'vide_c',{'home':{'lat':47.30,'lng':1.30,'name':'Ailleurs'}},{**ST,'hs':'b'},s_vide,'home')
print('FIN',N[0],'captures')
