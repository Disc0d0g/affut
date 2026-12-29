exec(open('/home/claude/test/n1.py').read())
O='/home/claude/test/n4-'
bk={'spots':{'w483224677':{'st':'vu','fav':True,'sorties':[{'d':'2026-12-20','sp':'Foulque'},{'d':'2026-12-22','sp':'Cygne'}]}},'mine':[{'id':'p1','lat':46.2,'lng':6.1,'name':'Mon coin','kind':'Affût','desc':'x'}],'acc':{'inat':'moi'},'life':{'9705453':{'fr':'Mésange charbonnière','sci':'Parus major','d':'2026-05-01','src':'ebird','c':['FR']}},'hide':{'n1':{'d':'2026-12-27','r':'acces','n':'Test'}}}
with sync_playwright() as p:
    for tag,w,h,dk,B0 in [('m',390,844,0,bk),('v',390,844,0,{}),('d',390,844,1,bk),('w',1280,860,0,bk)]:
        b,ctx,pg,er=setup(p,w,h,dk,book=B0);pg.goto(B);pg.wait_for_timeout(2500)
        pg.click('.tool[data-tab=book]');pg.wait_for_timeout(400)
        if w<700:pg.evaluate("document.querySelector('#drawer').classList.add('full')")
        pg.wait_for_timeout(200);pg.screenshot(path=O+tag+'-0.png')
        for i,k in enumerate(['carnet','spots','vues','niveau','comptes','affichage','sauvegarde','apropos']):
            pg.click(f'#drawer [data-a=pview][data-v={k}]');pg.wait_for_timeout(250);pg.screenshot(path=O+f'{tag}-{i+1}.png')
            if tag=='v' or tag=='m':print(k,'|',pg.inner_text('#drawer .db').replace('\n',' | ')[:260])
            if k=='carnet' and tag=='m':
                for s in ['todo','fav','vu']:pg.click(f'[data-a=pseg][data-v={s}]');pg.wait_for_timeout(80);print('   ',s,pg.inner_text('#drawer .db').replace('\n',' | ')[:200])
            if i%2:pg.keyboard.press('Escape')
            else:pg.click('#drawer [data-a=pback]')
            pg.wait_for_timeout(120)
        if w<700:pg.click('#aideTop')
        else:pg.click('.tool[data-tab=aide]')
        pg.wait_for_timeout(400)
        if w<700:pg.evaluate("document.querySelector('#drawer').classList.add('full')")
        pg.screenshot(path=O+tag+'-a0.png')
        for k in ['urgence','contacts','loi','identifier','signaler']:
            pg.click(f'#drawer [data-a=aview][data-v={k}]');pg.wait_for_timeout(200);pg.screenshot(path=O+f'{tag}-a{k[0]}.png');pg.click('#drawer [data-a=aback]');pg.wait_for_timeout(100)
        pg.click('#drawer [data-zinfo=res]');pg.wait_for_timeout(150);print('zones',pg.inner_text('#lexT'));pg.keyboard.press('Escape');pg.click('#drawer [data-a=glex]');pg.wait_for_timeout(400);print('lexique',pg.inner_text('#drawer h2'))
        print(tag,'erreurs',er);b.close()
    mont([O+f'm-{i}.png' for i in (0,1,2,3,4)],O+'A.png');mont([O+f'm-{i}.png' for i in (5,6,7,8,'a0')],O+'B.png');mont([O+f'm-a{i}.png' for i in 'uclis'],O+'C.png');mont([O+f'v-{i}.png' for i in (0,1,3)]+[O+'d-0.png',O+'d-a0.png'],O+'D.png');mont([O+f'w-{i}.png' for i in (0,'a0')],O+'E.png')
