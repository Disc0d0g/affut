import json, os, re, time, io, urllib.parse, urllib.request, concurrent.futures as cf
from PIL import Image, ImageDraw
UA='Affut-quiz/1.0 (https://disc0d0g.github.io/affut/)'
os.makedirs('out/quiz',exist_ok=True)
def get(u,raw=False,tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=60) as r:
                b=r.read();return b if raw else json.loads(b)
        except Exception as e:
            if i==tries-1: print('ECHEC',u[:140],e,flush=True);return None
            time.sleep(3*(i+1))
SP=json.load(open('t/especes.json'))
def files(sci,extra):
    out=[]
    for lg in ('fr','en','de','it'):
        j=get(f'https://{lg}.wikipedia.org/w/api.php?action=query&format=json&redirects=1&prop=pageimages&piprop=name&titles='+urllib.parse.quote(sci))
        for p in ((j or {}).get('query',{}).get('pages',{}) or {}).values():
            if p.get('pageimage'): out.append(p['pageimage'])
    for q in (f'"{sci}" incategory:"Quality images"',f'"{sci}" incategory:"Featured pictures on Wikimedia Commons"',f'"{sci}" filetype:bitmap'):
        j=get('https://commons.wikimedia.org/w/api.php?action=query&format=json&list=search&srnamespace=6&srlimit=5&srsearch='+urllib.parse.quote(q))
        out+=[x['title'][5:].replace(' ','_') for x in (j or {}).get('query',{}).get('search',[])]
    seen=[];[seen.append(f.replace(' ','_')) for f in out if f.replace(' ','_') not in seen and re.search(r'\.(jpe?g|png)$',f,re.I)]
    return seen[:9]
def one(x):
    sci=x;fs=files(sci,None);cells=[];meta=[]
    if not fs: return sci,[]
    j=get('https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=extmetadata|url|size&iiurlwidth=500&titles='+urllib.parse.quote('|'.join('File:'+f for f in fs)))
    norm={n['to']:n['from'] for n in (j or {}).get('query',{}).get('normalized',[])}
    by={}
    for p in (j or {}).get('query',{}).get('pages',{}).values():
        if p.get('imageinfo'): by[norm.get(p['title'],p['title'])[5:].replace(' ','_')]=p['imageinfo'][0]
    for f in fs:
        ii=by.get(f)
        if not ii: continue
        b=get(ii.get('thumburl') or ii['url'],raw=True)
        if not b: continue
        try: im=Image.open(io.BytesIO(b)).convert('RGB')
        except Exception: continue
        m=ii.get('extmetadata',{});txt=lambda k:re.sub('<[^>]+>','',str(m.get(k,{}).get('value','')))[:160].strip()
        meta.append({'f':f,'lic':txt('LicenseShortName'),'by':txt('Artist'),'desc':txt('ImageDescription'),'w':ii.get('width'),'h':ii.get('height')})
        im.thumbnail((400,300));c=Image.new('RGB',(400,320),'white');c.paste(im,((400-im.width)//2,20+(300-im.height)//2));ImageDraw.Draw(c).text((4,4),f'{len(meta)-1}  {f[:58]}',fill='black');cells.append(c)
    if cells:
        rows=(len(cells)+2)//3;s=Image.new('RGB',(1200,320*rows),'white')
        for i,c in enumerate(cells): s.paste(c,(400*(i%3),320*(i//3)))
        s.save('out/quiz/'+sci.replace(' ','_')+'.jpg',quality=78)
    return sci,meta
with cf.ThreadPoolExecutor(3) as ex: res=dict(ex.map(one,SP))
json.dump(res,open('out/quiz.json','w'),ensure_ascii=False,indent=1)
# formulaire : champs
h=get('https://docs.google.com/forms/d/e/1FAIpQLSdn9stl6zB3IikwmVGcf0WY6b0koJ4oVuRIPLPJ8vJAiJdc_A/viewform',raw=True)
if h:
    m=re.search(r'FB_PUBLIC_LOAD_DATA_ = (.*?);</script>',h.decode('utf8','replace'),re.S)
    if m:
        d=json.loads(m.group(1));json.dump([[q[1],q[3],(q[4][0][0] if q[4] else None)] for q in d[1][1]],open('out/form.json','w'),ensure_ascii=False,indent=1)
# couches
x=get('https://data.geopf.fr/wms-v/ows?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetCapabilities',raw=True)
if x: open('out/wms.txt','w').write('\n'.join(sorted(set(re.findall(r'<Name>([^<]*[Pp]atrinat[^<]*)</Name>',x.decode('utf8','replace'),re.I)))))
x=get('https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetCapabilities',raw=True)
if x: open('out/wfs.txt','w').write('\n'.join(sorted(set(re.findall(r'<Name>([^<]*patrinat[^<]*)</Name>',x.decode('utf8','replace'),re.I)))))
t=time.time();j=get('https://api.gbif.org/v1/occurrence/search?geoDistance=46.20,6.20,3km&taxonKey=212&taxonKey=359&license=CC0_1_0&license=CC_BY_4_0&occurrenceStatus=PRESENT&hasGeospatialIssue=false&year=2016,2026&limit=0&month=11&month=12&month=1&facet=speciesKey&facet=classKey&facetLimit=400')
json.dump({'s':time.time()-t,'j':j},open('out/gbif.json','w'))
