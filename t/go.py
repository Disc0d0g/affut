import json,io,os,re,time,html,urllib.request,urllib.parse,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
UA='Affut-photos/1.0 (https://affut-nature.fr/)'
BUA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36'
def get(u,ua=UA,n=5):
    for i in range(n):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':ua,'Accept-Language':'fr'}),timeout=60) as r:return r.read(),r.geturl(),r.status
        except Exception as e:
            err=str(e);time.sleep(3*(i+1))
    return None,err,0
os.makedirs('out',exist_ok=True)
L='''https://www.reserves-naturelles.org/
https://reserves-naturelles.org/
https://www.onf.fr/vivre-la-foret/+/a3a::les-reserves-biologiques-des-espaces-proteges-dexception.html
https://www.ecologie.gouv.fr/politiques-publiques/aires-protegees-france
https://ofb.gouv.fr/les-reserves-gerees-ou-co-gerees-par-office-francais-de-la-biodiversite
https://www.parcsnationaux.fr/fr
https://www.parcsnationaux.fr/
https://www.parcs-naturels-regionaux.fr/
https://www.ecologie.gouv.fr/politiques-publiques/reseau-europeen-natura-2000
https://inpn.mnhn.fr/programme/natura2000/presentation/objectifs
https://inpn.mnhn.fr/programme/inventaire-znieff/presentation
https://reseau-cen.org/les-5-missions-des-conservatoires/
https://www.conservatoire-du-littoral.fr/
https://www.zones-humides.org/
https://www.ramsar.org/fr
https://www.zones-humides.org/sites-ramsar-en-france
https://www.zones-humides.org/agir/ramsar-et-la-journee-mondiale-des-zones-humides
https://www.bafu.admin.ch/fr/infrastructure-ecologique
https://www.bafu.admin.ch/bafu/fr/home/themes/biodiversite/info-specialistes/infrastructure-ecologique/reserves-d_oiseaux-d_eau-et-de-migrateurs.html
https://www.bafu.admin.ch/bafu/fr/home/themes/biodiversite/info-specialistes/infrastructure-ecologique/districts-francs-federaux.html
https://www.bafu.admin.ch/fr/districts-francs-federaux
https://www.bafu.admin.ch/fr/reserves-doiseaux-deau-et-de-migrateurs
https://www.zones-de-tranquillite.ch/
https://biodiv-sports.fr/
https://hubeau.eaufrance.fr/page/api-poissons'''.split()
def lk(u):
    b,f,st=get(u,BUA,2)
    if not b:return u,st,f,''
    t=b.decode('utf-8','replace');m=re.search(r'<title[^>]*>(.*?)</title>',t,re.S);h=re.search(r'<h1[^>]*>(.*?)</h1>',t,re.S)
    return u,st,f,(html.unescape(m.group(1)).strip() if m else '')+' | '+(re.sub('<[^>]+>','',html.unescape(h.group(1))).strip() if h else '')
with cf.ThreadPoolExecutor(6) as ex:links=list(ex.map(lk,L))
base='https://raw.githubusercontent.com/Disc0d0g/affut/gh-pages/'
P=json.loads(get(base+'photos.json?x=%d'%time.time())[0]);idx=json.loads(get(base+'index-especes.json')[0])['s'];ch=json.loads(get(base+'tools/photos-choix.json?x=%d'%time.time())[0])
nm={str(r[0]):(r[1] or r[2],r[4],r[5],r[2]) for r in idx}
S=P['s']
A=[k for k in S if k in nm and ch.get(nm[k][3])]+[k for k in S if len(S[k])>3 and S[k][3] and k in nm and not ch.get(nm[k][3])]
def url(k):
    p=S[k][0]
    if p.startswith('http'):return p
    q=urllib.parse.quote(p);return P['b']+q+'/%dpx-'%P['w']+q.rsplit('/',1)[1]
def one(k):
    b,t,_=get(url(k));time.sleep(.15)
    try:return k,Image.open(io.BytesIO(b)).convert('RGB')
    except Exception as e:return k,None
ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
W,H=140,96;N=99
with cf.ThreadPoolExecutor(3) as ex:res=list(ex.map(one,A))
for s in range(0,len(res),N):
    im=Image.new('RGB',(11*(W+4),9*(H+18)),'white');d=ImageDraw.Draw(im)
    for i,(k,g) in enumerate(res[s:s+N]):
        x,y=(i%11)*(W+4),(i//11)*(H+18)
        if g is None:continue
        r=max(W/g.width,H/g.height);h=g.resize((max(W,round(g.width*r)),max(H,round(g.height*r))))
        l=(h.width-W)//2;t=int((h.height-H)*(.16 if len(S[k])>3 else .38));im.paste(h.crop((l,t,l+W,t+H)),(x,y))
        d.text((x+1,y+H+1),str(s+i)+' '+nm[k][0][:20],fill='black',font=ft)
    im.save('out/pt%d.jpg'%(s//N),quality=82)
json.dump({'links':links,'order':A,'n':len(S)},open('out/log.json','w'),ensure_ascii=False,indent=0)
