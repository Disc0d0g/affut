# Petite fenêtre, formulaires dans l'appli, « Identifier une espèce », espèces sensibles citées pour la région (30/12/2026).
# python3 n18.py <suffixe> <largeur> <sombre> <captures> <blocs : pop,form,ident,region>
import os,sys
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'n12.py')).read();exec(s[:s.index('def s_quiz')])
SEN={'2435240':('Lynx lynx','Lynx boréal','Carnivora','Mammalia'),'2480649':('Gypaetus barbatus','Gypaète barbu','Accipitriformes','Aves'),'2473682':('Lyrurus tetrix','Tétras lyre','Galliformes','Aves'),'2480506':('Aquila chrysaetos','Aigle royal','Accipitriformes','Aves'),'5959092':('Bubo bubo','Grand-duc d’Europe','Strigiformes','Aves'),'2473577':('Tetrao urogallus','Grand Tétras','Galliformes','Aves'),'5219173':('Canis lupus','Loup gris','Carnivora','Mammalia')}
FORM=[];LARGE=[];OFF=[0];VIDE=[0];api12=api
def api(r):
    u=r.request.url;q=U.parse_qs(U.urlparse(u).query);J=lambda o:r.fulfill(body=json.dumps(o),content_type='application/json',headers={'access-control-allow-origin':'*'})
    if 'docs.google.com' in u:
        if OFF[0]:return r.abort()
        FORM.append((u.rsplit('/',2)[-2][:12]+'/'+u.rsplit('/',1)[-1],U.parse_qsl(r.request.post_data or '')));return r.fulfill(body='ok')
    if 'gbif.org' in u:
        m=re.search(r'/species/(\d+)',u)
        if m and m[1] in SEN:x=SEN[m[1]];return J({'canonicalName':x[0],'order':x[2],'class':x[3],'results':[{'vernacularName':x[1],'language':'fra','source':'TAXREF'}]})
        ts=q.get('taxonKey') or []
        if len(ts)>20:return J({'count':0 if VIDE[0] else 99,'facets':[{'counts':[] if VIDE[0] else [{'name':k,'count':9} for k in SEN]}]})
        if ts and ts[0] in SEN:return J({'count':0 if VIDE[0] else 12,'facets':[]})
        if 'coordinateUncertaintyInMeters' in q:
            b=q['coordinateUncertaintyInMeters'][0];LARGE.append(b);g={'212':'o','359':'m'}.get(ts[0] if ts else '','')
            if not g:return J({'count':0,'facets':[]})
            l=[x for x in IDX if x[4]==g];C=[(str(l[2][0]),286),('2473682' if g=='o' else '5219173',7),(str(l[45][0]),6)] if b.endswith(',10000') else [(str(l[3][0]),200)]
            return J({'count':sum(n for k,n in C),'facets':[{'counts':[{'name':k,'count':n} for k,n in C]}]})
    return api12(r)
TX=lambda pg,q,n=900:pg.evaluate("([q,n])=>{const e=document.querySelector(q);return e?e.innerText.replace(/\\s*\\n+\\s*/g,' | ').slice(0,n):'ABSENT'}",[q,n])
SP="location.hash='#s=n10072469888@45.9713,6.3468'"
def s_pop(pg,chk,clk):
    pg.wait_for_timeout(1500);MK=".leaflet-marker-icon:not(.leaflet-zoom-hide)"
    pg.evaluate("location.hash='#s=n14079973412@46.03801,6.20173'");pg.wait_for_timeout(2200);pg.evaluate("document.querySelector('#spot [data-a=close]').click()");pg.wait_for_timeout(700)
    tap=lambda:pg.evaluate("(()=>{const l=[...document.querySelectorAll('.leaflet-marker-icon svg')].map(e=>e.closest('.leaflet-marker-icon')),r=l.map(e=>e.getBoundingClientRect()),i=r.findIndex(b=>b.left>30&&b.right<innerWidth-30&&b.top>90&&b.bottom<innerHeight-110);if(i<0)return 'aucun repère '+l.length+' '+r.slice(0,4).map(b=>[b.left,b.top].map(Math.round)).join(';')+' groupes '+document.querySelectorAll('.bcl').length;l[i].click();return l.length+' repères'})()")
    print(tap());pg.wait_for_timeout(900)
    print('fenêtre',TX(pg,'.mpop'),'| fiche ouverte',pg.evaluate("!document.querySelector('#spot').hidden"));chk('fenetre spot')
    if pg.query_selector('.mpop [data-pop]'):clk('.mpop [data-pop]');pg.wait_for_timeout(900);print('après',TX(pg,'#spot h2'),'fenêtre fermée',not pg.query_selector('.mpop'))
    chk('fiche apres fenetre');pg.evaluate("(document.querySelector('#spot [data-a=close]')||{click(){}}).click()");pg.wait_for_timeout(500)
    for i,v in enumerate(('direct','pop')):
        pg.evaluate("location.hash='#v=profil'");pg.wait_for_timeout(700);clk('#drawer [data-a=pview][data-v=affichage]') if not pg.query_selector('[data-tap]') else None;pg.evaluate("v=>{const i=[...document.querySelectorAll('[data-tap]')].find(x=>x.dataset.tap===v||x.value===v);if(i)i.click();return !!i}",v);pg.wait_for_timeout(300)
        if not i:pg.evaluate("document.querySelector('[data-tap]').scrollIntoView({block:'center'})");chk('reglage fenetre')
        pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(500);tap();pg.wait_for_timeout(900)
        print('réglage',v,'→ S.tap',pg.evaluate("JSON.parse(localStorage['affut.set.v1']).tap"),'fenêtre',bool(pg.query_selector('.mpop')),'fiche',pg.evaluate("!document.querySelector('#spot').hidden"));pg.evaluate("(document.querySelector('.leaflet-popup-close-button')||{click(){}}).click();(document.querySelector('#spot:not([hidden]) [data-a=close]')||{click(){}}).click()");pg.wait_for_timeout(600)
def fill(pg,i,v):pg.evaluate("([i,v])=>{const e=document.querySelector('#f'+i);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",[i,v])
def s_form(pg,chk,clk):
    for k in 'bce':
        pg.evaluate("k=>{const b=document.createElement('button');b.dataset.form='prop';b.dataset.v=k;document.body.append(b);b.click();b.remove()}",k);pg.wait_for_timeout(500);print(k,TX(pg,'#lexBox',600));chk('form '+k)
    clk('#fo [data-f=send]');print('manque',TX(pg,'#fo .fe'),pg.evaluate("document.activeElement.id"));chk('form manque')
    fill(pg,193943452,'Comptage d’essai');fill(pg,382871736,'Annecy');clk('#fo [data-f=send]');pg.wait_for_timeout(700);print('envoi',FORM[-1:],TX(pg,'#lexBox',300));chk('form envoye');clk('#lexBox [data-t=shut]')
    # Mon jardin : conseil
    pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.form='etude';b.dataset.v='';document.body.append(b);b.click();b.remove()})()");pg.wait_for_timeout(600);chk('etude');clk('#fo [data-f=send]');chk('etude manque');print('manque',TX(pg,'#fo .fe'))
    pg.evaluate("document.querySelector('#fo [data-f=ch]').click()");clk('#fo [data-f=mu]');clk('#fo [data-f=mu]',2);fill(pg,452460774,'Annecy 74000');fill(pg,1157645187,'Test');fill(pg,2144095091,'pas-une-adresse');pg.evaluate("document.querySelector('[data-fi=\"327652070\"]').click()");clk('#fo [data-f=send]');print('mail',TX(pg,'#fo .fe'));chk('etude mail')
    fill(pg,2144095091,'essai@exemple.fr');OFF[0]=1;clk('#fo [data-f=send]');pg.wait_for_timeout(900);print('sans réseau',TX(pg,'#lexBox',300),pg.evaluate("(localStorage['affut.envois.v1']||'').length"));chk('etude hors ligne');clk('#lexBox [data-t=shut]')
    OFF[0]=0;pg.evaluate("dispatchEvent(new Event('online'))");pg.wait_for_timeout(2600);print('réseau revenu',FORM[-1:],'reste',pg.evaluate("localStorage['affut.envois.v1']"));chk('reponse partie')
    # signalement
    pg.evaluate(SP);pg.wait_for_timeout(1800);clk('#spot [data-spv=pb]');pg.wait_for_timeout(500);print('problème',TX(pg,'#spot .sb',700));clk('#spot .sb [data-a=pbr]',1);pg.wait_for_timeout(300);chk('probleme')
    print(pg.evaluate("[...document.querySelectorAll('#spot .sb button,#spot .sb input,#spot .sb textarea')].map(e=>(e.id||'')+' '+JSON.stringify(e.dataset)+' '+(e.disabled?'x':'')).join(' ; ')")[:900])
    if pg.query_selector('#pbN'):pg.fill('#pbN','Essai : panneau tombé')
    n=len(FORM);clk('#spot [data-a=pbsend]');pg.wait_for_timeout(900);print('signalement',FORM[n:],TX(pg,'.toast,#toast'));chk('signalement envoye')
def s_ident(pg,chk,clk):
    print('bouton du haut',pg.evaluate("(()=>{const e=document.querySelector('#idTop'),r=e&&e.getBoundingClientRect();return r?[r.width,r.height,r.left].map(Math.round).join('/'):'absent'})()"));chk('accueil');print('accueil',TX(pg,'.srare.idr'))
    pg.evaluate("location.hash='#v=identifier'");pg.wait_for_timeout(900);print(TX(pg,'#drawer',1600));chk('identifier')
    clk('[data-app]');clk('[data-app]',3);print('mes applis',TX(pg,'.apm'));print('liens',pg.evaluate("[...document.querySelectorAll('.apm a')].map(a=>a.href)"));pg.evaluate("document.querySelector('#drawer .db').scrollTop=0;document.querySelector('#drawer').scrollTop=0");chk('identifier mes applis')
    for g in pg.evaluate("[...document.querySelectorAll('[data-idg]')].map(b=>b.dataset.idg)"):
        clk(f'[data-idg={g}]');print(g,'→',TX(pg,'.idc',420));chk('identifier '+g)
    pg.evaluate("document.querySelector('.apl').scrollIntoView()");chk('identifier liste')
    pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(400)
    if W<=720:clk('#qopen')
    pg.focus('#q');pg.wait_for_timeout(300);print('recherche vide',TX(pg,'#qres'));chk('recherche vide');pg.fill('#q','zzzzqq');pg.wait_for_timeout(1200);print('sans résultat',TX(pg,'#qres'));chk('recherche sans resultat')
    clk('#qres [data-ident]');pg.wait_for_timeout(500);print('ouvre',TX(pg,'#drawer h2'))
def s_region(pg,chk,clk):
    pg.evaluate(SP);pg.wait_for_timeout(3800);print('région',TX(pg,'#spReg'));print('tuile',TX(pg,'[data-spv=sens].gtile'));pg.evaluate("document.querySelector('#spReg').scrollIntoView({block:'center'})");chk('spot region')
    print('positions larges demandées',LARGE[:4]);clk('#spReg button');pg.wait_for_timeout(1200);print('page',TX(pg,'#spot .sb',900));chk('page sensibles');clk('#spot .sensl [data-sp]');pg.wait_for_timeout(1200);pg.evaluate("(()=>{const f=document.querySelector('#spot .fiche');if(f)f.scrollIntoView()})()");print('fiche',TX(pg,'#spot .fiche',700));chk('fiche sensible')
    clk('[data-a=spback]');pg.wait_for_timeout(500);clk('#spot .grh [data-spv=sp]');pg.wait_for_timeout(1800);print('liste',TX(pg,'#spBox',300),'…',pg.evaluate("[...document.querySelectorAll('#spBox .sp>li>button')].map(b=>b.innerText.replace(/\\n/g,' ')).slice(-3)"));pg.evaluate("document.querySelector('#spReg').scrollIntoView({block:'end'})");chk('liste region')
    if pg.query_selector('#spot [data-a=radius][data-v="5"]'):
        for v in (5,1):
            clk(f'#spot [data-a=radius][data-v="{v}"]');pg.wait_for_timeout(2600);print('rayon',v,'|',TX(pg,'#spBox',160),'… secteur :',TX(pg,'#spBox .spf',700),'| demandes',LARGE[-2:]);chk(f'liste rayon {v}');pg.evaluate("(()=>{const e=document.querySelector('#spBox .farh');if(e)e.scrollIntoView()})()");chk(f'liste secteur {v}')
        clk('#spot .tabs [data-v=mam]');pg.wait_for_timeout(2500);print('mammifères',TX(pg,'#spBox .spf',500));chk('mammiferes secteur');clk('#spot [data-a=radius][data-v="3"]')
    pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.rd='1234567';document.body.append(b);b.click();b.remove()})()");pg.wait_for_timeout(2500);print('sentier',TX(pg,'#spot',900));chk('sentier')
    for w in ('lynx','gypaete'):
        for v in (0,1):
            VIDE[0]=v;pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(300);pg.evaluate("w=>{const i=document.querySelector('#q');i.focus();i.value=w;i.dispatchEvent(new Event('input',{bubbles:true}))}",w);pg.wait_for_timeout(1300);pg.evaluate("(()=>{const b=document.querySelector('#qres [data-spx]');if(b)b.click()})()");pg.wait_for_timeout(1700);print(w,v,TX(pg,'.spxw',500));chk('espece '+w+str(v))
    pg.evaluate(SP);pg.wait_for_timeout(3000)
WAY=json.dumps({'elements':[{'type':'relation','id':1234567,'tags':{'name':'Tour du plateau des Glières','network':'lwn','route':'hiking'},'members':[{'type':'way','ref':1,'role':'','geometry':[{'lat':45.965+i*.002,'lon':6.34+i*.0015} for i in range(8)]}]}]})
_s18=setup
def setup(*a,**k):
    x=_s18(*a,**k);x[1].route(re.compile('overpass|/api/interpreter'),lambda r:r.fulfill(body=WAY,content_type='application/json',headers={'access-control-allow-origin':'*'}));return x
BL=(sys.argv[5] if len(sys.argv)>5 else 'pop,form,ident,region').split(',');bk={'gprof':{'type':'jardin'}}
with sync_playwright() as p:
    ST={'int':['bird','mam','fish'],'cls':'bird'}
    if 'pop' in BL:run(p,'pop',{},ST,s_pop,'map')
    if 'form' in BL:run(p,'form',{},ST,s_form)
    if 'region' in BL:run(p,'region',{},ST,s_region,'map')
    if 'ident' in BL:run(p,'ident',{},ST,s_ident)
print('FIN',N[0],'captures')
