#!/usr/bin/env python3
"""Affût : prépare la liste « À voir ici » de chaque spot de France et de Suisse, pour le mois en cours,
ou pour le mois suivant à partir du 26.

Lancé le 26 de chaque mois par GitHub Actions (.github/workflows/voir.yml), ou à la main : python3 tools/voir.py
Sortie : voir/<lat>_<lon>.json, un fichier par carreau de spots, et voir/index.json (mois, date, avancement).
L'appli lit ces fichiers au lieu d'interroger GBIF à l'ouverture d'une fiche : la liste s'affiche tout de suite,
et reste disponible hors ligne. Pour un autre mois ou un autre rayon, elle interroge GBIF comme avant.

Mêmes règles que l'appli (speciesList dans index.html) : observations des 10 dernières années, licences CC0 et CC BY 4.0,
mois choisi et les deux mois voisins, rayon de 3 km, 30 oiseaux et 15 mammifères au plus. Trois précisions : position à 3 km près ou
mieux (ou non indiquée), « ici » ; publiée par commune ou par carré, de 3 à 10 km, « dans le secteur » (12 espèces au plus par groupe) ;
plus large, elle ne compte pas. Une espèce sensible n'est jamais donnée plus finement que sa maille officielle (MAILLE dans index.html) :
au-delà de 3 km elle passe « dans le secteur », au-delà de 10 km elle est retirée (seul le nombre est gardé). Les spots très proches (environ 500 m) partagent la même liste.

Format d'un carreau : {"v": 2, "m": mois (0 à 11), "r": 3, "d": date, "k": [clés GBIF], "l": [liste, ...], "s": {id du spot: n° de liste}}
Une liste : [total oiseaux, sensibles oiseaux, [n° de clé, nombre, ...], total mammifères, sensibles mammifères, [n° de clé, nombre, ...],
oiseaux du secteur [n° de clé, nombre, ...], mammifères du secteur [n° de clé, nombre, ...]]
Reprise : chaque emplacement terminé est noté dans .voir-cache/ (gardé d'un passage à l'autre par GitHub Actions). Un passage arrêté au milieu
d'un carreau, ou une demande sans réponse, ne fait donc plus rien recommencer.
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
WORKERS = int(os.environ.get('VOIR_WORKERS', '8'))
RADIUS, LIM_B, LIM_M, LIM_S, FORMAT = 3, 30, 15, 12, 2
CACHE = os.path.join(ROOT, '.voir-cache', 'reprise.json')
STEP = 0.005  # environ 500 m : les spots d'une même case partagent la liste du premier
START = time.time()
over = lambda: time.time() - START > BUDGET
SPECIES, LOCK = {}, threading.Lock()  # clé GBIF : (groupe 'o', 'm' ou '', maille en km si elle est sensible, sinon 0, nommée dans SENS)


DONE, STATS = {}, {'demandes': 0, 'attente': 0.0, 'refus': 0}  # emplacements déjà faits : résultat de query()


def reprise(month):
    """Relit ce que les passages précédents ont déjà fait pour ce mois."""
    try:
        j = json.load(open(CACHE, encoding='utf-8'))
        if j['m'] == month and j['v'] == FORMAT and (datetime.date.today() - datetime.date.fromisoformat(j['d'])).days < 20:
            DONE.update(j['c'])
            STATS['debut'] = j['d']
        SPECIES.update({k: tuple(x) for k, x in j['e'].items()})
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass


def garder(month):
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with LOCK:
        j = {'v': FORMAT, 'm': month, 'd': STATS.get('debut') or datetime.date.today().isoformat(), 'c': dict(DONE), 'e': {k: x for k, x in SPECIES.items() if x[1] != 99}}
    with open(CACHE + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(j, f, separators=(',', ':'))
    os.replace(CACHE + '.tmp', CACHE)


def get(url, tries=5):
    for i in range(tries):
        try:
            t0 = time.time()
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=90) as r:
                j = json.loads(r.read().decode('utf-8'))
            STATS['demandes'] += 1
            STATS['attente'] += time.time() - t0
            return j
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            STATS['refus'] += 1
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
    k = re.search(r'const MAILLE=\{(.*?)\};', html, re.S)
    if not k:
        sys.exit('Mailles officielles introuvables dans index.html')
    return set(re.findall(r"'([^']+)'", m.group(1))), {n: int(x) for n, x in re.findall(r"'([^']+)':(\d+)", k.group(1))}


SENS, MAILLE = sensitive()


def species(key):
    """Groupe et sensibilité d'une espèce, d'après le référentiel GBIF (une seule demande par espèce)."""
    with LOCK:
        if key in SPECIES:
            return SPECIES[key]
    j = get(GBIF + 'species/' + key) or {}
    g = {'Aves': 'o', 'Mammalia': 'm'}.get(j.get('class'), '')
    # Sans réponse de GBIF, l'espèce est traitée comme sensible : on ne publie pas ce qu'on n'a pas pu vérifier.
    n = j.get('canonicalName') or ''
    s = 99 if not j else MAILLE.get(n, 10) if n in SENS or j.get('order') == 'Chiroptera' else 0
    with LOCK:
        SPECIES[key] = (g, s, n in SENS)
    return SPECIES[key]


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
    fac = {f['field']: {c['name']: c['count'] for c in f['counts']} for f in j.get('facets') or []}
    moy = {}
    if j.get('count'):
        # GBIF ne sait pas filtrer « précise ou non indiquée » : on compte tout, puis on retire les positions larges.
        # La bande du milieu n'est demandée que s'il y a des positions larges.
        for bande in (f'{RADIUS * 1000},10000000', f'{RADIUS * 1000},10000'):
            w = get(GBIF + 'occurrence/search?' + urllib.parse.urlencode(q + [('coordinateUncertaintyInMeters', bande)]))
            if w is None:
                return None
            for f in w.get('facets') or []:
                for c in f['counts']:
                    if bande.endswith(',10000'):
                        if f['field'] == 'SPECIES_KEY':
                            moy[c['name']] = c['count']
                    elif c['name'] in fac.get(f['field'], {}):
                        fac[f['field']][c['name']] = max(0, fac[f['field']][c['name']] - c['count'])
            if not w.get('count'):
                break
    cls = fac.get('CLASS_KEY', {})
    out = {'o': [cls.get('212', 0), 0, [], []], 'm': [cls.get('359', 0), 0, [], []]}
    lim = {'o': LIM_B, 'm': LIM_M}
    esp = {k: n for k, n in fac.get('SPECIES_KEY', {}).items() if n > 0}
    # comme dans l'appli : les (limite + 12) premières de leur groupe
    seen = {'o': 0, 'm': 0}
    for k, n in sorted(esp.items(), key=lambda x: -x[1]):
        g, s, u = species(k)
        if g not in out or seen[g] >= lim[g] + 12:
            continue
        seen[g] += 1
        if s > 10:
            out[g][1] += 1
        elif s > RADIUS:
            out[g][3].append((k, n, u))
        elif len(out[g][2]) < lim[g]:
            out[g][2].append((k, n))
    for k, n in sorted(moy.items(), key=lambda x: -x[1])[:80]:
        g, s, u = species(k)
        if g in out and k not in esp:
            if s > 10:
                out[g][1] += 1
            else:
                out[g][3].append((k, n, u))
    for g in out:
        out[g][3] = [(k, n) for k, n, u in sorted(out[g][3], key=lambda x: (not x[2], -x[1]))[:LIM_S]]
    return out


def tile(name, month, pool):
    rows = json.load(open(os.path.join(SPOTS, name + '.json'), encoding='utf-8'))
    groups = {}
    for r in rows:
        groups.setdefault((round(r[2] / STEP), round(r[3] / (STEP * 1.4))), []).append(r)
    cells = list(groups.values())
    clef = lambda c: f'{c[0][2]:.5f},{c[0][3]:.5f}'

    def un(c):
        k = clef(c)
        if k not in DONE and not over():
            r = query(c[0][2], c[0][3], month)
            if r is not None:
                with LOCK:
                    DONE[k] = r
        return DONE.get(k)

    for lot in range(0, len(cells), 100):
        list(pool.map(un, cells[lot:lot + 100]))
        garder(month)
    res = list(pool.map(un, cells))  # deuxième essai pour les demandes restées sans réponse
    if any(r is None for r in res):
        garder(month)
        return None, sum(r is not None for r in res)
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
        entry = [r['o'][0], r['o'][1], pack(r['o'][2]), r['m'][0], r['m'][1], pack(r['m'][2]), pack(r['o'][3]), pack(r['m'][3])]
        sig = json.dumps(entry)
        if sig not in lidx:
            lidx[sig] = len(lists)
            lists.append(entry)
        for row in cell:
            spots[row[0]] = lidx[sig]
    return {'v': FORMAT, 'm': month, 'r': RADIUS, 'd': datetime.date.today().isoformat(), 'k': keys, 'l': lists, 's': spots}, len(cells)


def main():
    os.makedirs(OUT, exist_ok=True)
    # à partir du 26, le robot prépare le mois suivant : il lui faut une quinzaine d'heures, et l'appli accepte déjà ces listes (vrMois)
    jour = datetime.date.today()
    month = int(os.environ['VOIR_MOIS']) - 1 if os.environ.get('VOIR_MOIS') else (jour.month - 1 + (jour.day >= 26)) % 12
    tiles = [k for k, n in sorted(json.load(open(os.path.join(SPOTS, 'index.json'), encoding='utf-8'))['t'].items(), key=lambda x: -x[1]) if n]
    todo, tag = [], (month, datetime.date.today().year)
    for t in tiles:
        p = os.path.join(OUT, t + '.json')
        try:
            j = json.load(open(p, encoding='utf-8'))
            if j.get('v') == FORMAT and j.get('m') == month and int(j.get('d', '0')[:4]) in (tag[1], tag[1] - 1) and \
                    (datetime.date.today() - datetime.date.fromisoformat(j['d'])).days < 60 and not os.environ.get('VOIR_TOUT'):
                continue
        except (OSError, ValueError, KeyError):
            pass
        todo.append(t)
    print(f'{len(todo)} carreaux à faire sur {len(tiles)}, mois {month + 1}', flush=True)
    reprise(month)
    print(f'{len(DONE)} emplacements repris', flush=True)
    fail = []
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        for i, t in enumerate(todo):
            if over():
                fail += todo[i:]
                break
            data, n = tile(t, month, pool)
            if data is None:
                fail.append(t)
                print(f'{t} : incomplet, {n} emplacements gardés pour la suite', flush=True)
                continue
            with open(os.path.join(OUT, t + '.json'), 'w', encoding='utf-8') as f:
                json.dump(data, f, separators=(',', ':'))
            print(f"{t} : {len(data['s'])} spots, {n} demandes, {len(data['l'])} listes ({(time.time() - START) / 60:.0f} min)", flush=True)
    ok = [t for t in tiles if t not in fail and os.path.exists(os.path.join(OUT, t + '.json'))]
    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump({'m': month, 'd': datetime.date.today().isoformat(), 'r': RADIUS, 'src': 'GBIF.org (CC0 et CC BY 4.0)', 't': ok, 'reste': len(fail)}, f, separators=(',', ':'))
    garder(month)
    print(f"{STATS['demandes']} demandes, {STATS['attente'] / max(1, STATS['demandes']):.1f} s en moyenne, {STATS['refus']} refus ou pannes, {len(DONE)} emplacements faits", flush=True)
    print(f'{len(ok)} carreaux prêts, {len(fail)} à refaire, {len(SPECIES)} espèces', flush=True)
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            f.write('suite=' + ('oui' if fail else 'non') + '\n')


if __name__ == '__main__':
    main()
