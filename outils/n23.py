"""Tuiles IGN perdues en route : agrandies, puis redemandées. F=0.5 (part de pannes) W=7500 (attente par zoom) python3 outils/n23.py"""
import os,sys,re,random
ICI=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(ICI,'n22.py'),encoding='utf-8').read()
i=src.index("with sync_playwright() as p:")
exec(src[:i])
FAIL=float(os.environ.get('F','0'));N={'t':0,'f':0}
def h2(r):
    u=r.request.url
    if 'geopf.fr/wmts' in u and not OFF[0]:
        m=[int(re.search(k+r'=(\d+)',u).group(1)) for k in ('TILEMATRIX','TILECOL','TILEROW')];N['t']+=1
        if random.random()<FAIL:N['f']+=1;return r.fulfill(status=429,body='',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body=carre(*m),content_type='image/png',headers={'access-control-allow-origin':'*'})
    return h(r)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},locale='fr-FR',has_touch=True,is_mobile=True);ctx.route('**/*',h2)
    ctx.add_init_script("try{if(!localStorage['affut.set.v1']){localStorage.setItem('affut.set.v1',%s);localStorage.setItem('affut.view.v1',%s)}}catch(e){}"%(json.dumps(json.dumps({'qskip':1,'hsAsk':1,'start':'map','v2':1,'v3':1,'v4':1,'ov':[],'int':['bird','mam']})),json.dumps(json.dumps({'c':[46.17,6.22],'z':8}))))
    pg=ctx.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)))
    ev=lambda c,a=None:pg.evaluate('([c,a])=>{const f=__x("("+c+")");return typeof f==="function"?f(a):f}',[c,a])
    pg.goto(n1.B);pg.wait_for_timeout(6000)
    ev("()=>{setBase('ign')}");pg.wait_for_timeout(1500)
    for z in (9,11,13):
        ev("z=>{map.setView([46.17,6.22],z)}",z);pg.wait_for_timeout(int(os.environ.get('W','1500')))
        print(z,ev("()=>{const l=baseCur,t=Object.values(l._tiles);return {n:t.length,zoom:[...new Set(t.map(x=>x.coords.z))],ok:t.filter(x=>x.el.naturalWidth>1).length,mere:t.filter(x=>x.el._mere).length,encore:t.filter(x=>x.el._mere&&!x.el._vu).length}}"),N)
    print(ev("()=>Object.values(baseCur._tiles).filter(x=>!(x.el.naturalWidth>1)).map(x=>[x.el.src.slice(-70),x.el._mere,x.el.complete,x.el.className,x.el.isConnected])"));pg.wait_for_timeout(16000);print('16 s plus tard',ev("()=>Object.values(baseCur._tiles).filter(x=>!(x.el.naturalWidth>1)||x.el._mere&&!x.el._vu).map(x=>[x.el.src.slice(-70),x.el._mere,x.el.complete,x.el.className])"),N);print(er);b.close()
