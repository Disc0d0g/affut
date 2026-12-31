# Notes du 31/12/2026 : chaque type de repère se touche, textes des zones de quiétude, tiroirs plein écran, listes du mois voisin.
# python3 n21.py <suffixe> <largeur> <sombre> <captures> <blocs : tap,texte,tiroir,mois>
import os,sys,math,datetime
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'n20.py')).read();exec(s[:s.index('def s_rare')].replace("__file__",repr(os.path.abspath(__file__))))
ICI='<p>'+SX+'<br>Du 15 décembre au 30 juin, cette zone est interdite à toute personne.Vous pouvez télécharger l’arrêté préfectoral en cliquant à <a href="https://www.rnn-hautechainedujura.fr/composants/uploads/2017/02/AP_ZQFS-2017-carto.pdf">ici</a>. Ensemble contribuons.</p>'
QF[0]['properties']['name']='Zone de quiétude de la faune sauvage La Calame - La Ramas';QF[0]['properties']['description']=ICI
QF[3]['properties'].update(name='APPB des gorges',info_url='',description='<p>FR3800252 ,cité dans <b>l\'arrêté</b>.Est interdit pendant la période de reproduction (du 15/02 au 01/07) : l\'escalade. Télécharger l\'arrêté préfectoral en cliquant <a href="https://exemple.fr/arrete.pdf">ici</a>.</p>')
CAT={'h':0,'t':0,'b':0,'s':0,'f':0}
def s_tap(pg,chk,clk):
    # une fenêtre pour chaque type de repère, à partir des fiches réelles de l'appli
    for k in ['h','t','b','f','s','p']:
        r=pg.evaluate("""k=>{const f=window.__tap;return f?f(k):'crochet absent'}""",k);pg.wait_for_timeout(500);print(k,r,'|',TX(pg,'.leaflet-popup',120));chk('tap '+k)
def s_texte(pg,chk,clk):
    pg.evaluate("location.hash='#s=n10072469888@45.9713,6.3468'");pg.wait_for_timeout(2500);clk('#spQ button');pg.wait_for_timeout(1500);print('liste',TX(pg,'#quietBox',1800))
    print('liens',pg.evaluate("[...document.querySelectorAll('#quietBox a')].map(a=>a.textContent+' → '+a.getAttribute('href'))"));pg.evaluate("document.querySelectorAll('#quietBox details').forEach(d=>d.open=true)");chk('texte liste')
def sw(pg,dy):
    r=pg.evaluate("(()=>{const r=document.querySelector('#drawer .dh').getBoundingClientRect();return [r.x+90,r.y+r.height/2]})()")
    pg.evaluate("""([x,y,dy])=>{const h=document.querySelector('#drawer .dh h2'),T=y=>new Touch({identifier:1,target:h,clientX:x,clientY:y});
      h.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[T(y)],changedTouches:[T(y)]}));h.dispatchEvent(new TouchEvent('touchend',{bubbles:true,touches:[],changedTouches:[T(y+dy)]}))}""",[r[0],r[1],dy]);pg.wait_for_timeout(300)
D=lambda pg:pg.evaluate("(()=>{const d=document.querySelector('#drawer');return [d.hidden,d.className,d.offsetHeight]})()")
def s_tiroir(pg,chk,clk):
    for t in ['filt','season','book']:
        clk('.tool[data-tab=%s]'%t);pg.wait_for_timeout(700);a=D(pg);chk('tiroir '+t);sw(pg,-120);b=D(pg);chk('plein '+t);sw(pg,120);c=D(pg);pg.wait_for_timeout(500);pg.mouse.click(120,pg.evaluate("document.querySelector('#drawer .dh').getBoundingClientRect().y+30"));pg.wait_for_timeout(300);e=D(pg);print(t,'départ',a,'haut',b,'bas',c,'touché',e)
    clk('.tool[data-tab=filt]');pg.wait_for_timeout(400);print('autre onglet repart de',D(pg));sw(pg,120);print('vers le bas, fermé',D(pg)[0])
def s_mois(pg,chk,clk):
    print('mois',pg.evaluate("window.__vm?window.__vm():'crochet absent'"))
BL=(sys.argv[5] if len(sys.argv)>5 else 'tap,texte,tiroir').split(',')
# crochets de test : ajoutés à la volée dans la page, jamais dans l'appli publiée
_api21=api
HOOK="""window.__tap=k=>{map.closePopup();const s=ALL.find(x=>x.cat===k)||{id:'essai-'+k,cat:k,lat:map.getCenter().lat,lng:map.getCenter().lng,name:'Essai',t:{name:'Essai'}};map.setView([s.lat,s.lng],13,{animate:false});try{onSpotClick(s,null);return 'ok'}catch(e){return 'ERREUR '+e.message}};"""
_set21=setup
def setup(*a,**k):
    x=_set21(*a,**k)
    def idx(r):
        h=open(RP+'index.html',encoding='utf-8').read();i=h.rindex("function onSpotClick(");r.fulfill(body=h[:i]+HOOK+h[i:],content_type='text/html')
    for u in (B,B+'index.html'):x[1].route(lambda v,u=u:v.split('#')[0].split('?')[0]==u,idx)
    return x
with sync_playwright() as p:
    ST={'int':['bird','mam'],'cls':'bird','hs':'a','pl':'home'}
    for k,f in (('tap',s_tap),('texte',s_texte),('tiroir',s_tiroir)):
        if k in BL:run(p,k,{'mine':[{'id':'m1','lat':45.98,'lng':6.35,'name':'Mon coin','kind':'Autre','desc':''}]} if k=='tap' else {},ST,f,'map')
print('FIN',N[0],'captures')
