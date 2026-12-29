exec(open('/home/claude/test/n1.py').read())
import sys
O='/home/claude/test/n6-'
UA='Mozilla/5.0 (Linux; Android 15; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36'
bar="(()=>{const e=document.querySelector('#tst');return e.hidden?null:e.innerText.replace(/\\n+/g,' | ')})()"
with sync_playwright() as p:
    # premier lancement par le lien, sans aucun réglage
    b,ctx,pg,er=setup(p,st=False,ua=UA);pg.goto(B+'#v=test');pg.wait_for_timeout(3000);pg.screenshot(path=O+'1.png');print('intro',pg.inner_text('#lexBox .gshp').replace('\n',' | ')[:200],'| quiz caché',pg.evaluate("document.querySelector('#quiz').hidden"))
    pg.click('[data-t=go]');pg.wait_for_timeout(2500);print('barre',pg.evaluate(bar));pg.screenshot(path=O+'2.png')
    print('géométrie',pg.evaluate("(()=>{const r=q=>{const x=document.querySelector(q).getBoundingClientRect();return [Math.round(x.top),Math.round(x.bottom)]};return {tst:r('#tst'),nav:r('.tools'),tiroir:r('#drawer')}})()"))
    pg.click('.tool[data-tab=home]');pg.wait_for_timeout(600);pg.screenshot(path=O+'3.png')
    pg.evaluate("location.hash='#s=w483224677@46.2,6.1'");pg.wait_for_timeout(2600);print('après spot',pg.evaluate(bar));pg.screenshot(path=O+'4.png')
    pg.reload();pg.wait_for_timeout(3000);print('après rechargement',pg.evaluate(bar),'| quiz caché',pg.evaluate("document.querySelector('#quiz').hidden"))
    pg.evaluate("location.hash='#s=w483224677@46.2,6.1'");pg.wait_for_timeout(2600);pg.evaluate("document.querySelector('#spot [data-spcard]').click()");pg.wait_for_timeout(900)
    pg.evaluate("()=>{navigator.share=async()=>{}}");pg.evaluate("document.querySelector('#spot [data-sh^=\"e:\"]').click()");pg.wait_for_timeout(900);print('après partage',pg.evaluate(bar))
    pg.click('.tool[data-tab=jardin]');pg.wait_for_timeout(700);pg.screenshot(path=O+'5.png')
    pg.click('[data-t=skip]');pg.wait_for_timeout(700);pg.screenshot(path=O+'6.png');print('questions',pg.inner_text('#lexBox .gshp').replace('\n',' | '))
    pg.click('[data-t=send]');pg.wait_for_timeout(200);print('incomplet',pg.inner_text('#toast'))
    pg.click('[data-t=f][data-v="4"]');pg.click('[data-t=r][data-v=Oui]');pg.fill('#tC','La carte est un peu chargée.')
    pg.evaluate("()=>{navigator.share=async o=>{window.SH=o.text}}");pg.click('[data-t=send]');pg.wait_for_timeout(500);print('MESSAGE\n'+str(pg.evaluate("window.SH")));pg.screenshot(path=O+'7.png')
    pg.click('#lexBox .btn.pri');pg.wait_for_timeout(300);print('fin barre',pg.evaluate(bar),pg.evaluate("localStorage['affut.test.v1']"),er);b.close()
    # ordinateur, jardin déjà prêt : mission 3 réussie
    bk={'garden':{'goals':['oiseaux'],'ans':{'espace':'moyen'},'done':{},'d':'2026-12-01'},'gpoll':{'a':'non','avis':1}}
    b,ctx,pg,er=setup(p,1280,860,1,book=bk);pg.goto(B+'#v=test');pg.wait_for_timeout(2500);pg.click('[data-t=go]');pg.wait_for_timeout(600);pg.click('[data-t=skip]');pg.click('[data-t=skip]');pg.wait_for_timeout(300);pg.click('.tool[data-tab=jardin]');pg.wait_for_timeout(700);print('barre',pg.evaluate(bar));pg.screenshot(path=O+'w1.png')
    pg.evaluate("document.querySelector(\"[data-gdo]\").click()");pg.wait_for_timeout(2000);print('jardin coché',pg.inner_text('#lexBox .gshp').replace('\n',' | ')[:90]);pg.screenshot(path=O+'w2.png')
    pg.keyboard.press('Escape');pg.wait_for_timeout(200);print('barre',pg.evaluate(bar));pg.click('[data-t=ask]');pg.click('[data-t=f][data-v="5"]');pg.click('[data-t=r][data-v="Non"]');pg.click('[data-t=send]');pg.wait_for_timeout(400);print(pg.evaluate("navigator.clipboard.readText()"),er)
    b.close()
    mont([O+f'{i}.png' for i in (1,2,4,5,6)],O+'A.png');mont([O+f'w{i}.png' for i in (1,2)],O+'B.png')
