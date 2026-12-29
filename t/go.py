import json,io,os,time,urllib.request,urllib.parse,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
UA='Affut-photos/1.0 (https://affut-nature.fr/)'
def get(u):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=60) as r:return r.read(),r.headers.get('Content-Type')
        except Exception as e:
            err=str(e);time.sleep(3*(i+1))
    return None,err
base='https://raw.githubusercontent.com/Disc0d0g/affut/gh-pages/'
P=json.loads(get(base+'photos.json?x=%d'%time.time())[0]);idx=json.loads(get(base+'index-especes.json')[0])['s']
print(P['b'],len(P['s']))
nm={str(r[0]):(r[1] or r[2],r[4],r[5]) for r in idx}
keys=[str(r[0]) for r in idx if str(r[0]) in P['s']]+[k for k in P['s'] if k not in nm]
def url(k):
    p=P['s'][k][0]
    if p.startswith('http'):return p
    q=urllib.parse.quote(p);return P['b']+q+'/%dpx-'%P['w']+q.rsplit('/',1)[1]
def one(k):
    b,t=get(url(k));time.sleep(.15)
    if not b:return k,None,t
    try:return k,Image.open(io.BytesIO(b)).convert('RGB'),len(b)
    except Exception as e:return k,None,str(e)
os.makedirs('out',exist_ok=True)
ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
log={'n':len(keys),'bad':[],'w':0,'dims':{}}
N=100;W,H=150,84
order=sorted(keys,key=lambda k:('omp x'.index(nm.get(k,('','x',0))[1]),-nm.get(k,('','x',0))[2]))
with cf.ThreadPoolExecutor(3) as ex:
    res=list(ex.map(one,order))
for s in range(0,len(res),N):
    im=Image.new('RGB',(10*(W+4),10*(H+18)),'white');d=ImageDraw.Draw(im)
    for i,(k,g,n) in enumerate(res[s:s+N]):
        x,y=(i%10)*(W+4),(i//10)*(H+18)
        if g is None:log['bad'].append([k,nm.get(k),url(k),str(n)]);continue
        log['w']+=n;log['dims'][k]=g.size
        r=max(W/g.width,H/g.height);h=g.resize((max(W,round(g.width*r)),max(H,round(g.height*r))))
        l=(h.width-W)//2;t=int((h.height-H)*.3);im.paste(h.crop((l,t,l+W,t+H)),(x,y))
        d.text((x+1,y+H+1),str(s+i)+' '+nm.get(k,(k,))[0][:21],fill='black',font=ft)
    im.save('out/pl%02d.jpg'%(s//N),quality=80)
log['order']=order
json.dump(log,open('out/log.json','w'),ensure_ascii=False)
