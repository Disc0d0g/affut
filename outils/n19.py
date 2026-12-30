# Retours du 30/12/2026 au soir : avis de testeur, signalements partout, spot manquant, zones suisses, BirdNET Live, liens directs.
# python3 n19.py <suffixe> <largeur> <sombre> <captures> <blocs : avis,pb,prop,ch,applis>
import os,sys
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'n18.py')).read();exec(s[:s.index('def s_pop')])
exec(re.search(r"^WAY=.*$",open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"n18.py")).read(),re.M)[0])
CH=[('ch.bafu.bundesinventare-jagdbanngebiete','Districts francs fédéraux','Aletschwald'),('ch.bafu.bundesinventare-vogelreservate',"Réserves d'oiseaux d'eau et de migrateurs",'Les Grangettes'),('ch.bafu.bundesinventare-flachmoore','Bas-marais','Noville'),('ch.bafu.bundesinventare-auen','Zones alluviales','Vieux Rhône'),('ch.bafu.bundesinventare-amphibien','Sites de reproduction de batraciens','VD21'),('ch.bafu.schutzgebiete-smaragd','Réseau Emeraude','Les Grangettes'),('ch.bafu.schutzgebiete-ramsar','Ramsar','Les Grangettes'),('ch.bafu.wrz-wildruhezonen_portal','Zones de tranquillité','Col')]
api18=api
def api(r):
    if 'geo.admin.ch' in r.request.url and 'identify' in r.request.url:return r.fulfill(body=json.dumps({'results':[{'layerBodId':a,'featureId':i,'layerName':b,'attributes':{'label':c}} for i,(a,b,c) in enumerate(CH)]}),content_type='application/json',headers={'access-control-allow-origin':'*'})
    return api18(r)
_s19=setup
def setup(*a,**k):
    x=_s19(*a,**k);x[1].route(re.compile('overpass|/api/interpreter'),lambda r:r.fulfill(body=WAY,content_type='application/json',headers={'access-control-allow-origin':'*'}));return x
def put(pg,ds):pg.evaluate("ds=>{const b=document.createElement('button');Object.assign(b.dataset,ds);document.body.append(b);b.click();b.remove()}",ds);pg.wait_for_timeout(600)
def fill(pg,i,v):pg.evaluate("([i,v])=>{const e=document.querySelector('#f'+i);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",[i,v])
PR=lambda pg,q:pg.evaluate("q=>[...document.querySelectorAll(q)].map(b=>b.textContent)",q)
def s_avis(pg,chk,clk):
    pg.evaluate("location.hash='#v=jardin'");pg.wait_for_timeout(1500);print('bouton',TX(pg,'#drawer .gavis,#drawer .avis'));clk('#drawer [data-form=avis]');pg.wait_for_timeout(700);print('avis',TX(pg,'#lexBox',300));print('déjà coché',PR(pg,'#fo [aria-pressed=true]'));chk('avis')
    clk('#fo [data-f=send]');print('manque',TX(pg,'#fo .fe'));chk('avis manque');clk('#fo [data-id="769007589"][data-v="4"]');clk('#fo [data-id="1614167257"]',1)
    if not pg.query_selector('#fo [data-id="1581363403"][aria-pressed=true]'):clk('#fo [data-id="1581363403"]',1)
    pg.evaluate("document.querySelector('#fo [data-id=\"1359984306\"]').scrollIntoView({block:'center'})");chk('avis bas');fill(pg,68322874,'Essai');n=len(FORM);clk('#fo [data-f=send]');pg.wait_for_timeout(800);print('envoyé',FORM[n:],TX(pg,'#lexBox',200));chk('avis envoye')
def pbloc(pg,chk,clk,h,nom,hide):
    pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(300);pg.evaluate("h=>{location.hash=h}",h);pg.wait_for_timeout(2600);print(nom,'→',TX(pg,'#spot .sppb'));clk('#spot .sppb [data-form=pb]');pg.wait_for_timeout(500);print('  feuille',TX(pg,'#lexBox',700));chk('pb '+nom)
    clk('#fo [data-f=ch]',1);fill(pg,1808115749,'Essai')
    if hide:pg.evaluate("document.querySelector('[data-fi=hide]').click()")
    n=len(FORM);clk('#fo [data-f=send]');pg.wait_for_timeout(900);print('  envoyé',FORM[n:]);print('  retour',TX(pg,'#lexBox',300),'| masqués',pg.evaluate("Object.keys(JSON.parse(localStorage['affut.book.v1']).hide||{})"));chk('pb envoye '+nom)
    if hide:clk('#lexBox [data-f=unhide]');pg.wait_for_timeout(900);print('  remis',pg.evaluate("Object.keys(JSON.parse(localStorage['affut.book.v1']).hide||{})"),TX(pg,'#spot h2'))
    else:clk('#lexBox [data-t=shut]')
def s_pb(pg,chk,clk):
    tr=json.load(open('/home/claude/affut/guide.json'))['trails'][0];st=json.load(open('/home/claude/affut/agenda.json'))['stations'][0]
    pbloc(pg,chk,clk,'#s='+tr['id'],'balade',True);pbloc(pg,chk,clk,'#s='+st['id'],'station',False);pbloc(pg,chk,clk,'#s=n10072469888@45.9713,6.3468','panneau',True)
    put(pg,{'rd':'1234567'});pg.wait_for_timeout(2500);pg.evaluate("document.querySelector('#spot .sppb').scrollIntoView()");print('sentier',TX(pg,'#spot .sppb'));clk('#spot .sppb [data-form=pb]');pg.wait_for_timeout(400);print('  feuille',TX(pg,'#lexBox',500));chk('pb sentier');clk('#fo [data-f=ch]');n=len(FORM);clk('#fo [data-f=send]');pg.wait_for_timeout(700);print('  envoyé',FORM[n:]);clk('#lexBox [data-t=shut]')
    pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(500);pg.evaluate("location.hash='#s=n10072469888@45.9713,6.3468'");pg.wait_for_timeout(2500);clk('#spot .sppb [data-form=pb]');pg.wait_for_timeout(300);clk('#fo [data-f=hide]');pg.wait_for_timeout(500);print('masquer seul',TX(pg,'#lexBox',300),len(FORM));chk('pb masquer seul');clk('#lexBox [data-f=unhide]');pg.wait_for_timeout(700);print('remis',TX(pg,'#spot h2'))
def s_prop(pg,chk,clk):
    pg.evaluate("location.hash='#v=accueil'");pg.wait_for_timeout(1500);print('accueil',TX(pg,'.hprop'))
    pg.evaluate("location.hash='#v=aide'");pg.wait_for_timeout(700);print('aide',PR(pg,'#drawer .gtile b'));chk('aide proposer')
    pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(400);clk('#hdrop') if 0 else None
    pg.evaluate("(document.querySelector('.tool[data-tab=filt]')||{click(){}}).click()");pg.wait_for_timeout(600);chk('carte proposer');clk('#drawer [data-form=prop]');pg.wait_for_timeout(500);print('feuille',TX(pg,'#lexBox',800));chk('prop observatoire')
    clk('#fo [data-f=send]');print('manque',TX(pg,'#fo .fe'));chk('prop manque');fill(pg,193943452,'Observatoire d’essai');clk('#fo [data-f=place]');pg.wait_for_timeout(700);print('barre',TX(pg,'#pickbar'),'| feuille fermée',not pg.query_selector('#fo'));chk('prop pose')
    b=pg.query_selector('#map').bounding_box();pg.mouse.click(b['x']+b['width']*.55,b['y']+b['height']*.45);pg.wait_for_timeout(900);print('placé',TX(pg,'.fpos'),'nom gardé',pg.evaluate("document.querySelector('#f193943452').value"));chk('prop place')
    clk('#fo [data-f=place]');pg.wait_for_timeout(400);clk('#pickbar [data-a=cancelPick]');pg.wait_for_timeout(500);print('annulé, toujours là',TX(pg,'.fpos'))
    fill(pg,1452890482,'Accès libre');n=len(FORM);clk('#fo [data-f=send]');pg.wait_for_timeout(800);print('envoyé',FORM[n:],TX(pg,'#lexBox',200));clk('#lexBox [data-t=shut]')
    put(pg,{'form':'prop','v':'t'});
    for k in 'tnbceb':clk(f'#fo [data-f=ty][data-v={k}]');print(k,TX(pg,'#lexBox p'),PR(pg,'#fo legend,#fo .tq>label'));chk('prop '+k)
    fill(pg,193943452,'Balade');fill(pg,382871736,'Annecy');n=len(FORM);clk('#fo [data-f=send]');pg.wait_for_timeout(700);print('balade',FORM[n:]);clk('#lexBox [data-t=shut]')
    pg.evaluate("location.hash='#s=p1'");pg.wait_for_timeout(1500);print('perso',TX(pg,'#spot h2'),TX(pg,'#spot .sppb'));clk('#spot .sppb [data-form=prop]');pg.wait_for_timeout(500);print('prérempli',TX(pg,'.fpos'),pg.evaluate("document.querySelector('#f193943452').value"))
def s_ch(pg,chk,clk):
    pg.evaluate("location.hash='#s=n10072469888@45.9713,6.3468'");pg.wait_for_timeout(2500);clk('#spot [data-spv=zones]');pg.wait_for_timeout(1500);print('zones',PR(pg,'#zoneBox .zh b'));pg.evaluate("[...document.querySelectorAll('#zoneBox .zh')].find(e=>/franc/.test(e.textContent)).scrollIntoView()");chk('zones suisses')
    for k in ('ch:jbg','ch:mar','ch:alv','ch:bat','ch:smg','ch','res'):
        put(pg,{'zinfo':k});print(k,'→',TX(pg,'#lexBox .gshp',420));chk('zinfo '+k.replace(':','_'));clk('#lexBox .x')
    pg.evaluate("location.hash='#s=n10072469888@45.9713,6.3468'");pg.wait_for_timeout(1500);pg.evaluate("[...document.querySelectorAll('#spot button')].find(b=>b.textContent.trim()==='×').click()");pg.wait_for_timeout(700);b=pg.query_selector('#map').bounding_box();pg.mouse.click(b['x']+b['width']*.35,b['y']+b['height']*.6);pg.wait_for_timeout(2200);print('légende et bulle',pg.evaluate("['#legend','.leaflet-popup'].map(q=>{const r=document.querySelector(q)?.getBoundingClientRect();return r&&[r.left,r.right,r.top,r.bottom].map(Math.round)})"));print('carte',PR(pg,'.leaflet-popup .zh b'));chk('zones carte')
def s_applis(pg,chk,clk):
    pg.evaluate("location.hash='#v=identifier'");pg.wait_for_timeout(900)
    for i in range(7):clk('#drawer [data-app]',i);pg.wait_for_timeout(120)
    print('hint',TX(pg,'#drawer .apm + .hint'));print(pg.evaluate("[...document.querySelectorAll('.apm a')].map(a=>a.textContent+' '+a.getAttribute('href')+' '+(a.target||'-')).join('\\n')"));chk('applis')
BL=(sys.argv[5] if len(sys.argv)>5 else 'avis,pb,prop,ch,applis').split(',')
bk={'garden':{'goals':['oiseaux','herisson'],'ans':{'espace':'moyen'}},'gpoll':{'a':'oui','p':'5','d':'2026-12-20'},'mine':[{'id':'p1','lat':46.2,'lng':6.1,'name':'Mon coin','kind':'Affût','desc':'x'}],'acc':{'inat':'bastien-z'}}
with sync_playwright() as p:
    ST={'int':['bird','mam','fish'],'cls':'bird'}
    if 'avis' in BL:run(p,'avis',bk,ST,s_avis)
    if 'pb' in BL:run(p,'pb',{},ST,s_pb,'map')
    if 'prop' in BL:run(p,'prop',bk,ST,s_prop,'map')
    if 'ch' in BL:run(p,'ch',{},ST,s_ch,'map')
    if 'applis' in BL:
        for ua in ('Mozilla/5.0 (Linux; Android 15; Pixel 8) AppleWebKit/537.36 Chrome/140.0 Mobile Safari/537.36','Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile/15E148 Safari/604.1'):
            _r=setup;setup=(lambda f,u:lambda *a,**k:f(*a,**{**k,'ua':u}))(_r,ua);run(p,'applis '+ua[13:20],bk,ST,s_applis);setup=_r
print('FIN',N[0],'captures')
