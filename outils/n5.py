exec(open('/home/claude/test/n1.py').read())
O='/home/claude/test/n5-'
bk={'home':{'name':'Crozet','lat':46.28,'lng':6.01},'garden':{'goals':['oiseaux'],'ans':{'t':'moyen'},'done':{},'d':'2026-12-01'},'gpoll':{'a':'non','avis':1}}
defi="document.querySelector('.hdefi')&&document.querySelector('.hdefi').innerText.replace(/\\n+/g,' | ')"
btn="(document.querySelector('[data-a=hdefi]')||{}).textContent||null"
D="JSON.stringify({d:JSON.parse(localStorage['affut.book.v1']).defi,l:JSON.parse(localStorage['affut.book.v1']).defis})"
with sync_playwright() as p:
    # 1. défi : une fois, puis plus de bouton
    b,ctx,pg,er=setup(p,st={'pl':'home'},start='home',book=bk);pg.goto(B);pg.wait_for_timeout(3500)
    print('1 avant',pg.evaluate(defi),'|',pg.evaluate(btn))
    pg.click('[data-a=hdefi]');pg.wait_for_timeout(900);print('2 lancé',pg.evaluate(defi),'|',pg.evaluate(btn))
    pg.click('[data-a=hdefiok]');pg.wait_for_timeout(900);print('3 validé',pg.evaluate(defi),'|',pg.evaluate(btn),pg.evaluate(D));pg.screenshot(path=O+'defi.png')
    pg.reload();pg.wait_for_timeout(3000);print('4 rechargé',pg.evaluate(defi),'|',pg.evaluate(btn),er)
    won=json.loads(pg.evaluate("localStorage['affut.book.v1']"))['defis'][0];b.close()
    # 2. doublons déjà enregistrés cette semaine et la semaine d'avant
    b2=dict(bk,defis=[{'sci':'Turdus merula','name':'Merle noir','d':'2026-12-22'}]+[{'sci':won['sci'],'name':won['name'],'d':'2026-12-29'}]*7)
    b,ctx,pg,er=setup(p,st={'pl':'home'},start='home',book=b2);pg.goto(B);pg.wait_for_timeout(3500);print('5 doublons',pg.evaluate(defi),'|',pg.evaluate(btn),pg.evaluate(D),er);b.close()
    # 3. semaine suivante, même espèce du jour déjà trouvée : autre espèce proposée
    b3=dict(bk,defis=[{'sci':won['sci'],'name':won['name'],'d':'2026-12-24'}])
    b,ctx,pg,er=setup(p,st={'pl':'home'},start='home',book=b3);pg.goto(B);pg.wait_for_timeout(3500);print('6 autre semaine',pg.evaluate(defi),'|',pg.evaluate("document.querySelector('#hEsp h3').textContent"),'|',pg.evaluate(btn));pg.click('[data-a=hdefi]');pg.wait_for_timeout(700);print('   ',pg.evaluate(defi));pg.screenshot(path=O+'defi2.png');b.close()
    # 4. saison : photos
    b,ctx,pg,er=setup(p,book=bk);pg.goto(B+'#s=w483224677@46.2,6.1');pg.wait_for_timeout(2500);pg.keyboard.press('Escape');pg.click('.tool[data-tab=season]');pg.wait_for_timeout(2500);print('saison',pg.evaluate("[document.querySelectorAll('#zoneRow .sph img').length,document.querySelectorAll('#zoneRow .sph').length,(document.querySelector('#zoneRow .phc')||{}).innerText]"),er)
    pg.evaluate("document.querySelector('#drawer').classList.add('full')");pg.wait_for_timeout(200);pg.screenshot(path=O+'saison.png')
    pg.keyboard.press('Escape');pg.wait_for_timeout(300);pg.touchscreen.tap(200,300);pg.wait_for_timeout(900);pg.screenshot(path=O+'popup.png');print('popup',pg.evaluate("(document.querySelector('.leaflet-popup-content')||{}).innerText"),er);b.close()
    # 5. sans réseau vers Commons : silhouettes, pas de crédits
    b,ctx,pg,er=setup(p,book=bk);ctx.route('**/*wikimedia.org/**',lambda r:r.abort());pg.goto(B+'#s=w483224677@46.2,6.1');pg.wait_for_timeout(3500);print('hors ligne',pg.evaluate("[document.querySelectorAll('#spRow .sph img').length,document.querySelectorAll('#spRow .sph svg').length,!!document.querySelector('#spRow .phc')]"),er);b.close()
    mont([O+x+'.png' for x in ('defi','defi2','saison','popup')],O+'A.png')
