#!/usr/bin/env python3
"""Affût : prépare la liste « À voir ici » de chaque spot de France et de Suisse, pour le mois en cours.

Lancé chaque mois par GitHub Actions (.github/workflows/voir.yml), ou à la main : python3 tools/voir.py
Sortie : voir/<lat>_<lon>.json, un fichier par carreau de spots, et voir/index.json (mois, date, avancement).
L'appli lit ces fichiers au lieu d'interroger GBIF à l'ouverture d'une fiche : la liste s'affiche tout de suite,
et reste disponible hors ligne. Pour un autre mois ou un autre rayon, elle interroge GBIF comme avant.

Mêmes règles que l'appli (speciesList dans index.html) : observations des 10 dernières années, licences CC0 et CC BY 4.0,
mois choisi et les deux mois voisins, rayon de 3 km, 30 oiseaux et 15 mammifères au plus, espèces sensibles retirées
(seul leur nombre est gardé). Les spots très proches (environ 500 m) partagent la même liste.

Format d'un carreau : {"m": mois (0 à 11), "r": 3, "d": date, "k": [clés GBIF], "l": [liste, ...], "s": {id du spot: n° de liste}}
Une liste : [total oiseaux, sensibles oiseaux, [n° de clé, nombre, ...], total mammifères, sensibles mammifères, [n° de clé, nombre, ...]]
Données : GBIF.org et ses fournisseurs de données.
"""
import concurrent.futures as cf
import datetime
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPOTS, OUT = os.path.join(ROOT, 'spots'), os.path.join(ROOT, 'voir')
GBIF = 'https://api.gbif.org/v1/'
UA = 'Affut-voir/1.0 (+https://disc0d0g.github.io/affut/)'
BUDGET = float(os.environ.get('VOIR_BUDGET_MIN', '150')) * 60
WORKERS = int(os.environ.get('VOIR_WORKERS', '5'))
RADIUS, LIM_B, LIM_M = 3, 30, 15
STEP = 0.005  # environ 500 m : les spots d'une même case partagent la liste du premier
START = time.time()
over = lambda: time.time() - START > BUDGET
SPECIES, LOCK = {}, threading.Lock()  # clé GBIF : (groupe 'o', 'm' ou '', sensible)


def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=90) as r:
                return json.loads(r.read().decode('utf-8'))
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            if i == tries - 1:
                print('  échec', url[:150], e, flush=True)
                return None
            time.sleep((20 if getattr(e, 'code', 0) == 429 else 3) * (i + 1))


def sensitive():
    """Noms des espèces sensibles, repris de index.html (const SENS) pour rester identiques à ceux de l'appli."""
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r'const SENS=new Set\((\[.*?\])\);', html, re.S)
    if not m:
        sys.exit('Liste des espèces sensibles introuvable dans index.html')
    return set(re.findall(r"'([^']+)'", m.group(1)))


SENS = sensitive()


def species(key):
    """Groupe et sensibilité d'une espèce, d'après le référentiel GBIF (une seule demande par espèce)."""
    with LOCK:
        if key in SPECIES:
            return SPECIES[key]
    j = get(GBIF + 'species/' + key) or {}
    g = {'Aves': 'o', 'Mammalia': 'm'}.get(j.get('class'), '')
    # Sans réponse de GBIF, l'espèce est traitée comme sensible : on ne publie pas ce qu'on n'a pas pu vérifier.
    s = not j or (j.get('canonicalName') or '') in SENS or j.get('order') == 'Chiroptera'
    with LOCK:
        SPECIES[key] = (g, s)
    return g, s


def query(lat, lng, month):
    y = datetime.date.today().year
    q = [('geoDistance', f'{lat:.5f},{lng:.5f},{RADIUS}km'), ('taxonKey', 212), ('taxonKey', 359),
         ('license', 'CC0_1_0'), ('license', 'CC_BY_4_0'), ('occurrenceStatus', 'PRESENT'),
         ('hasGeospatialIssue', 'false'), ('year', f'{y - 10},{y}'), ('limit', 0)]
    q += [('month', (month + d) % 12 + 1) for d in (-1, 0, 1)]
    q += [('facet', 'speciesKey'), ('facet', 'classKey'), ('facetLimit', 400)]
    j = get(GBIF + 'occurrence/search?' + urllib.parse.urlencode(q))
    if j is None:
        return None
    fac = {f['field']: f['counts'] for f in j.get('facets') or []}
    cls = {c['name']: c['count'] for c in fac.get('CLASS_KEY', [])}
    out = {'o': [cls.get('212', 0), 0, []], 'm': [cls.get('359', 0), 0, []]}
    lim = {'o': LIM_B, 'm': LIM_M}
    # comme dans l'appli : les espèces sensibles comptent parmi les (limite + 12) premières de leur groupe
    seen = {'o': 0, 'm': 0}
    for c in fac.get('SPECIES_KEY', []):
        g, s = species(c['name'])
        if g not in out or seen[g] >= lim[g] + 12:
            continue
        seen[g] += 1
        if s:
            out[g][1] += 1
        elif len(out[g][2]) < lim[g]:
            out[g][2].append((c['name'], c['count']))
    return out


def tile(name, month, pool):
    rows = json.load(open(os.path.join(SPOTS, name + '.json'), encoding='utf-8'))
    groups = {}
    for r in rows:
        groups.setdefault((round(r[2] / STEP), round(r[3] / (STEP * 1.4))), []).append(r)
    cells = list(groups.values())
    res = list(pool.map(lambda c: None if over() else query(c[0][2], c[0][3], month), cells))
    if any(r is None for r in res):
        return None, len(cells)
    keys, kidx, lists, lidx, spots = [], {}, [], {}, {}

    def pack(pairs):
        flat = []
        for k, n in pairs:
            if k not in kidx:
                kidx[k] = len(keys)
                keys.append(int(k))
            flat += [kidx[k], n]
        return flat

    for cell, r in zip(cells, res):
        entry = [r['o'][0], r['o'][1], pack(r['o'][2]), r['m'][0], r['m'][1], pack(r['m'][2])]
        sig = json.dumps(entry)
        if sig not in lidx:
            lidx[sig] = len(lists)
            lists.append(entry)
        for row in cell:
            spots[row[0]] = lidx[sig]
    return {'m': month, 'r': RADIUS, 'd': datetime.date.today().isoformat(), 'k': keys, 'l': lists, 's': spots}, len(cells)


def main():
    os.makedirs(OUT, exist_ok=True)
    month = int(os.environ['VOIR_MOIS']) - 1 if os.environ.get('VOIR_MOIS') else datetime.date.today().month - 1
    tiles = [k for k, n in sorted(json.load(open(os.path.join(SPOTS, 'index.json'), encoding='utf-8'))['t'].items(), key=lambda x: -x[1]) if n]
    todo, tag = [], (month, datetime.date.today().year)
    for t in tiles:
        p = os.path.join(OUT, t + '.json')
        try:
            j = json.load(open(p, encoding='utf-8'))
            if j.get('m') == month and int(j.get('d', '0')[:4]) in (tag[1], tag[1] - 1) and \
                    (datetime.date.today() - datetime.date.fromisoformat(j['d'])).days < 60 and not os.environ.get('VOIR_TOUT'):
                continue
        except (OSError, ValueError, KeyError):
            pass
        todo.append(t)
    print(f'{len(todo)} carreaux à faire sur {len(tiles)}, mois {month + 1}', flush=True)
    fail = []
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        for i, t in enumerate(todo):
            if over():
                fail += todo[i:]
                break
            data, n = tile(t, month, pool)
            if data is None:
                fail.append(t)
                print(f'{t} : incomplet, à refaire', flush=True)
                continue
            with open(os.path.join(OUT, t + '.json'), 'w', encoding='utf-8') as f:
                json.dump(data, f, separators=(',', ':'))
            print(f"{t} : {len(data['s'])} spots, {n} demandes, {len(data['l'])} listes ({(time.time() - START) / 60:.0f} min)", flush=True)
    ok = [t for t in tiles if t not in fail and os.path.exists(os.path.join(OUT, t + '.json'))]
    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump({'m': month, 'd': datetime.date.today().isoformat(), 'r': RADIUS, 'src': 'GBIF.org (CC0 et CC BY 4.0)', 't': ok, 'reste': len(fail)}, f, separators=(',', ':'))
    print(f'{len(ok)} carreaux prêts, {len(fail)} à refaire, {len(SPECIES)} espèces', flush=True)
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            f.write('suite=' + ('oui' if fail else 'non') + '\n')


if __name__ == '__main__':
    main()
