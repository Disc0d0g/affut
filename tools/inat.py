#!/usr/bin/env python3
"""Affût : quelles espèces iNaturalist cache-t-il d'office en France et en Suisse ?

Lancé par GitHub Actions (.github/workflows/inat.yml), ou à la main : python3 tools/inat.py
Sortie : tools/inat.json, pour information : ce relevé a servi à choisir les règles de l'appli (voir README).

Méthode (30/12/2026, choix de Disc0d0g : partir de ce que font déjà iNaturalist et NaturaList).
iNaturalist floute la position d'une observation dans deux cas : l'observateur le demande, ou l'espèce est menacée par la diffusion
de ses lieux (cueillette, braconnage, dérangement). La position publique est alors un point au hasard dans une case de 0,2 degré.
Ses observations arrivent chez GBIF avec une incertitude de 25 à 29 km et une note (« to protect threatened taxon » ou « at the
request of the observer »). Une espèce dont presque toutes les observations sont floutées est donc cachée d'office.

Pour chaque espèce et chaque pays : [observations, part floutée, observations avec la note de protection dans l'échantillon].
"cache" : au moins 90 % floutées, 5 observations au moins, et la note de protection présente. "partiel" : 30 à 90 %, pour information.
Données : GBIF.org, jeu de données « iNaturalist Research-grade Observations ».
"""
import concurrent.futures as cf
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GBIF = 'https://api.gbif.org/v1/'
UA = 'Affut-inat/1.0 (+https://affut-nature.fr/)'
JEU = '50c9509d-22c7-4a22-a47d-8c48425ef4a7'
FLOU = '&coordinateUncertaintyInMeters=20000,40000'
GROUPES = {'o': [212], 'm': [359], 'a': [131], 'r': [11592253, 11418114], 'l': [797], 'd': [789], 'v': [6], 'f': [186, 316]}
PAYS = ('FR', 'CH')
MIN_N, CACHE, PARTIEL = 5, .9, .3


def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=90) as r:
                return json.loads(r.read().decode('utf-8'))
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            if i == tries - 1:
                print('  échec', url[:160], e, flush=True)
                return None
            time.sleep((20 if getattr(e, 'code', 0) == 429 else 3) * (i + 1))


def base(pays, taxons):
    return GBIF + f'occurrence/search?datasetKey={JEU}&country={pays}&occurrenceStatus=PRESENT' + ''.join(f'&taxonKey={t}' for t in taxons)


def compte(url):
    """Nombre d'observations par espèce, page par page"""
    out, off = {}, 0
    while off < 6000:
        j = get(url + f'&limit=0&facet=speciesKey&facetLimit=1000&facetOffset={off}')
        if j is None:
            sys.exit('GBIF ne répond pas : tools/inat.json n’est pas touché')
        c = ((j.get('facets') or [{}])[0]).get('counts') or []
        out.update({x['name']: x['count'] for x in c})
        if len(c) < 1000:
            break
        off += 1000
    return out


def note(pays, cle):
    j = get(base(pays, [cle]) + FLOU + '&limit=100') or {}
    return sum(1 for r in j.get('results') or [] if 'threatened' in (r.get('informationWithheld') or ''))


def main():
    res = {}
    for g, tx in GROUPES.items():
        for p in PAYS:
            tot, fl = compte(base(p, tx)), compte(base(p, tx) + FLOU)
            cand = [(k, tot.get(k, n), n) for k, n in fl.items() if tot.get(k, n) >= MIN_N and n / tot.get(k, n) >= PARTIEL]
            with cf.ThreadPoolExecutor(6) as ex:
                notes = list(ex.map(lambda x: note(p, x[0]), cand))
            for (k, t, n), m in zip(cand, notes):
                res.setdefault(k, {'g': g})[p] = [t, round(n / t, 3), m]
            print(g, p, len(tot), 'espèces,', len(cand), 'floutées à 30 % ou plus', flush=True)
    keys = list(res)
    with cf.ThreadPoolExecutor(6) as ex:
        noms = list(ex.map(lambda k: (get(GBIF + 'species/' + k) or {}).get('canonicalName') or '', keys))
    cache = lambda v: v and v[1] >= CACHE and v[2] > 0
    out = {'d': datetime.date.today().isoformat(), 'cache': {}, 'partiel': {}}
    for k, n in sorted(zip(keys, noms), key=lambda x: (res[x[0]]['g'], x[1])):
        r = res[k]
        ou = [p for p in PAYS if cache(r.get(p))]
        out['cache' if ou else 'partiel'][n or k] = {'k': int(k), 'g': r['g'], 'ou': ou, **{p: r[p] for p in PAYS if p in r}}
    with open(os.path.join(ROOT, 'tools', 'inat.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=0)
    print(len(out['cache']), 'espèces cachées d’office,', len(out['partiel']), 'en partie', flush=True)


if __name__ == '__main__':
    main()
