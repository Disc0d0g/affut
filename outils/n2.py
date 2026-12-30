exec(open('/home/claude/test/n1.py').read())
O='/home/claude/test/n2-'
with sync_playwright() as p:
    for tag,w,h,dk in [('m',390,844,0),('d',390,844,1),('w',1280,860,0)]:
        b,ctx,pg,er=setup(p,w,h,dk);pg.goto(B);pg.wait_for_timeout(2500)
        print(tag,'ov',pg.evaluate("JSON.parse(localStorage['affut.set.v1']).ov"))
        pg.evaluate("document.querySelector('#legend').open=true");pg.wait_for_timeout(300);pg.screenshot(path=O+tag+'-1.png')
        pg.click('.tool[data-tab=filt]');pg.wait_for_timeout(500);pg.evaluate("document.querySelector('.zgs').scrollIntoView()");pg.wait_for_timeout(200)
        pg.click('[data-ovg=n2k]');pg.wait_for_timeout(200)
        pg.click('.zgr [data-zinfo=n2k]');pg.wait_for_timeout(300);pg.screenshot(path=O+tag+'-3.png')
        pg.click('#lexBox input[data-ov=sic]');pg.wait_for_timeout(200)
        print('partiel',pg.evaluate("(()=>{const e=document.querySelector('[data-ovg=n2k]');return [e.checked,e.indeterminate,document.querySelector('[data-ovs=n2k]').textContent]})()"))
        pg.click('#lexBox [data-zinfo=res]');pg.wait_for_timeout(150);pg.screenshot(path=O+tag+'-4.png')
        pg.click('#lexBox [data-zinfo=znf]');pg.wait_for_timeout(150);pg.screenshot(path=O+tag+'-5.png')
        pg.keyboard.press('Escape');pg.wait_for_timeout(150);pg.screenshot(path=O+tag+'-2.png')
        pg.click('[data-ovg=n2k]');pg.wait_for_timeout(200);a=pg.evaluate("JSON.parse(localStorage['affut.set.v1']).ov");pg.click('[data-ovg=n2k]');pg.wait_for_timeout(200)
        print('partiel puis clic',a[-2:],'puis',pg.evaluate("JSON.parse(localStorage['affut.set.v1']).ov")[-2:],'fermé',pg.evaluate("document.querySelector('#lexBox').innerHTML===''"),'erreurs',er)
        b.close()
    mont([O+f'm-{i}.png' for i in (1,2,3,4,5)],O+'A.png');mont([O+f'd-{i}.png' for i in (1,2,3,5)],O+'B.png');mont([O+f'w-{i}.png' for i in (2,3)],O+'C.png')
