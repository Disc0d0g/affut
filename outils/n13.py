# Défi en 10 étapes, défis dans le carnet, sentiers balisés, carte vue de loin. python3 n13.py <suffixe> <largeur> <sombre>
import sys
sys.argv=(sys.argv+['g','390','0'])[:4] if len(sys.argv)<4 else sys.argv
s=open('/home/claude/test/n12.py').read();exec(s[:s.index('def s_quiz')].replace("H=844 if W<700","H=844 if W<700"))
RJ={'r':{'102216':['Sur les traces du renard','','l',7.4,'https://www.lausanne.ch/vuachere',0],'18584999':['Chemin des cols alpins','6','n',684,'https://schweizmobil.ch/fr/suisse-a-pied/itineraire-6',0],'15401749':["Littoral du Léman",'','r',53,'',1]},'s':{'w483224677':[102216,15401749,18584999]}}
def line(la,lo,n=14):return [{'lat':la+i*.0012,'lon':lo+(i%3)*.0016+i*.0006} for i in range(n)]
OLD_api=api
def api(r):
    u=r.request.url
    if 'overpass' in u or 'interpreter' in u:
        q=U.unquote_plus(r.request.post_data or '')
        if 'way(r)' in q:return r.fulfill(body=json.dumps({'elements':[{'type':'way','id':1,'geometry':line(46.2,6.1)},{'type':'way','id':2,'geometry':line(46.215,6.108)}]}),content_type='application/json',headers={'access-control-allow-origin':'*'})
        if 'rel["route"' in q:return r.fulfill(body=json.dumps({'elements':[{'type':'relation','id':102216,'tags':{'name':"Sur les traces du renard",'network':'lwn','website':'https://www.lausanne.ch/vuachere'},'members':[{'type':'way','geometry':line(46.2,6.1)+[None]+line(46.21,6.12)}]},{'type':'relation','id':5,'tags':{'name':'GR 5','ref':'GR 5'},'members':[{'type':'way','geometry':line(46.19,6.09)}]}]}),content_type='application/json',headers={'access-control-allow-origin':'*'})
    return OLD_api(r)
def rfiles(ctx):
    ctx.route('**/rando/index.json*',lambda r:r.fulfill(body=json.dumps({'t':{'46_6':1}}),content_type='application/json'))
    ctx.route('**/rando/46_6.json*',lambda r:r.fulfill(body=json.dumps(RJ),content_type='application/json'))
_setup=setup
def setup(*a,**k):
    x=_setup(*a,**k);rfiles(x[1]);return x
def s_defi(pg,chk,clk):
    chk('defi accueil');print('invitation :',pg.evaluate("(document.querySelector('#hDefi')||{innerText:'ABSENT'}).innerText.replace(/\\n/g,' | ')"))
    clk('[data-a=hdefi]');chk('defi etape 1');noms=[]
    for i in range(10):
        n=pg.evaluate("(document.querySelector('#hDefi .dfs b')||{textContent:'?'}).textContent");noms.append(n)
        if i==1:
            clk('[data-a=hdefialt]');noms.append('alt:'+pg.evaluate("document.querySelector('#hDefi .dfs b').textContent"))
        clk('[data-a=hdefiok]');pg.wait_for_timeout(150)
        if i==3:chk('defi etape 5')
    print('étapes :',noms);chk('defi fini');print('fin :',pg.evaluate("document.querySelector('#hDefi').innerText.replace(/\\n/g,' | ')"))
    clk('[data-a=hdefis]');pg.wait_for_timeout(900);chk('carnet defis');print('carnet :',pg.evaluate("document.querySelector('#dfList').innerText.replace(/\\n/g,' | ').slice(0,300)"))
    print('stock',pg.evaluate("JSON.stringify(JSON.parse(localStorage['affut.book.v1']).defis.slice(0,2))"),pg.evaluate("Object.keys(JSON.parse(localStorage['affut.book.v1']).life||{}).length"))
    clk('#dfList [data-spx]');pg.wait_for_timeout(1500);chk('defi vers fiche')
def s_rando(pg,chk,clk):
    pg.evaluate("location.hash='#s=w483224677@46.2,6.1'");pg.wait_for_timeout(2500);print('tuile :',pg.evaluate("[document.querySelector('#spR button').hidden,document.querySelector('#spR button').innerText]"));chk('fiche spot tuile')
    clk('#spR button');chk('sentiers');print(pg.evaluate("document.querySelector('#rdBox').innerText.replace(/\\n/g,' | ')"));clk('[data-a=rdgo]');pg.wait_for_timeout(1200);chk('trace')
def s_couche(pg,chk,clk):
    pg.click('.tool[data-tab=filt]') if W<700 else clk('.tool[data-tab=filt]');pg.wait_for_timeout(500);clk('#drawer input[data-ov=rando]');chk('reglage sentiers');print('ov',pg.evaluate("JSON.parse(localStorage['affut.set.v1']).ov"))
    pg.evaluate("location.hash='#s=w483224677@46.2,6.1'");pg.wait_for_timeout(1500);pg.evaluate("(document.querySelector('#spot [data-a=close]')||{click(){}}).click()")
    if pg.query_selector('.leaflet-control-zoom-in'):
        for i in range(2):clk('.leaflet-control-zoom-in');pg.wait_for_timeout(400)
    pg.wait_for_timeout(1500);pg.evaluate("document.querySelector('#legend').open=true");chk('couche sentiers');print('lignes',pg.evaluate("document.querySelectorAll('#map path[stroke=\"#a3154f\"]').length"))
def s_loin(pg,chk,clk):
    for z in range(5):
        r=pg.evaluate("[document.querySelectorAll('.bcl').length,document.querySelectorAll('.om').length,document.querySelector('#map').className.match(/far|lbl/g),document.querySelectorAll('#map path.leaflet-interactive').length]");print('vue',z,r);chk('carte dezoom %d'%z)
        clk('.leaflet-control-zoom-out');pg.wait_for_timeout(700)
    t=pg.evaluate("(()=>{for(const e of document.querySelectorAll('.leaflet-marker-icon.bcl')){const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;if(+e.textContent>3&&document.elementFromPoint(x,y)===e)return [x,y,e.textContent]}})()");print('groupe',t)
    if t:pg.mouse.click(t[0],t[1]);pg.wait_for_timeout(1500);chk('apres clic groupe');print('après',pg.evaluate("[document.querySelectorAll('.leaflet-marker-icon.bcl').length,document.querySelectorAll('#map path.leaflet-interactive').length]"))
if __name__=='__main__':
    bk2={k:v for k,v in bk.items()};bk2['life']={}
    with sync_playwright() as p:
        run(p,'defi',bk2,{'pl':'home'},s_defi);run(p,'defi c',bk2,{'pl':'home','hs':'c'},lambda pg,chk,clk:(chk('accueil c sans defi'),clk('[data-a=hsub][data-v=esp]'),pg.wait_for_timeout(1500),chk('defi accueil c')))
        run(p,'rando',bk,{'pl':'home'},s_rando,'map');run(p,'couche',bk,{'pl':'home'},s_couche,'map');run(p,'loin',bk,{'pl':'home'},s_loin,'map')
    print(N[0],'écrans')
