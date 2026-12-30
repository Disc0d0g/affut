#!/usr/bin/env python3
"""Affût : à quelle précision les observations des espèces sensibles sont-elles publiées ?

Lancé par GitHub Actions (.github/workflows/inat.yml), ou à la main : python3 tools/maille.py
Sortie : tools/maille.json.

Règle retenue par Disc0d0g (30/12/2026) : pour chaque espèce, l'appli utilise la maille la plus fine publiée en données ouvertes.
Les sources (INPN, Faune-France, iNaturalist, ONF, Info Species...) élargissent elles-mêmes la position des espèces à protéger ;
GBIF transmet cette précision dans coordinateUncertaintyInMeters. Une espèce connue seulement par de larges mailles est citée pour
la région, jamais pour un lieu.

Pour chaque espèce sensible et chaque pays, observations des 10 dernières années en licence CC0 ou CC BY :
[total, à 1 km près ou mieux, de 1 à 3 km, plus de 3 km, précision non indiquée]
"totaux" : la même chose pour chaque groupe entier. Données : GBIF.org et ses fournisseurs de données.
"""
import concurrent.futures as cf
import datetime
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inat import GBIF, GROUPES, PAYS, ROOT, get  # noqa: E402

BANDES = ('', '0,1000', '1000.01,3000', '3000.01,10000000')


def noms():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    out = set()
    for c in ('SENS', 'SENSN'):
        m = re.search(r'const ' + c + r'=new Set\((\[.*?\])\);', html, re.S)
        out |= set(re.findall(r"'([^']+)'", m[1])) if m else set()
    for f, k in (('index-nature.json', 'xn'), ('tools/inat.json', 'cache')):
        try:
            out |= set(json.load(open(os.path.join(ROOT, f), encoding='utf-8')).get(k) or [])
        except (OSError, ValueError):
            pass
    return sorted(out)


def base(pays, taxons, bande):
    y = datetime.date.today().year
    u = GBIF + f'occurrence/search?country={pays}&occurrenceStatus=PRESENT&hasGeospatialIssue=false&year={y - 10},{y}&license=CC0_1_0&license=CC_BY_4_0'
    return u + ''.join(f'&taxonKey={t}' for t in taxons) + (f'&coordinateUncertaintyInMeters={bande}' if bande else '')


def compte(pays, taxons, bande):
    out, off, tot = {}, 0, 0
    while off < 12000:
        j = get(base(pays, taxons, bande) + f'&limit=0&facet=speciesKey&facetLimit=1000&facetOffset={off}')
        if j is None:
            sys.exit('GBIF ne répond pas : tools/maille.json n’est pas touché')
        tot = j.get('count') or tot
        c = ((j.get('facets') or [{}])[0]).get('counts') or []
        out.update({x['name']: x['count'] for x in c})
        if len(c) < 1000:
            break
        off += 1000
    return tot, out


def main():
    ns = noms()

    def cle(n):
        j = get(GBIF + 'species/match?name=' + urllib.parse.quote(n)) or {}
        return str(j.get('speciesKey') or j.get('acceptedUsageKey') or j.get('usageKey') or '')
    with cf.ThreadPoolExecutor(6) as ex:
        cles = dict(zip(ns, ex.map(cle, ns)))
    res, totaux = {}, {}
    chiro = compte('FR', [734], '')[1].keys() | compte('CH', [734], '')[1].keys()
    par = {}
    for n, k in cles.items():
        par.setdefault(k, n)
    for k in chiro:
        par.setdefault(k, None)
    for g, tx in GROUPES.items():
        for p in PAYS:
            b = [compte(p, tx, x) for x in BANDES]
            t = [x[0] for x in b]
            totaux.setdefault(g, {})[p] = t + [t[0] - sum(t[1:])]
            for k in par:
                v = [x[1].get(k, 0) for x in b]
                if v[0]:
                    res.setdefault(k, {'g': g})[p] = v + [v[0] - sum(v[1:])]
            print(g, p, totaux[g][p], flush=True)
    for k in res:
        if not par[k]:
            par[k] = (get(GBIF + 'species/' + k) or {}).get('canonicalName') or k
    out = {'d': datetime.date.today().isoformat(), 'totaux': totaux,
           'esp': {par[k]: {'k': k, **res[k]} for k in sorted(res, key=lambda x: (res[x]['g'], par[x]))},
           'sans': sorted(n for n, k in cles.items() if k not in res)}
    json.dump(out, open(os.path.join(ROOT, 'tools', 'maille.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, separators=(',', ':'))
    print(len(out['esp']), 'espèces,', len(out['sans']), 'sans observation récente', flush=True)


if __name__ == '__main__':
    main()
