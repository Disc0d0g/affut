# Fiche en bandeau, sentiers visibles et faciles à toucher, fiche d'un sentier. python3 n15.py <suffixe> <largeur> <sombre>
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'n14.py')).read();exec(src[:src.index('L=[]')])
A0,O0=45.97129,6.34683
W1=[(A0-.004+i*.0004,O0-.003+(i%4)*.0003) for i in range(14)]          # passe à côté du spot
W2=[W1[-1]]+[(A0+.0016+i*.0004,O0+.0006+i*.0006) for i in range(12)]
geo=lambda w:[{'lat':a,'lon':o} for a,o in w]
OLD2=api;REQ=[];PANNE=[0]
def rel(i,n,web=''):return {'type':'relation','id':i,'tags':{'type':'route','route':'hiking','name':n,'network':'lwn','from':'Plateau des Glières','website':web},'members':[{'type':'node','ref':1,'role':'start','lat':1,'lon':1},{'type':'way','role':'','geometry':geo(W1[::-1])},{'type':'way','role':'','geometry':geo(W2)}]}
WEB='https://mort.example/creux'
def api(r):
    u=r.request.url
    if 'overpass' in u or 'interpreter' in u:
        q=U.unquote_plus(r.request.post_data or '');REQ.append(q[24:120]);J=lambda e:r.fulfill(body=json.dumps({'elements':e}),content_type='application/json',headers={'access-control-allow-origin':'*'})
        if 'amenity' in q:
            if PANNE[0]:return r.fulfill(status=504,body='x')
            return J([{'type':'way','id':9,'center':{'lat':W1[0][0]-.0003,'lon':W1[0][1]},'tags':{'amenity':'parking','capacity':'40','name':'Parking des Glières'}},{'type':'node','id':8,'lat':W1[7][0],'lon':W1[7][1]+.002,'tags':{'amenity':'parking','fee':'yes'}},{'type':'node','id':7,'lat':A0+.05,'lon':O0,'tags':{'amenity':'parking','name':'TROP LOIN'}},{'type':'node','id':6,'lat':W1[3][0],'lon':W1[3][1]+.0004,'tags':{'amenity':'parking','parking':'street_side','name':'RUE'}},{'type':'node','id':5,'lat':W2[-1][0],'lon':W2[-1][1]+.003,'tags':{'highway':'bus_stop','name':'Les Glières'}},{'type':'node','id':4,'lat':W2[-1][0],'lon':W2[-1][1]+.0031,'tags':{'highway':'bus_stop','name':'Les Glières'}}])
        if 'rel["route"' in q:return J([rel(11,"Le Creux de l'Envers",WEB),rel(12,"Itinéraire découverte de la nature")] if '45.9,6.3' in q else [])
        if 'rel(' in q:
            i=int(re.search(r'rel\((\d+)\)',q)[1]);return J([rel(i,"Le Creux de l'Envers" if i==11 else "Itinéraire découverte de la nature",WEB)])
    return OLD2(r)
_s15=setup
def setup(*a,**k):
    x=_s15(*a,**k);x[1].route('**/morts.json*',lambda r:r.fulfill(body=json.dumps({'u':[WEB]}),content_type='application/json'));return x
sp="document.querySelector('#spot')"
def st(pg):return pg.evaluate("(()=>{const s=document.querySelector('#spot');return [s.hidden,s.className,s.offsetHeight,(s.querySelector('h2')||{}).textContent]})()")
def swipe(pg,dy):
    r=pg.evaluate("(()=>{const r=document.querySelector('#spot .sh').getBoundingClientRect();return [r.x+90,r.y+r.height/2]})()")
    pg.evaluate("""([x,y,dy])=>{const h=document.querySelector('#spot .sh .st'),T=(y)=>new Touch({identifier:1,target:h,clientX:x,clientY:y});
      h.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[T(y)],changedTouches:[T(y)]}));h.dispatchEvent(new TouchEvent('touchend',{bubbles:true,touches:[],changedTouches:[T(y+dy)]}))}""",[r[0],r[1],dy]);pg.wait_for_timeout(200)
def pt(pg,la,lo):  # position écran d'un point, d'après le halo du spot : on passe par un repère connu
    return pg.evaluate("([la,lo])=>window.__pt?window.__pt(la,lo):null",[la,lo])
def s_a(pg,chk,clk):
    pg.evaluate("location.hash='#s=n10072469888@45.9713,6.3468'");pg.wait_for_timeout(3000);chk('spot moitie')
    print('ligne sentiers',pg.evaluate("[document.querySelector('#spR').innerText.replace(/\\n/g,' | '),document.querySelector('#spR').offsetTop]"),st(pg))
    if W<700:
        swipe(pg,60);print('glisser bas',st(pg));chk('bandeau');swipe(pg,-60);print('glisser haut',st(pg));swipe(pg,-60);print('encore',st(pg));swipe(pg,60);clk('#spot [data-a=mini]');print('bouton',st(pg));clk('#spot .sh .st');print('toucher bandeau',st(pg))
        pg.mouse.move(200,150);pg.mouse.down();pg.mouse.move(230,190,steps=6);pg.mouse.up();pg.wait_for_timeout(500);print('carte déplacée',st(pg));chk('bandeau carte deplacee');clk('#spot [data-a=mini]')
    clk('#spR button');chk('liste sentiers');print(st(pg));clk('[data-a=rdgo]');pg.wait_for_timeout(1500);chk('fiche sentier');print('sentier',st(pg),pg.evaluate("document.querySelector('#spot .sb').innerText.replace(/\\n+/g,' | ')"))
    print('liens',pg.evaluate("[...document.querySelectorAll('#spot .rda a')].map(a=>a.href.slice(33))"),'marques',pg.evaluate("[...document.querySelectorAll('.rdm')].map(m=>m.textContent)"))
    clk('#spot [data-a=rdpt]');chk('parking vise');print('après parking',st(pg));clk('#spot .sh .st') if W<700 else 0;clk('#spot [data-a=zback]');pg.wait_for_timeout(700);print('retour',st(pg),pg.evaluate("document.querySelectorAll('.rdm').length"))
    pg.go_back();pg.wait_for_timeout(500);print('retour téléphone',st(pg))
def s_b(pg,chk,clk):   # couche des sentiers : toucher à côté du trait
    pg.evaluate("location.hash='#s=n10072469888@45.9713,6.3468'");pg.wait_for_timeout(2500)
    h=pg.evaluate("(()=>{const r=document.querySelector('#map').getBoundingClientRect();return [r.width,r.height]})()")
    if W<700:clk('#spot [data-a=mini]')
    pg.evaluate("document.querySelector('.tool[data-tab=filt]').click()");pg.wait_for_timeout(600);clk('#drawer input[data-ov=rando]');pg.evaluate("document.querySelector('.tool[data-tab=filt]').click()");pg.wait_for_timeout(1800);chk('couche');print('après carte',st(pg))
    if W<700:
        pg.touchscreen.tap(W/2+53,113);pg.wait_for_timeout(700);chk('toucher pres du trait');print('liste',pg.evaluate("(document.querySelector('.leaflet-popup')||{innerText:'RIEN'}).innerText.replace(/\\n+/g,' | ')"))
        clk('[data-rd="11"]');pg.wait_for_timeout(1500);chk('sentier depuis carte');print(st(pg),'page du sentier :',pg.evaluate("document.querySelector('#spot .sb').innerText.includes('Page du sentier')"),pg.evaluate("document.querySelectorAll('.rda li').length"))
def s_c(pg,chk,clk):
    PANNE[0]=1;pg.evaluate("location.hash='#s=n10072469888@45.9713,6.3468'");pg.wait_for_timeout(2500);clk('#spR button');clk('[data-a=rdgo]');pg.wait_for_timeout(2500);chk('acces en panne');print('panne',pg.evaluate("document.querySelector('#spot .sb').innerText.replace(/\\n+/g,' | ')"));PANNE[0]=0;clk('[data-a=rdac]');pg.wait_for_timeout(900);print('réessayé',pg.evaluate("document.querySelectorAll('.rda li').length"))
if __name__=='__main__':
    with sync_playwright() as p:
        run(p,'a',bk,{'pl':'home'},s_a,'map');run(p,'b',bk,{'pl':'home'},s_b,'map');run(p,'c',bk,{'pl':'home'},s_c,'map')
    print(N[0],'écrans');print('requêtes',len(REQ));[print('  ',q) for q in dict.fromkeys(REQ)]
