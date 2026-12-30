import sys;sys.argv=['x','h','900','0','1','none']
exec(open('/home/claude/test/n18.py').read().split("BL=(sys.argv")[0])
with sync_playwright() as p:
    for w in (700,721,768,820,900,1000,1100):
        b,ctx,pg,er=setup(p,w,700,False,st={'int':['bird','mam','fish']},start='map');pg.goto(B);pg.wait_for_timeout(1800)
        print(w,pg.evaluate("(()=>{const t=document.querySelector('#top');const v=[...document.querySelectorAll('#top .tool,#top button,#top input')].filter(e=>e.offsetWidth);const r=v.map(e=>e.getBoundingClientRect());return [t.scrollWidth>t.clientWidth,Math.max(...r.map(x=>x.right)),Math.round((document.querySelector('#q')||{}).offsetWidth),r.length,t.offsetHeight]})()"));pg.screenshot(path=f'/tmp/hd{w}.png',clip={'x':0,'y':0,'width':w,'height':70});b.close()
from PIL import Image
im=[Image.open(f'/tmp/hd{w}.png') for w in (700,721,768,820,900,1000)];c=Image.new('RGB',(1000,6*75),'white')
for i,m in enumerate(im):c.paste(m,(0,i*75))
c.save('/tmp/hd.png')
