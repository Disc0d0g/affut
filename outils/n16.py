# Remise à zéro : réglages seuls, tout, annuler, deuxième onglet, statistiques refusées. python3 n16.py <suffixe> <largeur> <sombre>
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'n14.py')).read();exec(src[:src.index('L=[]')])
_s16=setup
def setup(p,*k,**kw):   # les données de départ ne sont semées qu'une fois, sinon elles reviennent après l'effacement
    x=_s16(p,*k,**{**kw,'st':False});ss=dict(kw.get('st') or {});ss.setdefault('v2',1);ss.setdefault('v3',1);ss.setdefault('v4',1);ss.setdefault('qskip',1)
    x[1].add_init_script("if(!localStorage.seme){localStorage.seme=1;localStorage.setItem('affut.set.v1',%s);localStorage.setItem('affut.book.v1',%s)}"%(json.dumps(json.dumps(ss)),json.dumps(json.dumps(kw.get('book') or {}))));return x
KEYS="Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k).length]))"
BOOK="(()=>{const b=JSON.parse(localStorage.getItem('affut.book.v1')||'null');return b&&{home:b.home&&b.home.name,mine:b.mine.length,life:Object.keys(b.life).length,spots:Object.keys(b.spots).length,garden:!!b.garden,trips:(b.trips||[]).length}})()"
SET="JSON.parse(localStorage.getItem('affut.set.v1')||'null')"
def go(pg,clk):
    pg.evaluate("document.querySelector('[data-tab=prof],[data-tab=book],.tool[data-tab=profil]')?.click()");pg.wait_for_timeout(500)
    clk('[data-a=pview][data-v=sauvegarde]')
def etat(pg):return pg.evaluate("({raz:[...document.querySelectorAll('.raz b')].map(b=>b.textContent),p:[...document.querySelectorAll('.raz.ask p')].map(b=>b.textContent),foc:document.activeElement&&(document.activeElement.id||document.activeElement.textContent.slice(0,40)),quiz:!!document.querySelector('#quiz:not([hidden]),.qz,dialog[open]'),toast:document.querySelector('#toast').textContent,h:location.hash,cache:null})")
def s_set(pg,chk,clk):
    print('avant',pg.evaluate(BOOK),pg.evaluate(SET+'&&Object.keys('+SET+').join()'))
    go(pg,clk);pg.evaluate("document.querySelector('.raz').scrollIntoView()");pg.wait_for_timeout(200);chk('sauvegarde')
    clk('[data-a=raz][data-v=set]');chk('confirmer reglages');print(etat(pg));clk('.raz.ask [data-a=raz]');print('annulé',etat(pg)['raz'],etat(pg)['foc'])
    clk('[data-a=raz][data-v=set]');clk('[data-a=razok]');pg.wait_for_timeout(2600);chk('apres reglages');print('après réglages',pg.evaluate(BOOK),pg.evaluate(SET),etat(pg))
def s_all(pg,chk,clk):
    pg.evaluate("(async()=>{const c=await caches.open('affut-tiles-v1');await c.put('/tuile/1',new Response('x'));const d=await caches.open('affut-app-v44');await d.put('/spots/46_6.json',new Response('[]'));await d.put('/guide.json',new Response('{}'))})()");pg.wait_for_timeout(300)
    p2=pg.context.new_page();p2.goto(pg.url.split('#')[0]);p2.wait_for_timeout(2500);p2.evaluate("window.__vieux=1")
    pg.bring_to_front();go(pg,clk);clk('[data-a=raz][data-v=all]');pg.evaluate("document.querySelector('.raz.ask').scrollIntoView()");pg.wait_for_timeout(200);chk('confirmer tout');print(etat(pg));print('clés avant',pg.evaluate(KEYS))
    clk('.raz.ask [data-a=razok]');pg.wait_for_timeout(2800);chk('apres tout');print('clés après',pg.evaluate(KEYS),pg.evaluate(BOOK),etat(pg))
    print('caches',pg.evaluate("(async()=>{const o={};for(const k of await caches.keys())o[k]=(await (await caches.open(k)).keys()).map(r=>new URL(r.url).pathname);return o})()"))
    print('autre onglet rechargé :',p2.evaluate("!window.__vieux"),p2.evaluate(BOOK));p2.close()
if __name__=='__main__':
    U1={'v':1,'spots':{'n10072469888':{'st':'vu','note':'x','sorties':[]},'n1':{'fav':True}},'mine':[{'id':'p-1','lat':46.2,'lng':6.1,'name':'Mon coin','kind':'','desc':''}],'life':{'a':{'fr':'Merle noir','sci':'Turdus merula','d':'2026-12-01'}},'home':{'name':'Annecy','lat':45.9,'lng':6.12},'garden':{'goals':['oiseaux'],'ans':{},'done':{},'d':'2026-12-01'},'trips':[{'id':'t-1','name':'Glières','lat':45.97,'lng':6.33,'d1':'','d2':''}]}
    with sync_playwright() as p:
        run(p,'set',U1,{'pl':'home','noStat':True,'hs':'b','lvl':'expert'},s_set,'map');run(p,'all',U1,{'pl':'home'},s_all,'map')
    print(N[0],'écrans')
