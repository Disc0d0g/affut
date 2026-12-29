# Tour complet : ouvre chaque écran, cherche les défauts visibles, et fait une capture de chacun.
# python3 n11.py <suffixe> <largeur> <sombre 0/1> <captures 0/1>
exec(open('/home/claude/test/n1.py').read())
import sys
TAG=sys.argv[1] if len(sys.argv)>1 else 'x';W=int(sys.argv[2]) if len(sys.argv)>2 else 390;DK=int(sys.argv[3]) if len(sys.argv)>3 else 0;SH=int(sys.argv[4]) if len(sys.argv)>4 else 1
H=2300 if W<700 else 1000
OUT='/home/claude/test/t11/';os.makedirs(OUT,exist_ok=True)
AUD=r"""(()=>{const out=[];const add=(k,e,t)=>out.push(k+' | '+((e&&(e.closest('[class]')||e).className)||'')+' | '+String(t).trim().replace(/\s+/g,' ').slice(0,110));
const vis=e=>{const r=e.getBoundingClientRect();if(!r.width||!r.height)return false;for(let x=e;x;x=x.parentElement){const c=getComputedStyle(x);if(c.display==='none'||c.visibility==='hidden'||+c.opacity===0)return false}return true};
const roots=['#drawer','#spot','#lexBox','#quiz','.mis','#testBar','.toast'].map(q=>document.querySelector(q)).filter(e=>e&&vis(e));
const seen=new Set();
for(const R of roots){
  const tw=document.createTreeWalker(R,NodeFilter.SHOW_TEXT);let n;
  while(n=tw.nextNode()){const t=n.textContent;if(!t.trim())continue;const e=n.parentElement;if(['SCRIPT','STYLE','OPTION'].includes(e.tagName)||!vis(e))continue;if(e.closest('.leaflet-container'))continue;
    if(/undefined|\bNaN\b|\bnull\b|\[object|\$\{|&amp;|&#39;|&nbsp;/.test(t))add('CODE',e,t);
    if(/[\p{L}]'[\p{L}]/u.test(t))add('APOS',e,t);
    if(/ [:;?!»]|« /.test(t.replace(/\u00a0|\u202f/g,'~')))add('ESPACE',e,t);
    if(/\.\.(?!\.)|,,|,\s*\.|\(\s*\)|\s,|: *\.|· *·|\. \./.test(t))add('PONCT',e,t);
    const g=document.createRange();g.selectNodeContents(n);const rs=[...g.getClientRects()];
    for(const r of rs){if(r.width<2)continue;if(r.right>innerWidth+1||r.left<-1){let sc=false;for(let x=e;x&&x!==R.parentElement;x=x.parentElement){const o=getComputedStyle(x).overflowX;if(o==='auto'||o==='scroll')sc=true}if(!sc){add('HORS ECRAN',e,t);break}}}
    // texte coupé par son conteneur
    for(let x=e;x&&x!==R;x=x.parentElement){const c=getComputedStyle(x);if((c.overflowX==='hidden'||c.textOverflow==='ellipsis')&&x.scrollWidth>x.clientWidth+1){add('COUPE',x,x.textContent);break}if(c.overflowY==='hidden'&&c.webkitLineClamp!=='none'&&x.scrollHeight>x.clientHeight+2){add('COUPE LIGNES',x,x.textContent);break}}
    // contraste
    const c=getComputedStyle(e),px=parseFloat(c.fontSize);const P=s=>{const m=s.replace(/^color\(srgb/,'').match(/[\d.]+/g).map(Number);if(/^color\(srgb/.test(s))for(let i=0;i<3;i++)m[i]*=255;return m.length<4?[...m,1]:m};let bg=null,img=false,ac=[];for(let x=e;x;x=x.parentElement){const s=getComputedStyle(x);if(s.backgroundImage!=='none'){img=true;break}const b=P(s.backgroundColor);if(b[3]>0){ac.push(b);if(b[3]>=1)break}}
    if(!img){bg=[255,255,255];for(const b of ac.reverse())bg=bg.map((v,i)=>v*(1-b[3])+b[i]*b[3]);const f=P(c.color),fg=f.slice(0,3).map((v,i)=>v*f[3]+bg[i]*(1-f[3]));const L=v=>{const a=v.map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]};const a=L(fg),b=L(bg),k=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);const lim=px>=24||(px>=18.6&&+c.fontWeight>=700)?3:4.5;if(k<lim-.05&&!e.closest('[disabled]'))add('CONTRASTE '+k.toFixed(1),e,t)}
    if(px<11)add('PETIT '+px,e,t);
  }
  R.querySelectorAll('*').forEach(e=>{if(!vis(e))return;const c=getComputedStyle(e),r=e.getBoundingClientRect();if(c.borderRadius==='50%'&&Math.abs(r.width-r.height)>1.5)add('OVALE',e,Math.round(r.width)+'x'+Math.round(r.height)+' '+e.textContent.slice(0,40));
    if(e.matches('button,a,input,select,[role=button]')){const nm=(e.getAttribute('aria-label')||e.textContent||e.title||'').trim()||(e.labels&&e.labels.length&&'l')||e.getAttribute('placeholder')||(e.querySelector('img[alt]')||{}).alt;if(!nm)add('SANS NOM',e,e.outerHTML.slice(0,90));if(W<700&&(r.height<24||r.width<24)&&!e.matches('input[type=radio],input[type=checkbox]')&&!/inline/.test(c.display))add('PETITE CIBLE',e,Math.round(r.width)+'x'+Math.round(r.height)+' '+e.textContent)}
    if(e.matches('input[placeholder]')&&!e.value){const k=document.createElement('canvas').getContext('2d');k.font=c.font;const w=k.measureText(e.placeholder).width+parseFloat(c.paddingLeft)+parseFloat(c.paddingRight);if(w>r.width+1)add('INDICE COUPE',e,e.placeholder)}
    if(e.matches('button,.btn,.chip')&&e.scrollWidth>e.clientWidth+1&&c.overflowX==='visible')add('DEBORDE BOUTON',e,e.textContent);
    if(e.tagName==='SUMMARY'&&c.display!=='list-item'){const a=getComputedStyle(e,'::before').content,b=getComputedStyle(e,'::after').content;if((a==='none'||a==='normal')&&(b==='none'||b==='normal')&&!e.querySelector('svg'))add('REPLI SANS REPERE',e,e.textContent)}
    if(e.tagName==='IMG'&&e.complete&&!e.naturalWidth)add('IMAGE CASSEE',e,e.src)});
  // blocs frères qui se chevauchent
  R.querySelectorAll('*').forEach(p=>{const k=[...p.children].filter(x=>vis(x)&&getComputedStyle(x).position!=='absolute'&&getComputedStyle(x).position!=='fixed'&&getComputedStyle(x).position!=='sticky'&&x.textContent.trim()&&!/inline$/.test(getComputedStyle(x).display));for(let i=1;i<k.length;i++){const a=k[i-1].getBoundingClientRect(),b=k[i].getBoundingClientRect();const w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(w>3&&h>3)add('CHEVAUCHE',p,k[i-1].textContent.slice(0,40)+' // '+k[i].textContent.slice(0,40))}});
}
return [...new Set(out)]})()""".replace('W<700','innerWidth<700')
src=open('/home/claude/test/n9.py').read();COL=re.search(r'COL="""(.*?)"""',src,re.S).group(1).encode().decode('unicode_escape').encode('latin1','ignore').decode('utf8','ignore') if 0 else None
GOALS=[x['id'] for x in json.load(open(RP+'jardin.json'))['goals']][:4]
bk={'home':{'name':'Crozet','lat':46.28,'lng':6.01},'garden':{'goals':GOALS,'ans':{'espace':'moyen'},'done':{},'d':'2026-12-01'},'gpoll':{'a':'non','avis':1},'spots':{'w483224677':{'st':'vu','fav':True,'sorties':[{'d':'2026-12-20','sp':'Foulque','n':'Brume le matin'}]}},'mine':[{'id':'p1','lat':46.2,'lng':6.1,'name':'Mon coin','kind':'Affût','desc':'x'}],'life':{'9705453':{'fr':'Mésange charbonnière','sci':'Parus major','d':'2026-05-01','src':'ebird','c':['FR']}},'hide':{'n1':{'d':'2026-12-27','r':'acces','n':'Test'}}}
TXT={}
with sync_playwright() as p:
    b,ctx,pg,er=setup(p,W,H,DK,book=bk,st={'pl':'home'},start='home');pg.goto(B);pg.wait_for_timeout(3500);seen={};N=[0]
    def J(js,a=None):return pg.evaluate(js,a)
    def chk(n,wait=350):
        pg.wait_for_timeout(wait)
        for x in J(AUD):
            if x not in seen:seen[x]=n;print(n,'→',x)
        TXT[n]=J("['#drawer','#spot','#lexBox','#quiz'].map(q=>document.querySelector(q)).filter(e=>e&&e.offsetParent!==null||e&&getComputedStyle(e).position==='fixed').map(e=>e.innerText).join('\\n----\\n')")
        N[0]+=1
        if SH:pg.screenshot(path=f"{OUT}{TAG}-{N[0]:02d}-{re.sub(r'[^a-z0-9]+','_',n.lower())}.png")
    clk="q=>{const e=document.querySelector(q);if(e){e.click();return true}return false}"
    def go(v,w=600):J("location.hash='#v=carte'");pg.wait_for_timeout(220);J("v=>{location.hash='#v='+v}",v);pg.wait_for_timeout(w)
    chk('accueil fil')
    for s in ['b','c']:
        go('home');J("s=>{const k='affut.set.v1',o=JSON.parse(localStorage[k]);o.hs=s;localStorage[k]=JSON.stringify(o)}",s);pg.goto(B);pg.wait_for_timeout(2500);chk('accueil '+s)
    J("(()=>{const k='affut.set.v1',o=JSON.parse(localStorage[k]);o.hs='a';localStorage[k]=JSON.stringify(o)})()");pg.goto(B);pg.wait_for_timeout(2000)
    if J(clk,'[data-a=place],[data-a=hplace],.hplb'):chk('lieu')
    pg.keyboard.press('Escape')
    go('carte');chk('carte');go('saison',1500);chk('saison')
    for k in J("[...document.querySelectorAll('#drawer [data-a=sview]')].map(e=>e.dataset.v)"):
        go('saison',900);J("k=>{const e=document.querySelector(`#drawer [data-a=sview][data-v=\"${k}\"]`);if(e)e.click()}",k);pg.wait_for_timeout(800);chk('saison '+str(k))
    go('jardin');chk('jardin')
    go('conseil');chk('conseil')
    for k in ['year','plant','plants','lpo','log','etude']:
        go('jardin');ok=J("k=>{const e=[...document.querySelectorAll('#drawer .gtile,#drawer button')].find(x=>x.dataset.gv===k||x.dataset.gview===k||x.dataset.v===k);if(e)e.click();return !!e}",k)
        if not ok:print('!! non ouvert',k);continue
        J("document.querySelectorAll('#drawer details').forEach(d=>d.open=true)");chk('jardin '+k)
        if k=='plant':
            n=J("document.querySelectorAll('#drawer [data-gmod]').length")
            for i in range(n):J("i=>document.querySelectorAll('#drawer [data-gmod]')[i].click()",i);pg.wait_for_timeout(300);J("document.querySelectorAll('#drawer details').forEach(d=>d.open=true)");chk('modele %d'%i);J(clk,'#drawer .gbk');pg.wait_for_timeout(200)
    go('jardin');J(clk,'#drawer [data-gopen]');chk('action')
    pg.keyboard.press('Escape');go('aide');chk('aide');J(clk,'#drawer [data-a=glex]');chk('lexique');J(clk,'#drawer [data-lex]');chk('mot');pg.keyboard.press('Escape')
    for k in J("(()=>{return 1})()") and ['urgence','contacts','loi','identifier','signaler','gestes','qui']:
        go('aide',350)
        if J(clk,f'#drawer [data-a=aview][data-v={k}]'):chk('aide '+k)
    go('aide',350);J(clk,'#drawer [data-zinfo]');chk('zones')
    for k in ['res','parc','n2k','znf','cons','ch','bio','fish']:
        if J(clk,f'#lexBox [data-zinfo={k}]'):chk('zones '+k,150)
    pg.keyboard.press('Escape');go('profil');chk('profil')
    for k in ['carnet','spots','vues','niveau','comptes','affichage','sauvegarde','apropos']:
        go('profil',350)
        if J(clk,f'#drawer [data-a=pview][data-v={k}]'):chk('profil '+k)
    go('quiz',1500);chk('quiz');J(clk,'#quiz .opts button,#quiz [data-o]');chk('quiz reponse');pg.keyboard.press('Escape')
    J("location.hash='#s=w483224677@46.2,6.1'");pg.wait_for_timeout(2500);chk('spot')
    for k in ['sp','zones','quiet','wx','sens','inv','fish','agir','book','pb']:
        J("k=>{const e=document.querySelector(`#spot [data-spv=\"${k}\"]`);if(e)e.click()}",k);pg.wait_for_timeout(700);J("document.querySelectorAll('#spot details').forEach(d=>d.open=true)");chk('spot '+k,600);J("(()=>{const e=document.querySelector('#spot [data-a=spback]');if(e)e.click()})()");pg.wait_for_timeout(150)
    J("location.hash='#e=9705453'");pg.wait_for_timeout(1800);chk('espece')
    json.dump(TXT,open(OUT+TAG+'.json','w'),ensure_ascii=False,indent=0);print(N[0],'écrans, erreurs JS :',er);b.close()
