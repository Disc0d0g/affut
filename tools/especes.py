#!/usr/bin/env python3
"""Affût : index des espèces de France métropolitaine et de Suisse pour la recherche de l'appli.

Lancé par GitHub Actions (.github/workflows/especes.yml) ou à la main : python3 tools/especes.py
Sortie : index-especes.json, une ligne par espèce : [clé GBIF, nom français, nom scientifique, nom anglais, groupe, nombre d'observations, ordre]
L'appli s'en sert pour la recherche et pour nommer les espèces sans interroger GBIF.
Groupes : o = oiseaux, m = mammifères, p = poissons. Classement par nombre d'observations (20 dernières années).
Données : GBIF.org (noms du référentiel GBIF et de TAXREF).
"""
import concurrent.futures as cf, datetime, json, os, re, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GBIF = 'https://api.gbif.org/v1/'
TXR = 'https://taxref.mnhn.fr/api/'
UA = 'Affut-especes/1.0 (+https://disc0d0g.github.io/affut/)'
# Poissons : pas de classe Actinopterygii dans le référentiel GBIF, on prend les ordres de poissons d'eau douce suivis par l'appli (FISH_ORD dans index.html)
FISH_ORD = [1153, 587, 548, 708, 495, 549, 590, 771, 550, 1313, 538, 1103, 547, 588, 1067]
GROUPS = [('o', [212], 1000), ('m', [359], 300), ('p', FISH_ORD, 250)]
AREA = 'country=FR&country=CH&decimalLatitude=41,51.5&decimalLongitude=-5.5,10.6'


def get(url, accept=None, tries=4):
    for i in range(tries):
        try:
            h = {'User-Agent': UA}
            if accept:
                h['Accept'] = accept
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:  # noqa: BLE001 (réseau, JSON)
            if i == tries - 1:
                print('  échec', url[:120], e, flush=True)
                return None
            time.sleep(3 * (i + 1))


def cap(s):
    s = (s or '').strip()
    return s[:1].upper() + s[1:]


def fr_best(vn):
    fr = [v for v in vn if v.get('language') == 'fra' and v.get('vernacularName')]
    best = next((v for v in fr if re.search('taxref', v.get('source') or '', re.I)), None) \
        or next((v for v in fr if re.search('eunis|catalogue of life', v.get('source') or '', re.I)), None) \
        or (fr[0] if fr else None)
    return cap(best['vernacularName'].split(',')[0]) if best else ''


def en_best(vn):
    c = {}
    for v in vn:
        if v.get('language') != 'eng' or not v.get('vernacularName'):
            continue
        t = v['vernacularName'].split(',')[0].strip()
        e = c.setdefault(t.lower(), {'t': t, 'n': 0, 'ioc': 0})
        e['n'] += 1
        if re.search('ioc|avibase|clements|ebird', v.get('source') or '', re.I):
            e['ioc'] = 1
    if not c:
        return ''
    t = sorted(c.values(), key=lambda e: (-e['ioc'], -e['n']))[0]['t']
    return t if any(ch.isupper() for ch in t) else ' '.join(w[:1].upper() + w[1:] for w in t.split(' '))


def taxref_fr(sci):
    j = get(TXR + 'taxa/autocomplete?' + urllib.parse.urlencode({'term': sci, 'page': 1, 'size': 5}), 'application/hal+json;version=1')
    taxa = ((j or {}).get('_embedded') or {}).get('taxa') or []
    t = next((x for x in taxa if (x.get('scientificName') or '').lower() == sci.lower()), None)
    if not t:
        return ''
    d = get(TXR + f"taxa/{t['id']}", 'application/hal+json;version=1') or {}
    return cap(str(d.get('frenchVernacularName') or '').split(',')[0].split(';')[0])


def one(item):
    key, g, n = item
    sp = get(GBIF + f'species/{key}') or {}
    vn = (get(GBIF + f'species/{key}/vernacularNames?limit=300') or {}).get('results') or []
    sci = sp.get('canonicalName') or sp.get('scientificName') or ''
    fr = fr_best(vn)
    if not fr and ' ' in sci:
        fr = taxref_fr(sci)
    return [int(key), fr, sci, en_best(vn), g, n, sp.get('order') or '']


def main():
    y = datetime.date.today().year
    items = []
    for g, taxa, lim in GROUPS:
        taxon = '&taxonKey='.join(map(str, taxa))
        j = get(GBIF + f'occurrence/search?{AREA}&taxonKey={taxon}&year={y - 20},{y}&occurrenceStatus=PRESENT&hasGeospatialIssue=false&limit=0&facet=speciesKey&facetLimit={lim}')
        counts = ((j or {}).get('facets') or [{}])[0].get('counts') or []
        got = [(c['name'], g, c['count']) for c in counts if c['count'] >= 3]
        print(f'{g} : {len(got)} espèces', flush=True)
        items += got
    with cf.ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(one, items))
    rows = [r for r in rows if r[2]]
    rows.sort(key=lambda r: -r[5])
    out = {'d': datetime.date.today().isoformat(), 'src': 'GBIF.org, TAXREF (MNHN)', 'g': {'o': 'Oiseau', 'm': 'Mammifère', 'p': 'Poisson'}, 's': rows}
    with open(os.path.join(ROOT, 'index-especes.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(rows)} espèces, {sum(1 for r in rows if not r[1])} sans nom français', flush=True)


if __name__ == '__main__':
    main()
