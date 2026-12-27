import json,os,time,urllib.request
from playwright.sync_api import sync_playwright
os.makedirs('out/cap',exist_ok=True);log=[]
def head(u,h={}):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Affut/1.0','Origin':'null',**h}),timeout=40) as r: return str(r.status)+' '+str(r.headers.get('Access-Control-Allow-Origin'))+' '+r.read(400).decode('utf8','replace')
    except Exception as e: return 'ERR '+str(e)
log.append(head('https://data.geopf.fr/geocodage/search?q=Annecy&type=municipality&limit=1'))
log.append(head('https://disc0d0g.github.io/affut/jardin.json'))
log.append(head('https://api.gbif.org/v1/species/2490719'))
for i in range(30):
    t=urllib.request.urlopen('https://disc0d0g.github.io/affut/sw.js?'+str(i),timeout=30).read().decode()
    if 'affut-app-v29' in t: break
    time.sleep(10)
log.append('v29 après '+str(i))
S={'qskip':1,'hsAsk':1,'hs':'a','int':['bird','mam'],'start':'home','pl':'home','ov':['rn','pnr','apb'],'base':'ign','v2':1,'v3':1,'lvls':{'bird':{'k':'int','t':'Œil attentif','s':3,'n':5},'mam':{'k':'int','t':'Œil attentif','s':3,'n':5}},'lvl':{'k':'int','t':'Œil attentif','s':6,'n':10}}
B={'spots':{},'mine':[],'life':{},'home':{'name':'Annecy','lat':45.899,'lng':6.129},'gpoll':{'a':'oui','p':'5','d':'2026-12-27','avis':'2026-12-27'},'garden':{'goals':['oiseaux','herisson','haie'],'ans':{'espace':'moyen','haie':'non','pelouse':'oui','potager':'oui','eau':'non','bati':'oui','chat':'non','poules':'non'},'done':{'b-pesticides':1,'b-lumiere':1},'d':'2026-12-27'}}
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,locale='fr-FR',timezone_id='Europe/Paris',service_workers='block')
    ctx.add_init_script("if(!localStorage.getItem('affut.set.v1')){localStorage.setItem('affut.set.v1',%s);localStorage.setItem('affut.book.v1',%s);localStorage.setItem('affut.view.v1',JSON.stringify({c:[45.80,6.20],z:12}))}"%(json.dumps(json.dumps(S)),json.dumps(json.dumps(B))))
    pg=ctx.new_page();pg.on('pageerror',lambda e:log.append('ERR '+str(e)))
    def cap(n,w=7000):
        pg.wait_for_timeout(w);pg.evaluate("document.querySelector('#toast').classList.remove('on')");pg.wait_for_timeout(300);pg.screenshot(path=f'out/cap/{n}.jpg',type='jpeg',quality=88)
    U='https://disc0d0g.github.io/affut/'
    try:
        pg.goto(U);cap('1-accueil',12000)
        pg.evaluate("document.querySelector('#drawer .db').scrollTop=620");cap('1b-accueil',2500)
        pg.click('.tool[data-tab=jardin]');cap('4-jardin',3000)
        pg.locator('.tool[data-tab=season]').click();cap('5-saison',9000)
        x=pg.locator('#drawer .x').first
        if x.count():x.click()
        cap('2-carte',8000)
        ids=pg.evaluate("[...document.querySelectorAll('.leaflet-marker-icon')].length");log.append('marqueurs '+str(ids))
        pg.goto('about:blank')
    except Exception as e: log.append('EXC '+str(e)[:400])
    try:
        pg.goto(U+'#s=n10605207805@46.3404,6.3730');cap('3-spot',12000);log.append(pg.evaluate("document.querySelector('#spot').innerText")[:800])
        pg.goto('about:blank');pg.goto(U+'#e=2480506');pg.goto('about:blank')
        pg.goto(U+'#e=2495000');cap('6x',6000);log.append(pg.evaluate("document.querySelector('#spot').innerText")[:300])
        pg.goto('about:blank');pg.goto(U+'#e=2490719');cap('6-espece',11000)
        pg.goto('about:blank');pg.goto(U);pg.wait_for_timeout(5000);pg.click('.tool[data-tab=book]');pg.wait_for_timeout(500);pg.locator('#drawer [data-a=quiz]').first.click();cap('7-quiz',5000)
    except Exception as e: log.append('EXC '+str(e)[:400])
    # photos du quiz : toutes chargées ?
    try:
        g=json.loads(urllib.request.urlopen(U+'guide.json?x',timeout=30).read());fs=[q['file'] for q in g['quiz']['q']];miss=[]
        import urllib.parse
        for i in range(0,len(fs),24):
            r=json.loads(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=640&titles='+urllib.parse.quote('|'.join('File:'+f for f in fs[i:i+24])),headers={'User-Agent':'Affut/1.0'}),timeout=60).read())
            for q in r['query']['pages'].values():
                if not q.get('imageinfo') or not q['imageinfo'][0]['extmetadata'].get('LicenseShortName'):miss.append(q['title'])
        log.append(f'quiz {len(fs)} photos, manquantes : {miss}')
    except Exception as e: log.append('EXC quiz '+str(e)[:300])
    b.close()
open('out/log.txt','w').write('\n---\n'.join(log))
