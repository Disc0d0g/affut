# Tour complet, suite : quiz, jeu, premier lancement, test de 5 minutes, recherche, formulaires, réglages. python3 n12.py <suffixe> <largeur> <sombre>
import sys
s=open('/home/claude/test/n11.py').read();exec(s[:s.index('TXT={}')].replace("H=2300 if W<700 else 1000","H=844 if W<700 else 1000"))
api0=api
def api(r):
    u=r.request.url
    if 'commons.wikimedia.org' in u:
        q=U.parse_qs(U.urlparse(u).query);ts=(q.get('titles') or [''])[0].split('|')
        return r.fulfill(body=json.dumps({'query':{'pages':{str(i+1):{'title':t,'imageinfo':[{'thumburl':'https://upload.wikimedia.org/x/thumb/a/b/%d.jpg/330px.jpg'%i,'url':'https://upload.wikimedia.org/x/%d.jpg'%i,'descriptionurl':'https://commons.wikimedia.org/wiki/x','extmetadata':{'Artist':{'value':'Quelqu’un'},'LicenseShortName':{'value':'CC BY 4.0'}}}]} for i,t in enumerate(ts)}}}),content_type='application/json',headers={'access-control-allow-origin':'*'})
    if 'wikipedia.org' in u and '|' in U.unquote(u):
        ts=(U.parse_qs(U.urlparse(u).query).get('titles') or [''])[0].split('|')
        return r.fulfill(body=json.dumps({'query':{'pages':{str(i+1):{'title':t,'pageimage':'X%d.jpg'%i,'thumbnail':{'source':'https://upload.wikimedia.org/x/thumb/a/b/%d.jpg/330px.jpg'%i},'extract':t+' est une espèce commune en Europe.'} for i,t in enumerate(ts)}}}),content_type='application/json',headers={'access-control-allow-origin':'*'})
    return api0(r)
AU2=AUD.replace("'.mis','#testBar','.toast'","'#tst','#qres','#pickbar','#here','#legend','#hdrop'")
N=[0];seen={}
def run(p,name,book,st,steps,start='home',hash=''):
    b,ctx,pg,er=setup(p,W,H,DK,book=book,st=st,start=start);pg.goto(B+hash);pg.wait_for_timeout(2800)
    def chk(n,w=400):
        pg.wait_for_timeout(w)
        for x in pg.evaluate(AU2):
            if x not in seen:seen[x]=n;print(n,'→',x)
        N[0]+=1;pg.screenshot(path=f"{OUT}{TAG}-{N[0]:02d}-{re.sub(r'[^a-z0-9]+','_',n.lower())}.png")
    def clk(q,i=0):
        ok=pg.evaluate("([q,i])=>{const e=document.querySelectorAll(q)[i];if(e){e.click();return true}return false}",[q,i])
        if not ok:print('!! absent',name,q)
        pg.wait_for_timeout(350);return ok
    try:steps(pg,chk,clk)
    except Exception as e:print('!!',name,str(e)[:200])
    if er:print(name,'ERREURS',er)
    b.close()
def go(pg,v,w=600):pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(200);pg.evaluate("v=>{location.hash='#v='+v}",v);pg.wait_for_timeout(w)
def s_quiz(pg,chk,clk):
    chk('bienvenue');clk('#quiz [data-q=start]') or clk('#quiz .btn.pri');pg.wait_for_timeout(1500);chk('question');clk('#quiz [data-q=a]');chk('reponse 1');clk('#quiz [data-q=next]');clk('#quiz [data-q=a]',1);chk('reponse 2')
    for i in range(9):
        if not pg.query_selector('#quiz [data-q=next]'):break
        clk('#quiz [data-q=next]')
        if pg.query_selector('#quiz [data-q=a]'):clk('#quiz [data-q=a]',2)
    chk('resultat quiz');clk('#quiz [data-q=game]');pg.wait_for_timeout(2500);chk('jeu');clk('#quiz [data-q=gyes]');chk('jeu reponse');clk('#quiz [data-q=gnext]');clk('#quiz [data-q=gyes]');chk('jeu reponse 2')
    for i in range(12):
        if pg.query_selector('#quiz [data-q=gnext]'):clk('#quiz [data-q=gnext]')
        if pg.query_selector('#quiz [data-q=gyes]'):clk('#quiz [data-q=gyes]')
    chk('jeu fin')
def s_niv(pg,chk,clk):go(pg,'profil');clk('#drawer [data-a=pview][data-v=niveau]');[clk('#drawer .btn',i) for i in (1,)];chk('choisir niveau')
def s_test(pg,chk,clk):
    chk('test accueil');clk('[data-t=go]');chk('test mission');clk('[data-t=skip]');clk('[data-t=skip]');chk('test mission 3');clk('[data-t=skip]');pg.wait_for_timeout(300)
    if pg.query_selector('[data-t=ask]'):clk('[data-t=ask]')
    chk('test questions')
def s_div(pg,chk,clk):
    pg.click('#top button[aria-label*=echerch]');pg.wait_for_timeout(500);pg.fill('#q','hérisson d’europe');pg.wait_for_timeout(900);chk('recherche');print('résultats « hérisson d’europe » :',pg.evaluate("document.querySelectorAll('#qres button').length"),pg.evaluate("document.querySelector('#qres').innerText.slice(0,80)"));pg.keyboard.press('Escape')
def s_carte(pg,chk,clk):
    pg.click('.tool[data-tab=filt]');pg.wait_for_timeout(700);chk('reglages carte');pg.evaluate("document.querySelector('#drawer .db').scrollTop=9999");chk('reglages carte bas')
    pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(300);pg.evaluate("document.querySelectorAll('#drawer .x').forEach(e=>e.click())");pg.evaluate("document.querySelector('#legend').open=true");chk('legende')
def s_ajout(pg,chk,clk):
    go(pg,'profil');clk('#drawer [data-a=pview][data-v=spots]');clk('#drawer .btn.pri');chk('ajout spot carte');pg.mouse.click(W/2,H/3);pg.wait_for_timeout(600);chk('ajout spot formulaire')
def s_lieu(pg,chk,clk):
    pg.click('.hplb');pg.wait_for_timeout(400);[clk('#drawer [data-a=haddtrip]')];chk('ajout sejour')
def s_jard(pg,chk,clk):
    go(pg,'jardin');chk('jardin premier');
    for i in range(12):
        if pg.query_selector('#drawer [data-gpoll]'):clk('#drawer [data-gpoll]');chk('jardin prix');clk('#drawer [data-gprix]')
        elif pg.query_selector('#drawer [data-ggoal][aria-pressed=false]') and not pg.query_selector('#drawer [data-ggoal][aria-pressed=true]'):clk('#drawer [data-ggoal]',0);clk('#drawer [data-ggoal]',3);clk('#drawer [data-ggoal]',5);chk('jardin objectifs');clk('#drawer .btn.pri')
        elif pg.query_selector('#drawer [data-gq]'):chk('jardin question %d'%i);clk('#drawer [data-gq]',1)
        else:break
    chk('jardin plan pret')
with sync_playwright() as p:
    run(p,'quiz',{},{'qskip':0,'hsAsk':0},s_quiz,'map')
    run(p,'niveau',bk,{'pl':'home'},s_niv);run(p,'test',bk,{'pl':'home'},s_test,'home','#v=test');run(p,'recherche',bk,{'pl':'home'},s_div);run(p,'carte',bk,{'pl':'home'},s_carte,'map');run(p,'ajout',bk,{'pl':'home'},s_ajout,'map');run(p,'lieu',bk,{'pl':'home'},s_lieu);run(p,'jardin',{},{'pl':'home'},s_jard)
print(N[0],'écrans')
