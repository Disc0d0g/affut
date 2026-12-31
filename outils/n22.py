"""Hors ligne pour de vrai : sw.js actif, puis réseau coupé. python3 outils/n22.py <suffixe> <largeur> <sombre 0/1> <captures 0/1>"""
import os,sys
os.environ['PW_EXPERIMENTAL_SERVICE_WORKER_NETWORK_EVENTS']='1'
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import n1,json,io,re,mimetypes,urllib.parse as U
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
A=sys.argv[1:]+['']*4;SUF=A[0] or 'm';W=int(A[1] or 390);SOMB=A[2]=='1';CAP=A[3]!='0';H=844 if W<700 else 900
PUB='/home/claude/affut-pub/';OFF=[False];VU=[];OUT='/tmp/n22-'+SUF
def carre(z,x,y):
    im=Image.new('RGB',(256,256),(226,234,214) if (x+y)%2 else (206,222,196));d=ImageDraw.Draw(im);d.line((0,128,256,90),fill=(90,140,190),width=5);d.rectangle((0,0,255,255),outline=(120,140,110));d.text((90,110),f'{z}/{x}/{y}',fill=(40,60,40));o=io.BytesIO();im.save(o,'PNG');return o.getvalue()
def h(r):
    u=r.request.url
    if OFF[0]:VU.append(u);return r.abort('internetdisconnected')
    if u.startswith(n1.B):
        q=U.urlparse(u).path[1:] or 'index.html';f=(PUB if q.startswith('voir/') and os.path.isdir(PUB) else n1.RP)+q
        if not os.path.isfile(f):return r.fulfill(status=404)
        if f.endswith('index.html'):
            t=open(f,encoding='utf-8').read();i=t.rindex('function onSpotClick(');return r.fulfill(body=t[:i]+'window.__x=c=>eval(c);'+t[i:],content_type='text/html')
        return r.fulfill(path=f,content_type='text/javascript' if f.endswith('.js') else mimetypes.guess_type(f)[0] or 'application/json')
    m=re.search(r'opentopomap\.org/(\d+)/(\d+)/(\d+)',u)
    if m:return r.fulfill(body=carre(*map(int,m.groups())),content_type='image/png',headers={'access-control-allow-origin':'*'})
    if 'biodiv-sports' in u:
        import time
        return r.fulfill(body=json.dumps({'type':'FeatureCollection','next':None,'features':[{'type':'Feature','id':77,'geometry':{'type':'Polygon','coordinates':[[[6.2,46.15],[6.24,46.15],[6.24,46.18],[6.2,46.18],[6.2,46.15]]]},'properties':{'name':'Zone de quiétude du test','description':'<p>Accès interdit du 15 décembre au 15 mai.</p>','period':[True]*5+[False]*6+[True],'species_id':None,'info_url':''}}]}),content_type='application/json',headers={'access-control-allow-origin':'*'})
    if 'wms' in u.lower():return r.fulfill(body=n1.CLEAR,content_type='image/png',headers={'access-control-allow-origin':'*'})
    if 'wikimedia.org' in u and 'commons.wiki' not in u:return r.fulfill(body=n1.TILE,content_type='image/png',headers={'access-control-allow-origin':'*'})
    return n1.api(r)
ko=[]
def ok(c,t,x=''):
    print('ok ' if c else 'KO ',t,'' if c else x)
    if not c:ko.append(t)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':W,'height':H},locale='fr-FR',timezone_id='Europe/Paris',color_scheme='dark' if SOMB else 'light',has_touch=W<700,is_mobile=W<700)
    ctx.route('**/*',h)
    ctx.add_init_script("try{if(!localStorage['affut.set.v1']){localStorage.setItem('affut.set.v1',%s);localStorage.setItem('affut.view.v1',%s)}}catch(e){}"%(json.dumps(json.dumps({'qskip':1,'hsAsk':1,'start':'map','v2':1,'v3':1,'v4':1,'ov':['bio'],'int':['bird','mam'],'tap':'fiche'})),json.dumps(json.dumps({'c':[46.17,6.22],'z':12}))))
    pg=ctx.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));shot=lambda n:pg.screenshot(path=f'{OUT}-{n}.png') if CAP else None
    ev=lambda c,a=None:pg.evaluate('([c,a])=>{const f=__x("("+c+")");return typeof f==="function"?f(a):f}',[c,a]);att=pg.wait_for_timeout;txt=lambda q:ev("q=>{const e=document.querySelector(q);return e?e.innerText:''}",q)
    pg.goto(n1.B);att(9000)
    ok(ev("!!navigator.serviceWorker.controller"),'sw.js actif dès la première visite')
    K=ev("(async()=>{const o={};for(const k of await caches.keys())o[k]=(await (await caches.open(k)).keys()).length;return o})()");print(K)
    ok(K.get('affut-tiles-v1',0)>5,'première visite : la carte est gardée',K)
    # un spot ouvert, un spot jamais ouvert, tous deux dans la zone
    S=ev("ALL.filter(s=>s.src==='osm'&&Math.abs(s.lat-46.17)<.12&&Math.abs(s.lng-6.22)<.15).slice(0,2).map(s=>s.id)");print(S)
    ev("id=>{openSpot(id)}",S[0]);att(6500);ok('n’a pas' not in txt('#spot'),'fiche ouverte avec du réseau');nb=txt('#spRow')
    ev("()=>document.querySelector('#spot [data-a=st][data-v=todo]').click()");att(3500);print('message :',txt('#toast'))
    ok('hors ligne' in txt('#toast'),'« À visiter » : fiche gardée',txt('#toast'))
    ev("()=>closeSpot()");att(500)
    OFF[0]=True;ctx.set_offline(True);att(400);ok(ev("!document.querySelector('#offl').hidden"),'pastille « Hors ligne »')
    pg.reload();att(5000);ok(ev("typeof ALL!=='undefined'&&ALL.length>50"),'hors ligne : les spots',ev("typeof ALL!=='undefined'&&ALL.length"));shot('carte')
    ev("()=>{window.T=[];const t=window.toast;const m=new MutationObserver(()=>T.push(document.querySelector('#toast').textContent));m.observe(document.querySelector('#toast'),{childList:true,characterData:true,subtree:true})}")
    for z,c in ((13,[46.17,6.22]),(16,[46.165,6.21]),(12,[46.2,6.25])):
        ev("([z,c])=>{map.setView(c,z)}",[z,c]);att(1500)
        n=ev("()=>{const r=document.querySelector('#map').getBoundingClientRect();return [...document.querySelectorAll('.leaflet-tile-pane .leaflet-layer:first-child img')].filter(i=>i.naturalWidth>1&&i.classList.contains('leaflet-tile-loaded')).length}");ok(n>=4,f'carte visible au zoom {z}',n);shot('z%d'%z)
    ok(not [t for t in ev("T") if 'injoignable' in t],'aucun message « injoignable » en se déplaçant',ev("T"))
    ok(ev("bioLayer.getLayers().length")>0,'zones de quiétude déjà vues toujours là')
    ev("id=>{openSpot(id)}",S[0]);att(3000);shot('fiche1');t=txt('#spRow');ok('réseau, et cette' not in t and len(t)>40,'fiche déjà ouverte : liste des espèces',t[:200])
    for v in ('zones','quiet','sens','inv','wx','agir','book'):
        ev("v=>{spGo(byId.get(selId),v)}",v);att(900);t=txt('#spot .sb');ok('pas encore été gardée' not in t and 'ne répond pas' not in t and 'injoignable' not in t,'fiche déjà ouverte : '+v,t[:200])
    ev("id=>{openSpot(id)}",S[1]);att(3000);shot('fiche2');t=txt('#spRow');ok('obs.' in t,'fiche jamais ouverte : dernière liste du robot',t[:300]);print('  ',t[-160:].replace('\n',' | '))
    ev("()=>spGo(byId.get(selId),'zones')");att(900);t=txt('#zoneBox');print('  zones :',t[:200]);ok('Pas de réseau' in t or 'zone' in t.lower(),'fiche jamais ouverte : zones, message clair',t);shot('zones2')
    ev("()=>spGo(byId.get(selId),null)");att(500)
    # animal en détresse
    ev("()=>document.querySelector('#spot [data-a=aide]').click()");att(600);ok('détresse' in txt('#drawer h2'),'animal en détresse ouvert');shot('aide')
    ok(ev("document.querySelector('#drawer .gbk').getAttribute('aria-label')")=='Retour à la fiche','le bouton dit « Retour à la fiche »')
    ev("()=>document.querySelector('#drawer .gbk').click()");att(500);ok(ev("document.querySelector('#drawer').hidden&&!document.querySelector('#spot').hidden"),'retour : la fiche');shot('retour')
    ev("()=>{closeSpot();openDrawer('aide');document.querySelector('#drawer [data-v=urgence]').click()}");att(400);ev("()=>document.querySelector('#drawer .gbk').click()");att(400);ok('Aide et contacts' in txt('#drawer h2'),'depuis Aide : retour à Aide')
    ev("()=>{closeDrawer();openDrawer('home')}");att(2500);shot('accueil');t=txt('#drawer');ok('Indisponible' not in t,'accueil : espèce du jour',re.sub(r'\s+',' ',t)[:300])
    ev("()=>{closeDrawer();openDrawer('season')}");att(1500);shot('saison');t=txt('#zoneRow');ok('obs.' in t,'saison : espèces du moment',t[:200])
    V=ev("(()=>{const s=ALL.find(x=>x.src!=='osm'&&Math.floor(x.lat)===46&&Math.floor(x.lng)===6&&vrVois(x));return s?[s.id,s.src]:null})()");print('  voisin :',V)
    if V:
        ev("id=>{closeDrawer();openSpot(id)}",V[0]);att(2500);t=txt('#spRow');ok('spot voisin' in t,'balade ou station : liste du spot voisin',t[-200:]);shot('voisin')
    ev("()=>closeDrawer()")
    OFF[0]=False;ctx.set_offline(False);att(3500);ok(ev("document.querySelector('#offl').hidden"),'retour du réseau : pastille partie');shot('retour-reseau')
    ok(not er,'aucune erreur JS',er[:3]);b.close()
print('KO : '+', '.join(ko) if ko else 'TOUT OK');sys.exit(bool(ko))
