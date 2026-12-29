exec(open('/home/claude/test/n1.py').read())
O='/home/claude/test/n7-'
over="(()=>{const w=innerWidth;return [...document.querySelectorAll('#drawer *,#spot *,#lexBox *,#tst *,#top *')].filter(e=>{const r=e.getBoundingClientRect();if(!r.width||!r.height||r.right<=w+1)return false;for(let p=e.parentElement;p;p=p.parentElement){const o=getComputedStyle(p).overflowX;if(o==='auto'||o==='scroll'||o==='hidden')return false}return true}).slice(0,4).map(e=>e.tagName+'.'+e.className+':'+(e.textContent||'').slice(0,30))})()"
broken="[...document.images].filter(i=>i.complete&&!i.naturalWidth&&i.src).map(i=>i.src).slice(0,3)"
with sync_playwright() as p:
    for tag,w,h,dk in [('p',360,740,0),('m',390,844,1),('w',1280,860,0)]:
        bk={'home':{'name':'Crozet','lat':46.28,'lng':6.01},'garden':{'goals':['oiseaux'],'ans':{'espace':'moyen'},'done':{},'d':'2026-12-01'},'gpoll':{'a':'non','avis':1}}
        b,ctx,pg,er=setup(p,w,h,dk,book=bk,st={'pl':'home'},start='home');pg.goto(B);pg.wait_for_timeout(3000)
        for v in ['accueil','carte','saison','jardin','conseil','aide','profil','quiz']:
            pg.evaluate(f"location.hash='#v={v}'");pg.wait_for_timeout(900 if v!='saison' else 1800)
            o=pg.evaluate(over);t=pg.evaluate("({t:(document.querySelector('#drawer:not([hidden]) h2')||{}).textContent,q:!document.querySelector('#quiz').hidden,br:"+broken+"})")
            print(tag,v,t,o or '');
            if v=='quiz':pg.keyboard.press('Escape')
        pg.evaluate("location.hash='#v=test'");pg.wait_for_timeout(600);print('test',pg.evaluate(over));pg.click('[data-t=go]');pg.wait_for_timeout(500);print('barre',pg.evaluate("(()=>{const p=document.querySelector('#tst p').getBoundingClientRect(),t=document.querySelector('#tst').getBoundingClientRect();return [p.top>=t.top,p.bottom<=t.bottom,Math.round(p.height)]})()"));pg.screenshot(path=O+tag+'-t.png');pg.click('[data-t=stop]')
        pg.evaluate("location.hash='#s=w322882445@48.4338,2.7261'");pg.wait_for_timeout(3000);print('Denecourt',pg.evaluate("[...document.querySelectorAll('#spRow .scd b')].map(e=>e.textContent)"),pg.evaluate(over))
        pg.evaluate("location.hash='#e=9705453'");pg.wait_for_timeout(1500);print('lien espèce',pg.evaluate("(document.querySelector('#spot h2')||document.querySelector('#drawer h2')).textContent"),er);pg.screenshot(path=O+tag+'-e.png')
        b.close()
    # hors du contrôle : premier lancement normal (sans réglage) → accueil + bienvenue
    b,ctx,pg,er=setup(p,st=False);pg.goto(B);pg.wait_for_timeout(3000);print('premier lancement, bienvenue',pg.evaluate("!document.querySelector('#quiz').hidden"),pg.evaluate("document.querySelector('#tst').hidden"),er);b.close()
    # ancien réglage explicite conservé
    b,ctx,pg,er=setup(p,st={'ov':['rn','zps'],'v2':1,'v3':1});pg.goto(B);pg.wait_for_timeout(1500);print('réglage gardé',pg.evaluate("JSON.parse(localStorage['affut.set.v1']).ov"));b.close()
    b,ctx,pg,er=setup(p,st={'ov':['rn','vog'],'v2':1,'v3':1});pg.goto(B);pg.wait_for_timeout(1500);print('ancien défaut migré',pg.evaluate("JSON.parse(localStorage['affut.set.v1']).ov"));b.close()
