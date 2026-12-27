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
    if 'affut-app-v30' in t: break
    time.sleep(10)
log.append('v29 après '+str(i))
S={'qskip':1,'hsAsk':1,'hs':'a','int':['bird','mam'],'start':'home','pl':'home','ov':['rn','apb'],'base':'ign','v2':1,'v3':1,'lvls':{'bird':{'k':'int','t':'Œil attentif','s':3,'n':5},'mam':{'k':'int','t':'Œil attentif','s':3,'n':5}},'lvl':{'k':'int','t':'Œil attentif','s':6,'n':10}}
B={'spots':{},'mine':[],'life':{},'home':{'name':'Annecy','lat':45.899,'lng':6.129},'gpoll':{'a':'oui','p':'5','d':'2026-12-27','avis':'2026-12-27'},'garden':{'goals':['oiseaux','herisson','haie'],'ans':{'espace':'moyen','haie':'non','pelouse':'oui','potager':'oui','eau':'non','bati':'oui','chat':'non','poules':'non'},'done':{'b-pesticides':1,'b-lumiere':1},'d':'2026-12-27'}}
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,locale='fr-FR',timezone_id='Europe/Paris',service_workers='block')
    ctx.add_init_script("if(!localStorage.getItem('affut.set.v1')){localStorage.setItem('affut.set.v1',%s);localStorage.setItem('affut.book.v1',%s);localStorage.setItem('affut.view.v1',JSON.stringify({c:[45.815,6.20],z:12}))}"%(json.dumps(json.dumps(S)),json.dumps(json.dumps(B))))
    pg=ctx.new_page();pg.on('pageerror',lambda e:log.append('ERR '+str(e)))
    def cap(n,w=7000):
        pg.wait_for_timeout(w);pg.evaluate("document.querySelector('#toast').classList.remove('on')");pg.wait_for_timeout(300);pg.screenshot(path=f'out/cap/{n}.jpg',type='jpeg',quality=88)
    U='https://disc0d0g.github.io/affut/'
    def g72(r):
        j=json.loads(urllib.request.urlopen(U+'guide.json?y',timeout=30).read());W=['Alcedo atthis','Vulpes vulpes','Milvus milvus','Upupa epops','Capra ibex','Marmota marmota','Podiceps cristatus','Glis glis','Carduelis carduelis','Eliomys quercinus','Phoenicurus ochruros']
        q=[x for x in j['quiz']['q'] if x['sci'] in W]
        for x in q:x['d']=1 if x['sci']=='Alcedo atthis' else 3 if x['d']<3 else x['d']
        for x in q:
            if x['sci']=='Alcedo atthis':x['o'][1:]=["Guêpier d'Europe","Geai des chênes","Mésange bleue"]
        j['quiz']['q']=q;r.fulfill(json=j)
    ctx.route('**/guide.json*',g72)
    try:
        pg.goto(U);cap('1-accueil',12000)
        pg.click('.tool[data-tab=jardin]');cap('4-jardin',3000)
        pg.locator('#drawer [data-a=closeDrawer]').click();cap('2-carte',9000)
        pg.goto(U+'index.html?a#s=w483224677@46.1996,6.0709');cap('3-spot',13000)
        pg.goto(U+'index.html?b#v=quiz');cap('5-quiz',7000)
        pg.goto(U+'index.html?c#v=conseil');cap('6-conseil',4000)
        pg.goto(U+'index.html?d#e=2482532');cap('7-espece',9000);log.append(pg.evaluate("document.querySelector('#spot').innerText")[:200])
    except Exception as e: log.append('EXC '+str(e)[:400])
    b.close()
open('out/log.txt','w').write('\n---\n'.join(log))
