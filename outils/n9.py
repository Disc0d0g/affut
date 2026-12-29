exec(open('/home/claude/test/n1.py').read())
import sys
TAG=sys.argv[1] if len(sys.argv)>1 else ''
# textes collés : deux éléments voisins, sur la même ligne, sans espace entre eux ni marge
COL="""(()=>{const out=[];document.querySelectorAll('#drawer b,#drawer small,#drawer strong,#drawer span,#drawer em,#drawer i,#spot b,#spot small,#spot span,#spot em,#lexBox b,#lexBox small,#lexBox span,#quiz b,#quiz small,#quiz span').forEach(e=>{const n=e.nextSibling;if(!n||!e.textContent.trim())return;const last=[...e.textContent].pop();let r2,t;if(n.nodeType===3){t=n.textContent;if(!t||/^[\\s\\u00a0.,;:!?)…'’·]/.test(t))return;const g=document.createRange();g.selectNodeContents(n);r2=g.getClientRects()[0]}else if(n.nodeType===1){t=n.textContent;if(!t.trim()||n.matches('svg,img,button,input'))return;if(/^\\s/.test(t))return;const g=document.createRange();g.selectNodeContents(n);r2=g.getClientRects()[0]}else return;if(/[\\s(«'’]/.test(last))return;const g1=document.createRange();g1.selectNodeContents(e);const q=[...g1.getClientRects()].pop();if(!q||!r2||!r2.width)return;const same=Math.abs((q.top+q.bottom)/2-(r2.top+r2.bottom)/2)<10;if(same&&r2.left-q.right<2.5&&r2.left-q.right>-3)out.push((e.closest('[class]')||e).className+' | '+e.textContent.slice(-25)+'¦'+t.slice(0,25))});return [...new Set(out)].slice(0,12)})()"""
bk={'home':{'name':'Crozet','lat':46.28,'lng':6.01},'garden':{'goals':['oiseaux','abeilles'],'ans':{'espace':'moyen'},'done':{},'d':'2026-12-01'},'gpoll':{'a':'non','avis':1},'spots':{'w483224677':{'st':'vu','fav':True,'sorties':[{'d':'2026-12-20','sp':'Foulque'}]}},'mine':[{'id':'p1','lat':46.2,'lng':6.1,'name':'Mon coin','kind':'Affût','desc':'x'}],'life':{'9705453':{'fr':'Mésange charbonnière','sci':'Parus major','d':'2026-05-01','src':'ebird','c':['FR']}},'hide':{'n1':{'d':'2026-12-27','r':'acces','n':'Test'}}}
with sync_playwright() as p:
    b,ctx,pg,er=setup(p,390,844,0,book=bk,st={'pl':'home'},start='home');pg.goto(B);pg.wait_for_timeout(3000);seen=set()
    def chk(n):
        for x in pg.evaluate(COL):
            if x not in seen:seen.add(x);print(n,'→',x)
    chk('accueil')
    for v in ['carte','saison','jardin','conseil','aide','profil','quiz']:
        pg.evaluate(f"location.hash='#v={v}'");pg.wait_for_timeout(1500 if v=='saison' else 700);chk(v)
        if v=='quiz':pg.keyboard.press('Escape')
    pg.evaluate("location.hash='#v=saison'");pg.wait_for_timeout(1200)
    for k in pg.evaluate("[...document.querySelectorAll('#drawer [data-a=sview]')].map(e=>e.dataset.v)"):
        pg.evaluate("k=>{const e=document.querySelector(`#drawer [data-a=sview][data-v=\"${k}\"]`);if(e)e.click()}",k);pg.wait_for_timeout(900);chk('saison/'+str(k));pg.evaluate("(()=>{const e=document.querySelector('#drawer [data-a=sback]');if(e)e.click()})()");pg.wait_for_timeout(300)
    def J(js,a=None):return pg.evaluate(js,a)
    clk="q=>{const e=document.querySelector(q);if(e){e.click();return true}return false}"
    def jardin():
        J("location.hash='#v=carte'");pg.wait_for_timeout(250);J("location.hash='#v=jardin'");pg.wait_for_timeout(500)
    for k in ['year','plant','plants','lpo','log','etude']:
        jardin();ok=J("k=>{const e=[...document.querySelectorAll('#drawer .gtile,#drawer button')].find(x=>x.dataset.gv===k||x.dataset.gview===k||x.dataset.v===k);if(e)e.click();return !!e}",k);pg.wait_for_timeout(400);chk('jardin/'+k+('' if ok else ' (non ouvert)'))
        if k=='plant':
            n=J("document.querySelectorAll('#drawer [data-gmod]').length")
            for i in range(n):
                J("i=>document.querySelectorAll('#drawer [data-gmod]')[i].click()",i);pg.wait_for_timeout(350);chk('modèle '+str(i));J(clk,'#drawer .gbk');pg.wait_for_timeout(250)
    jardin();J(clk,'#drawer [data-gopen]');pg.wait_for_timeout(400);chk('action');pg.keyboard.press('Escape')
    J("location.hash='#v=aide'");pg.wait_for_timeout(400);print('lexique ouvert',J(clk,'#drawer [data-a=glex]'));pg.wait_for_timeout(500);chk('lexique');pg.screenshot(path='/home/claude/test/n9-lex'+TAG+'.png')
    print([x for x in J("[...document.querySelectorAll('#drawer .lexall li')].map(l=>{const b=l.querySelector('b').getBoundingClientRect(),s=l.querySelector('small').getBoundingClientRect();return Math.round(s.top-b.bottom)})")][:6])
    J(clk,'#drawer [data-lex]');pg.wait_for_timeout(500);chk('mot');pg.keyboard.press('Escape')
    for k in ['carnet','spots','vues','niveau','comptes','affichage','sauvegarde','apropos']:
        J("location.hash='#v=carte'");pg.wait_for_timeout(200);J("location.hash='#v=profil'");pg.wait_for_timeout(350);J(clk,f'#drawer [data-a=pview][data-v={k}]');pg.wait_for_timeout(250);chk('profil/'+k)
    for k in ['urgence','contacts','loi','identifier','signaler']:
        J("location.hash='#v=carte'");pg.wait_for_timeout(200);J("location.hash='#v=aide'");pg.wait_for_timeout(350);J(clk,f'#drawer [data-a=aview][data-v={k}]');pg.wait_for_timeout(250);chk('aide/'+k)
    J("location.hash='#v=aide'");pg.wait_for_timeout(300);J(clk,'#drawer [data-a=aback]');pg.wait_for_timeout(200);J(clk,'#drawer [data-zinfo]');pg.wait_for_timeout(200);chk('zones')
    for k in ['parc','n2k','znf','cons','ch','bio','fish']:J(clk,f'#lexBox [data-zinfo={k}]');pg.wait_for_timeout(120);chk('zones/'+k)
    pg.keyboard.press('Escape')
    pg.evaluate("location.hash='#s=w483224677@46.2,6.1'");pg.wait_for_timeout(2500);chk('spot')
    for k in ['sp','zones','quiet','wx','sens','inv','fish','agir','book','pb']:
        pg.evaluate("k=>{const e=document.querySelector(`#spot [data-spv=\"${k}\"]`);if(e)e.click()}",k);pg.wait_for_timeout(700);chk('spot/'+k);pg.evaluate("(()=>{const e=document.querySelector('#spot [data-a=spback]');if(e)e.click()})()");pg.wait_for_timeout(200)
    pg.evaluate("location.hash='#e=9705453'");pg.wait_for_timeout(1800);chk('espèce')
    print('erreurs',er);b.close()
