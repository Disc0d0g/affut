exec(open('/home/claude/test/n1.py').read())
UA='Mozilla/5.0 (Linux; Android 15; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36'
with sync_playwright() as p:
    b,ctx,pg,er=setup(p,ua=UA);pg.goto(B+'#v=test');pg.wait_for_timeout(2500);pg.click('[data-t=go]');pg.wait_for_timeout(500)
    for i in range(3):pg.click('[data-t=skip]');pg.wait_for_timeout(200)
    pg.wait_for_timeout(500);print('texte',pg.inner_text('#lexBox .small.mut'));pg.click('[data-t=f][data-v="4"]');pg.click('[data-t=r][data-v="Peut-être"]');pg.fill('#tC','Moins de points sur la carte & plus de photos')
    PO=[];ctx.route('**docs.google.com/**',lambda r:(PO.append((r.request.url,r.request.post_data)),r.fulfill(body='ok')));pg.click('[data-t=send]');pg.wait_for_timeout(700)
    print(PO[0][0]);print(U.parse_qs(PO[0][1]));print('fin',pg.inner_text('#lexBox .gshp').replace('\n',' | '),er)
    pg.click('#lexBox .btn.pri');pg.evaluate("location.hash='#v=aide'");pg.wait_for_timeout(700);pg.click('[data-a=aview][data-v=signaler]');pg.wait_for_timeout(300);print(pg.evaluate("[...document.querySelectorAll('#drawer .net li')].map(l=>[l.querySelector('a').textContent,l.querySelector('a').href,l.querySelector('small').textContent])"))
    pg.screenshot(path='/home/claude/test/n8.png');b.close()
    b,ctx,pg,er=setup(p);pg.goto(B+'#s=w322882445@48.4338,2.7261');pg.wait_for_timeout(3000);pg.evaluate("[...document.querySelectorAll('#spot .gtile')].find(e=>e.dataset.spv==='inv').click()");pg.wait_for_timeout(1200);print('envahissantes',pg.evaluate("document.querySelector('#spot').innerText").replace('\n',' | ')[-700:],er);b.close()
