exec(open('/home/claude/test/n1.py').read())
O='/home/claude/test/n3-'
bk={'spots':{'w483224677':{'st':'vu','fav':True,'sorties':[{'d':'2026-12-20','sp':'Foulque'}]}},'mine':[{'id':'p1','lat':46.2,'lng':6.1,'name':'Mon coin','kind':'Affût','desc':'x'}],'acc':{'inat':'moi'},'life':{'9705453':{'fr':'Mésange charbonnière','sci':'Parus major','d':'2026-05-01','src':'ebird','c':['FR']}},'hide':{'n1':{'d':'2026-12-27','r':'acces','n':'Test'}}}
with sync_playwright() as p:
    for tag,w,h,dk in [('m',390,844,0),('d',390,844,1),('w',1280,860,0)]:
        b,ctx,pg,er=setup(p,w,h,dk,book=bk if tag!='d' else {});pg.goto(B+'#s=w483224677@46.2,6.1');pg.wait_for_timeout(3500)
        print(tag,'fiche',pg.evaluate("[...document.querySelectorAll('#spRow .sph')].map(e=>[e.nextSibling.textContent,!!e.querySelector('img'),e.querySelector('img')&&e.querySelector('img').naturalWidth])")[:4])
        if tag!='w':pg.evaluate("document.querySelector('#spot').classList.add('full')")
        pg.wait_for_timeout(300);pg.screenshot(path=O+tag+'-1.png')
        pg.evaluate("document.querySelector('.phc').open=true;document.querySelector('.phc').scrollIntoView({block:'center'})");pg.wait_for_timeout(200);pg.screenshot(path=O+tag+'-2.png')
        pg.evaluate("document.querySelector('#spot [data-spcard]').click()");pg.wait_for_timeout(900);pg.screenshot(path=O+tag+'-3.png')
        cap=pg.evaluate("(document.querySelector('#spot figcaption small')||{}).textContent");print('crédit fiche',cap)
        pg.keyboard.press('Escape');pg.wait_for_timeout(300)
        z=pg.evaluate("[...document.querySelectorAll('#spot .gtile')].map(e=>e.dataset.spv+':'+e.textContent)");print(z)
        pg.evaluate("[...document.querySelectorAll('#spot .gtile')].find(e=>/zone/.test(e.dataset.spv||'')).click()");pg.wait_for_timeout(700);pg.screenshot(path=O+tag+'-4.png')
        print(pg.inner_text('#zoneBox').replace('\n',' | '),'erreurs',er);b.close()
    for t in 'md':mont([O+f'{t}-{i}.png' for i in (1,2,3,4)],O+t+'.png')
    mont([O+f'w-{i}.png' for i in (1,3)],O+'w.png')
