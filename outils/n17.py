# Nouveaux groupes d'espèces (30/12/2026), hors saison, espèces sensibles, champignons, qualité de l'eau. python3 n17.py <suffixe> <largeur> <sombre> <captures> <blocs>
import os,sys
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'n12.py')).read();exec(s[:s.index('def s_quiz')])
NF=next((f for f in (RP+'index-nature.json','/home/claude/affut-pub/index-nature.json','/tmp/mock-nature.json') if os.path.exists(f)));NAT=json.load(open(NF,encoding='utf-8'));print('index',NF,len(NAT['s']))
NK={str(x[0]):x for x in NAT['s']}
PF=next((f for f in (RP+'photos-nature.json','/home/claude/affut-pub/photos-nature.json') if os.path.exists(f)),None);PN=json.load(open(PF,encoding='utf-8')) if PF else {'b':'','w':330,'s':{}}
SAI={'131':(3,4,5,6),'11592253':(4,5,6,7,8),'797':(5,6,7,8),'789':(5,6,7,8,9),'6':tuple(range(1,13)),'186':(9,10,11)}
LET={'131':'a','11592253':'r','797':'l','789':'d','6':'v','186':'f'};GB=[];PAN=[0];api12=api
HB=json.load(open('/home/claude/test/hubeau.json')) if os.path.exists('/home/claude/test/hubeau.json') else None
def st1(i,n,c,la,lo):return {'code_station':'0600'+str(i),'libelle_station':n+' A '+c.upper()+' 1','nom_cours_eau':n,'libelle_commune':c,'latitude':la,'longitude':lo}
STS=[st1(1,'le Fier','Annecy',45.92,6.14),st1(2,'le Borne','Entremont',45.955,6.39),st1(3,'la Fillière','Fillière',45.985,6.30)]
def ana():
    o=[]
    for i,(sid,fac) in enumerate((('06001',1),('06002',2.6),('06003',.3))):
        for k in range(3 if i==2 else 12):
            d='202%d-%02d-14'%(4+k//6,1+(k*2)%12)
            for p,v in ((1311,10.5-fac),(1340,4*fac),(1433,.06*fac*(k%3+1)),(1335,.04*fac),(1301,6+k)):o.append({'code_station':sid,'libelle_station':'x','date_prelevement':d,'code_parametre':str(p),'resultat':v,'code_support':'3','libelle_qualification':'Correcte'})
    return o
def api(r):
    u=r.request.url;q=U.parse_qs(U.urlparse(u).query);J=lambda o:r.fulfill(body=json.dumps(o),content_type='application/json',headers={'access-control-allow-origin':'*'})
    if 'hubeau' in u and 'qualite_rivieres' in u:
        if PAN[0]:return r.fulfill(status=504,body='x')
        k=(q.get('code_station') or [None])[0]
        if 'station_pc' in u:return J({'count':3,'data':[x for x in STS if not k or x['code_station']==k]})
        return J({'count':1,'data':[x for x in ana() if not k or x['code_station']==k]})
    if 'gbif.org' in u:
        m=re.search(r'/species/(\d+)',u)
        if m and m[1] in NK:
            x=NK[m[1]];GB.append('NOM '+x[2]);return J({'canonicalName':x[2],'order':x[6],'class':{'a':'Amphibia','r':'Squamata','l':'Insecta','d':'Insecta'}.get(x[4],''),'kingdom':{'v':'Plantae','f':'Fungi'}.get(x[4],'Animalia'),'results':[{'vernacularName':x[1],'language':'fra','source':'TAXREF'}]})
        if 'coordinateUncertaintyInMeters' in q:return J({'count':0,'facets':[],'results':[]})
        ts=q.get('taxonKey') or [];t=ts[0] if ts else ''
        if t in LET and 'facet' in q:
            GB.append(u.split('?')[1][:150]);mo=[int(x) for x in q.get('month',[])];sa=SAI[t];inS=not mo or any(x in sa for x in mo)
            if q['facet'][0]=='month':return J({'count':900,'facets':[{'counts':[{'name':str(i),'count':(300 if i in sa else 4)} for i in range(1,13)]}]})
            l=[x for x in NAT['s'] if x[4]==LET[t]];l=sorted(l,key=lambda x:-x[5])[:45] if inS else l[:2]
            return J({'count':sum(300-i*6 for i in range(len(l))),'facets':[{'counts':[{'name':str(x[0]),'count':300-i*6} for i,x in enumerate(l)]}],'results':[]})
    return api12(r)
_s17=setup
def setup(*a,**k):
    x=_s17(*a,**k)
    x[1].route('**/index-nature.json*',lambda r:r.fulfill(path=NF,content_type='application/json'))
    x[1].route('**/photos-nature.json*',lambda r:r.fulfill(body=json.dumps(PN),content_type='application/json'))
    return x
TX=lambda pg,q,n=900:pg.evaluate("([q,n])=>{const e=document.querySelector(q);return e?e.innerText.replace(/\\s*\\n+\\s*/g,' | ').slice(0,n):'ABSENT'}",[q,n])
SP="location.hash='#s=n10072469888@45.9713,6.3468'"
def s_int(pg,chk,clk):   # choix des groupes dans le profil
    pg.evaluate("location.hash='#v=profil'");pg.wait_for_timeout(900)
    print('puces',pg.evaluate("[...document.querySelectorAll('[data-int]')].map(b=>b.dataset.int+':'+b.getAttribute('aria-pressed')).join(' ')"))
    pg.evaluate("document.querySelectorAll('#drawer details').forEach(d=>{if(d.querySelector('[data-int]'))d.open=true})");chk('choix profil')
    clk('[data-int=amph]');print('toast',TX(pg,'.toast,#toast,#tst'));clk('[data-int=lepi]');clk('[data-int=plant]');clk('[data-int=fungi]');chk('choix profil 4')
    for g in 'bird mam fish amph lepi plant fungi'.split():clk(f'[data-int={g}]')
    print('dernier',TX(pg,'.toast,#toast,#tst'),pg.evaluate("JSON.parse(localStorage['affut.set.v1']).int"))
def s_spot(pg,chk,clk):
    pg.evaluate(SP);pg.wait_for_timeout(4200);chk('spot tous groupes');print('rangée',TX(pg,'#spot .grs',1500));print('note',TX(pg,'.offn'))
    print('tuiles',TX(pg,'#spot .tls,#spot .tiles,#spot .sb',400))
    clk('#spot [data-a=spall],#spot [data-spv=voir]') if 0 else None
    pg.evaluate("[...document.querySelectorAll('#spot button')].find(b=>/Tout voir/.test(b.textContent)).click()");pg.wait_for_timeout(1500);chk('liste oiseaux')
    print('onglets',pg.evaluate("[...document.querySelectorAll('#spot .tabs button')].map(b=>b.textContent)"))
    for g in GR:
        pg.evaluate("g=>[...document.querySelectorAll('#spot .tabs button')].find(b=>b.textContent.trim()===g).click()",g);pg.wait_for_timeout(1300);chk('liste '+g);print(g,'→',TX(pg,'#spot .sb',420))
GR=['Amphibiens','Reptiles','Papillons','Libellules','Plantes','Champignons']
def s_fiche(pg,chk,clk):   # une fiche par groupe, par la recherche
    for w in ('salamandre tachet','vipère aspic','apollon','caloptéryx','sabot de v','ail des ours','amanite tue','crapaud commun','sonneur','processionnaire du pin','cèpe'):
        pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(250);pg.evaluate("w=>{const i=document.querySelector('#q');i.focus();i.value=w;i.dispatchEvent(new Event('input',{bubbles:true}))}",w);pg.wait_for_timeout(1500)
        r=TX(pg,'#qres',260);print(w,'→',r)
        if w in('apollon','cèpe'):chk('recherche '+w)
        if pg.evaluate("(()=>{const b=document.querySelector('#qres [data-qsp]')||[...document.querySelectorAll('#qres button')].find(b=>b.dataset&&Object.keys(b.dataset).some(k=>/sp/.test(k)));if(b){b.click();return 1}return 0})()"):
            pg.wait_for_timeout(1800);pg.evaluate("(()=>{const f=document.querySelector('#spot .fiche');if(f)f.scrollIntoView()})()");chk('fiche '+w);print('   ',TX(pg,'#spot .fiche',1300))
def s_home(pg,chk,clk):
    pg.wait_for_timeout(1500);chk('accueil groupes');print('accueil',TX(pg,'#hSp',1400));print('jour',TX(pg,'#hDay',300))
    clk('[data-a=hdefi]');print('défi',TX(pg,'#hDefi',500));n=[]
    for i in range(8):n.append(pg.evaluate("(document.querySelector('#hDefi .dfs b')||{textContent:'?'}).textContent"));clk('[data-a=hdefiok]');pg.wait_for_timeout(150)
    print('étapes',n);chk('defi')
def s_saison(pg,chk,clk):
    pg.evaluate(SP);pg.wait_for_timeout(3000);pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(400)
    pg.evaluate("location.hash='#v=saison'");pg.wait_for_timeout(1800);chk('saison');print('saison',TX(pg,'#drawer',900))
    for g in GR:
        ok=pg.evaluate("g=>{const b=[...document.querySelectorAll('#drawer .gseg button')].find(b=>b.textContent.trim()===g);if(b){b.click();return 1}return 0}",g);pg.wait_for_timeout(1300);chk('saison '+g);print(g,ok,'→',TX(pg,'#sSp,#drawer .grs',330),'|',TX(pg,'#drawer .offn'))
def s_eau(pg,chk,clk):
    pg.evaluate(SP);pg.wait_for_timeout(3000);clk('#spot [data-v=fish],#spot [data-spv=fish]');pg.wait_for_timeout(1500);chk('tuile rivieres');print('eau',TX(pg,'#eauBox',900))
    clk('#eauBox [data-eau]',1);pg.wait_for_timeout(1500);chk('fiche eau');print('fiche',TX(pg,'#spot',1600));clk('#spot [data-a=zback]');pg.wait_for_timeout(600);print('retour',TX(pg,'#spot h2'))
    pg.evaluate("location.hash='#v=carte'");pg.wait_for_timeout(300);pg.evaluate("document.querySelector('.tool[data-tab=filt]').click()");pg.wait_for_timeout(700)
    print('case',pg.evaluate("(()=>{const i=document.querySelector('#drawer input[data-ovg=eau]');if(!i)return 'ABSENTE';i.click();return i.checked})()"));pg.wait_for_timeout(900);chk('calque');pg.evaluate("document.querySelector('.tool[data-tab=filt]').click()");pg.wait_for_timeout(700);chk('carte eau')
def s_eaup(pg,chk,clk):
    PAN[0]=1;pg.evaluate(SP);pg.wait_for_timeout(3000);clk('#spot [data-v=fish],#spot [data-spv=fish]');pg.wait_for_timeout(1800);print('panne',TX(pg,'#eauBox'));PAN[0]=0
def s_bienv(pg,chk,clk):
    for i in range(6):
        if pg.evaluate("!!document.querySelector('[data-int]')&&[...document.querySelectorAll('[data-int]')].some(e=>e.getBoundingClientRect().height>0)"):break
        if not pg.evaluate("(()=>{const b=document.querySelector('.wel .btn,#wel .btn,.mis .btn,[data-a=wnext],[data-a=welnext]');if(b){b.click();return 1}return 0})()"):break
        pg.wait_for_timeout(500)
    chk('bienvenue');print('bienvenue',pg.evaluate("[...document.querySelectorAll('[data-int]')].map(b=>b.dataset.int+':'+b.getAttribute('aria-pressed')).join(' ')"))
def s_jeu(pg,chk,clk):
    pg.evaluate("location.hash='#v=profil'");pg.wait_for_timeout(900);print('boutons',pg.evaluate("[...document.querySelectorAll('#drawer button')].map(b=>b.textContent.trim()).filter(t=>/niveau|jeu|photo|reconn/i.test(t))"))
ALL=['bird','mam','fish','peche','amph','rept','lepi','odo','plant','fungi']
if __name__=='__main__':
    q=sys.argv[5] if len(sys.argv)>5 else ''
    with sync_playwright() as p:
        for n,f,i,h in (('int',s_int,None,'map'),('spot',s_spot,ALL,'map'),('fiche',s_fiche,None,'map'),('home',s_home,ALL,'home'),('saison',s_saison,ALL,'map'),('eau',s_eau,None,'map'),('eaup',s_eaup,None,'map'),('jeu',s_jeu,ALL,'map')):
            if q and n not in q.split(','):continue
            print('=====',n);run(p,n,bk,dict({'pl':'home'},**({'int':i} if i else {})),f,h)
    print(N[0],'écrans')
