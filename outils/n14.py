# Sentiers balisés avec les vrais fichiers rando/ du dépôt. python3 n14.py <suffixe> <largeur> <sombre>
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'n13.py')).read();exec(src[:src.index("if __name__=='__main__'")])
PUB=os.environ.get('AFFUT_PUB','/home/claude/affut-pub')
def rfiles(ctx):
    def h(r):
        f=PUB+'/rando/'+r.request.url.split('/rando/')[1].split('?')[0]
        r.fulfill(path=f,content_type='application/json') if os.path.exists(f) else r.fulfill(status=404,body='')
    ctx.route('**/rando/*',h)
    def g(r):
        f=PUB+'/spots/'+r.request.url.split('/spots/')[1].split('?')[0]
        r.fulfill(path=f,content_type='application/json') if os.path.exists(f) else r.fulfill(status=404,body='')
    ctx.route('**/spots/*',g)
L=[]
for k in ['46_6','46_7','45_6','43_5']:
    if not os.path.exists(PUB+f'/rando/{k}.json'):continue
    R=json.load(open(PUB+f'/rando/{k}.json'));S0={x[0]:x for x in json.load(open(PUB+f'/spots/{k}.json'))}
    i=max(R['s'],key=lambda i:(len(R['s'][i]),any(R['r'][str(d)][5] for d in R['s'][i])));L.append((k,S0[i],[R['r'][str(d)] for d in R['s'][i]]))
def s_vrai(pg,chk,clk):
    for k,s,t in L:
        pg.evaluate("location.hash='#s=%s@%s,%s'"%(s[0],s[2],s[3]));pg.wait_for_timeout(2600)
        e=pg.evaluate("(()=>{const t=document.querySelector('#spR button');return t?[false,t.innerText.replace(/\\n/g,' | ')]:'ABSENT'})()");print(k,s[0],len(t),'attendus, GR',sum(x[5] for x in t),'→',e);chk('fiche '+k)
        if e!='ABSENT' and not e[0]:
            clk('#spR button');pg.wait_for_timeout(500);chk('sentiers '+k);print('   ',pg.evaluate("document.querySelector('#rdBox').innerText.replace(/\\n/g,' | ').slice(0,700)"))
with sync_playwright() as p:run(p,'vrai',bk,{'pl':'home'},s_vrai,'map')
print(N[0],'écrans')
