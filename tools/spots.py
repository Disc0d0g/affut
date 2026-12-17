#!/usr/bin/env python3
"""Affût : prépare les spots d'OpenStreetMap par carreaux de 1 degré pour la France et la Suisse.

Lancé chaque semaine par GitHub Actions (chaque carreau est refait au bout de 25 jours ; un passage s'arrête après 100 minutes et relance la suite, 4 passages au plus) (.github/workflows/spots.yml), ou à la main : python3 tools/spots.py
Sortie : spots/<lat>_<lon>.json (une ligne par spot, même format que la recherche en direct de l'appli)
et spots/index.json (date du relevé et nombre de spots par carreau, y compris les carreaux vides).
Données © les contributeurs d'OpenStreetMap, licence ODbL.
"""
import datetime, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
import socket

# Certains passages GitHub n'ont pas de réseau IPv6 (« Network is unreachable ») : on garde l'IPv4 quand il existe.
_gai = socket.getaddrinfo


def _gai4(host, *a, **k):
    r = _gai(host, *a, **k)
    v4 = [x for x in r if x[0] == socket.AF_INET]
    return v4 or r


socket.getaddrinfo = _gai4

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'spots')
SERVERS = ['https://overpass-api.de/api/interpreter',
           'https://overpass.private.coffee/api/interpreter',
           'https://overpass.kumi.systems/api/interpreter']
UA = 'Affut-spots/1.0 (+https://disc0d0g.github.io/affut/)'
STATUS = 'https://overpass-api.de/api/status'
BUDGET = float(os.environ.get('SPOTS_BUDGET_MIN', '100')) * 60  # au-delà, on s'arrête : le relevé suivant reprend
FRESH_DAYS = 25  # un carreau relevé depuis moins longtemps n'est pas refait
START = time.time()
over = lambda: time.time() - START > BUDGET
KEEP = ['name', 'description', 'operator', 'opening_hours', 'wheelchair', 'access', 'website', 'url', 'board:title',
        'subject', 'building', 'shelter', 'ele', 'height', 'fee', 'inscription', 'wikipedia', 'wikidata', 'panoramax',
        'image', 'wikimedia_commons']


def polygons():
    """Contours de la France et de la Suisse, repris de index.html pour rester identiques à ceux de l'appli."""
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    out = []
    for name in ('FR_POLY', 'CH_POLY'):
        m = re.search(r'const ' + name + r'=(\[\[.*?\]\]);', html)
        if not m:
            sys.exit('Contour introuvable dans index.html : ' + name)
        out.append(json.loads(m.group(1)))
    return out


def in_poly(x, y, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def covered(lat, lng, polys):
    return any(in_poly(lng, lat, p) for p in polys) or (41.3 < lat < 43.1 and 8.5 < lng < 9.6)


def tile_wanted(la, lo, polys):
    n = 8
    for a in range(n + 1):
        for b in range(n + 1):
            if covered(la + a / n, lo + b / n, polys):
                return True
    return any(la <= y <= la + 1 and lo <= x <= lo + 1 for p in polys for x, y in p)


def wait_slot():
    """overpass-api.de donne 2 créneaux par adresse : on attend qu'un créneau soit libre au lieu de se faire refuser (502 ou 429)."""
    for _ in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(STATUS, headers={'User-Agent': UA}), timeout=20) as r:
                txt = r.read().decode('utf-8', 'replace')
        except (urllib.error.URLError, TimeoutError, OSError):
            return
        waits = [int(x) for x in re.findall(r'in (\d+) seconds', txt)]
        if 'available now' in txt or not waits:
            return
        time.sleep(min(max(min(waits), 1), 120) + 1)


def ask(url, data, timeout):
    req = urllib.request.Request(url, data=data, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode('utf-8', 'replace')
    try:
        j = json.loads(raw)
    except ValueError:
        raise ValueError('pas du JSON : ' + ' '.join(raw[:160].split()))
    if 'elements' not in j or j.get('remark', '').startswith('runtime error'):
        raise ValueError('réponse incomplète : ' + str(j.get('remark', ''))[:160])
    return j['elements']


def query(la, lo):
    """Le serveur principal jusqu'à 4 fois en respectant ses créneaux, puis les deux autres une fois.
    En cas d'échec, le carreau garde son ancienne version et sera refait au prochain passage."""
    bb = f'{la},{lo},{la + 1},{lo + 1}'
    q = (f'[out:json][timeout:120];('
         f'nwr["leisure"="bird_hide"]({bb});'
         f'nwr["man_made"="tower"]["tower:type"="observation"]({bb});'
         f'nwr["tourism"="information"]["board_type"~"nature|wildlife"]({bb});'
         f');out center tags;')
    data = urllib.parse.urlencode({'data': q}).encode()
    for url in [SERVERS[0]] * 4 + SERVERS[1:]:
        if over():
            return None
        if url == SERVERS[0]:
            wait_slot()
        try:
            return ask(url, data, 150)
        except urllib.error.HTTPError as e:
            print(f'  {url} : HTTP {e.code}', flush=True)
            time.sleep(30)
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as e:
            print(f'  {url} : {e}', flush=True)
            time.sleep(10)
    return None


def row(e):
    g = e.get('tags') or {}
    t = {k: str(g[k])[:300] for k in KEEP if g.get(k)}
    if not t.get('name') and g.get('name:fr'):
        t['name'] = g['name:fr']
    cat = 'h' if g.get('leisure') == 'bird_hide' else 't' if g.get('man_made') == 'tower' else 'b'
    lat = e.get('lat', (e.get('center') or {}).get('lat'))
    lng = e.get('lon', (e.get('center') or {}).get('lon'))
    if lat is None:
        return None
    if cat == 'b' and not t.get('name') and not t.get('description') and not t.get('board:title'):
        return None
    return [e['type'][0] + str(e['id']), cat, round(lat, 5), round(lng, 5), t]


def main():
    polys = polygons()
    os.makedirs(OUT, exist_ok=True)
    old = {}
    try:
        old = json.load(open(os.path.join(OUT, 'index.json'), encoding='utf-8'))
    except (OSError, ValueError):
        pass
    counts, dates = dict(old.get('t', {})), dict(old.get('u', {}))
    for k in counts:
        dates.setdefault(k, old.get('d', '2000-01-01'))
    today = datetime.date.today()
    tiles = [(la, lo) for la in range(41, 52) for lo in range(-6, 11) if tile_wanted(la, lo, polys)]
    fresh = lambda k: k in dates and (today - datetime.date.fromisoformat(dates[k])).days < FRESH_DAYS
    todo = sorted((t for t in tiles if not fresh(f'{t[0]}_{t[1]}')), key=lambda t: dates.get(f'{t[0]}_{t[1]}', ''))
    print(f'{len(tiles)} carreaux, {len(todo)} à relever', flush=True)
    err, done = [], 0
    for la, lo in todo:
        if over():
            print('Temps écoulé : la suite au prochain relevé', flush=True)
            break
        k = f'{la}_{lo}'
        els = query(la, lo)
        if els is None:
            print(f'{k} : échec, ancienne version gardée', flush=True)
            err.append(k)
            continue
        rows, seen = [], set()
        for e in els:
            r = row(e)
            if r and r[0] not in seen and la <= r[2] < la + 1 and lo <= r[3] < lo + 1:
                seen.add(r[0])
                rows.append(r)
        rows.sort(key=lambda r: r[0])
        path = os.path.join(OUT, k + '.json')
        if rows:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(rows, f, ensure_ascii=False, separators=(',', ':'))
        elif os.path.exists(path):
            os.remove(path)
        counts[k], dates[k] = len(rows), today.isoformat()
        done += 1
        print(f'{k} : {len(rows)} spots', flush=True)
        time.sleep(2)
    keep = {f'{la}_{lo}' for la, lo in tiles}
    idx = {'d': today.isoformat(), 'src': 'OpenStreetMap (ODbL)',
           't': {k: v for k, v in sorted(counts.items()) if k in keep},
           'u': {k: v for k, v in sorted(dates.items()) if k in keep},
           'err': err, 'reste': len(keep - set(counts))}
    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(idx, f, ensure_ascii=False, separators=(',', ':'))
    print(f'{done} carreaux relevés, {len(err)} en échec, {idx["reste"]} jamais relevés, {sum(idx["t"].values())} spots en tout', flush=True)
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            f.write(f"suite={'oui' if err or idx['reste'] or over() else 'non'}\n")


if __name__ == '__main__':
    main()
