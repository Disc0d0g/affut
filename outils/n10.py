exec(open('/home/claude/test/n1.py').read())
bk={'garden':{'goals':['oiseaux'],'ans':{'espace':'moyen'},'done':{},'d':'2026-12-01'},'gpoll':{'a':'non','avis':1}}
O='/home/claude/test/n10-'
with sync_playwright() as p:
    for t,w,dk in [('a',390,0),('b',360,1)]:
        b,ctx,pg,er=setup(p,w,844,dk,book=bk);pg.goto(B+'#v=aide');pg.wait_for_timeout(2500);pg.click('#drawer [data-a=glex]');pg.wait_for_timeout(500);pg.screenshot(path=O+t+'.png')
        pg.click('#drawer .gbk');pg.wait_for_timeout(400);pg.evaluate("document.querySelector('#drawer .db').scrollTop=9999");pg.wait_for_timeout(200);pg.screenshot(path=O+t+'2.png');print(er);b.close()
    mont([O+x+'.png' for x in ('a','a2','b','b2')],O+'A.png')
