#!/usr/bin/env python3
"""Affût : sentiers balisés qui passent à côté des spots (France et Suisse), d'après OpenStreetMap.

Demandé par Disc0d0g le 29/12/2026. Lancé le 1er du mois par GitHub Actions (.github/workflows/rando.yml), qui relance la suite jusqu'à 4 passages.
Pour chaque spot de spots/, on cherche les itinéraires de randonnée qui ont un nom et qui passent à moins de 300 m.
Sortie : rando/<carreau>.json = {"r": {id: [nom, numéro, réseau, km, lien, ffr]}, "s": {spot: [ids]}} et rando/index.json.
  réseau : i international, n national, r régional, l local ; ffr : 1 pour les GR et GR de Pays.
tools/rando-sites.json = {carreau: [adresses des pages de tous ses sentiers, proches d'un spot ou non]}, lu par liens.py : l'appli
peut ouvrir n'importe quel sentier depuis la carte, il faut donc savoir lesquels de ces liens sont morts.
Les tracés des GR appartiennent à la Fédération française de randonnée : l'appli les nomme et renvoie vers mongr.fr,
sans jamais les dessiner. Données © les contributeurs d'OpenStreetMap, licence ODbL.
"""
import datetime, json, math, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spots as S

OUT = os.path.join(S.ROOT, 'rando')
SITES = os.path.join(S.ROOT, 'tools', 'rando-sites.json')
FRESH_DAYS = 25
METHODE = 3   # à augmenter quand la recherche change : tous les carreaux sont alors refaits
RAYON = 300   # mètres
MAXI = 8      # sentiers gardés par spot
# Mêmes règles que RDFFR, RDREF et RDOP dans index.html : à changer aux deux endroits.
GR = re.compile(r'\bGRP?\b|\bGRP?[\s-]?T?\d|grandes? randonn|(chemin|sentier) des douaniers', re.I)
GREF = re.compile(r'\bGRP\b|\bGRP?[\s-]?T?\d|\bGR\s+(de\s+)?pays', re.I)
FFR = re.compile(r'\bFFRP?\b|FFRandonn|mongr\.fr|f[ée]d[ée]ration fran[çc]aise de (la )?randonn', re.I)
RES = {'iwn': 'i', 'nwn': 'n', 'rwn': 'r', 'lwn': 'l'}
ORD = {'l': 0, 'r': 1, 'n': 2, 'i': 3}


def km(t):
    m = re.match(r'\s*(\d+(?:[.,]\d+)?)\s*(km)?\s*$', str(t.get('distance', '')))
    v = float(m.group(1).replace(',', '.')) if m else 0
    try:
        c = float(t.get('_len') or 0) / 1000
    except ValueError:
        c = 0
    if not v or (c and (v > 4 * c or v < c / 4)):   # distance notée en mètres ou fausse : on garde la longueur calculée
        v = c
    return round(v, 1) if 0 < v < 5000 else 0


def sentier(e):
    t = e.get('tags') or {}
    if t.get('state') in ('proposed', 'disused', 'abandoned') or t.get('disused') == 'yes':
        return None
    nom = ' '.join((t.get('name:fr') or t.get('name') or '').split())[:110]
    if not nom or 'fixme' in nom.lower() or nom.endswith('?'):   # nom pas encore rempli par les contributeurs
        return None
    ref = ' '.join(str(t.get('ref', '')).split())[:14]
    web = next((t[k].strip() for k in ('website', 'url', 'contact:website') if t.get(k, '').strip().startswith('http')), '')
    op = ' '.join(str(t.get(k, '')) for k in ('operator', 'brand', 'operator:short', 'website', 'url'))
    ffr = bool(GREF.search(ref) or GR.search(nom) or FFR.search(op)) and 'schweizmobil' not in web
    return [nom, ref, RES.get(t.get('network'), 'l'), km(t), web if len(web) < 260 else '', 1 if ffr else 0]


def coins(k):
    la, lo = map(int, k.split('_'))
    return la, lo


def demande(ks):
    """Tous les sentiers de quelques carreaux voisins en une requête : d'abord leurs étiquettes et leur longueur entière,
    puis leur tracé dans la zone. La distance aux spots se calcule ici. Le serveur fait attendre environ deux minutes entre
    deux requêtes venues de GitHub : c'est leur nombre qui compte, pas leur taille."""
    c = [coins(k) for k in ks]
    bb = (f'{min(a for a, _ in c) - .01:.2f},{min(o for _, o in c) - .01:.2f},'
          f'{max(a for a, _ in c) + 1.01:.2f},{max(o for _, o in c) + 1.01:.2f}')
    els = S.run(f'[out:json][timeout:170];rel["route"~"^(hiking|foot)$"]["name"]({bb})->.r;'
                f'.r out count;.r convert rel ::id=id(),::=::,_len=length();out;.r out skel geom({bb});', 200)
    if not els or els[0].get('type') != 'count':
        return None
    n = int(els[0]['tags']['total'])
    infos = {e['id']: e for e in els[1:] if e['type'] == 'rel'}
    traces = {e['id']: e for e in els[1:] if e['type'] == 'relation'}
    return (infos, traces) if len(infos) == len(traces) == n else None   # réponse coupée : à refaire


def lignes(e):
    """Tracé d'un sentier : listes de points (lat, lon), coupées quand on sort du carreau."""
    for m in e.get('members', []):
        if m.get('type') != 'way':
            continue
        cur = []
        for q in m.get('geometry') or []:
            if q:
                cur.append((q['lat'], q['lon']))
            elif cur:
                yield cur
                cur = []
        if cur:
            yield cur


def passe(la, lo, ls):
    """Vrai si une des lignes passe à moins de RAYON mètres du point (plan local, assez juste à cette échelle)."""
    ky, kx = 111195.0, 111195.0 * math.cos(math.radians(la))
    dla, dlo = RAYON / ky, RAYON / kx
    for (b0, b1, b2, b3), pts in ls:
        if la < b0 - dla or la > b2 + dla or lo < b1 - dlo or lo > b3 + dlo:
            continue
        x0 = y0 = None
        for a, o in pts:
            x, y = (o - lo) * kx, (a - la) * ky
            if x0 is None:
                d = math.hypot(x, y)
            else:
                dx, dy = x - x0, y - y0
                l2 = dx * dx + dy * dy
                u = max(0.0, min(1.0, -(x0 * dx + y0 * dy) / l2)) if l2 else 0.0
                d = math.hypot(x0 + u * dx, y0 + u * dy)
            if d <= RAYON:
                return True
            x0, y0 = x, y
    return False


def carreau(k, res, counts, dates, sites, today):
    """Range les sentiers proches de chaque spot du carreau dans rando/<carreau>.json."""
    infos, traces = res
    rows = json.load(open(os.path.join(S.OUT, k + '.json'), encoding='utf-8'))
    la, lo = coins(k)
    bons = []
    for d in infos:
        x = sentier(infos[d])
        if not x:
            continue
        ls = []
        for l in lignes(traces[d]):
            b = (min(p[0] for p in l), min(p[1] for p in l), max(p[0] for p in l), max(p[1] for p in l))
            if b[2] > la - .01 and b[0] < la + 1.01 and b[3] > lo - .01 and b[1] < lo + 1.01:
                ls.append((b, l))
        if ls:
            bons.append((d, x, ls))
    bons.sort(key=lambda b: (ORD[b[1][2]], b[1][3] or 9999, b[0]))
    rel, par = {}, {}
    for r in rows:
        vus, ids = set(), []
        for d, x, ls in bons:
            cle = (x[0].lower(), x[1])   # même sentier découpé en morceaux : une seule ligne
            if cle in vus or not passe(r[2], r[3], ls):
                continue
            vus.add(cle)
            rel[str(d)] = x
            ids.append(d)
            if len(ids) == MAXI:
                break
        if ids:
            par[r[0]] = ids
    path = os.path.join(OUT, k + '.json')
    if par:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({'r': {d: rel[d] for d in sorted(rel, key=int)}, 's': dict(sorted(par.items()))}, f, ensure_ascii=False, separators=(',', ':'))
    elif os.path.exists(path):
        os.remove(path)
    sites[k] = sorted({x[4] for _, x, _ in bons if x[4]})
    counts[k], dates[k] = len(par), today.isoformat()
    print(f'{k} : {len(rows)} spots, {len(par)} avec un sentier, {len(rel)} sentiers', flush=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    idxs = json.load(open(os.path.join(S.OUT, 'index.json'), encoding='utf-8'))['t']
    try:
        old = json.load(open(os.path.join(OUT, 'index.json'), encoding='utf-8'))
    except (OSError, ValueError):
        old = {}
    counts, dates = dict(old.get('t', {})), dict(old.get('u', {})) if old.get('m') == METHODE else {}
    try:
        sites = json.load(open(SITES, encoding='utf-8'))
    except (OSError, ValueError):
        sites = {}
    today = datetime.date.today()
    fresh = lambda k: k in dates and (today - datetime.date.fromisoformat(dates[k])).days < FRESH_DAYS
    todo = sorted((k for k, n in idxs.items() if n and not fresh(k)), key=lambda k: dates.get(k, ''))
    print(f'{len(todo)} carreaux à faire', flush=True)
    err = []
    blocs = {}
    for k in todo:
        la, lo = coins(k)
        blocs.setdefault((la // 2, lo // 2), []).append(k)
    suite = [ks for _, ks in sorted(blocs.items(), key=lambda b: min(dates.get(k, '') for k in b[1]))]
    rates = 0
    while suite:
        if S.over() or rates >= 4:
            print('Temps écoulé ou serveur en panne : la suite au prochain passage', flush=True)
            break
        ks = suite.pop(0)
        res = demande(ks)
        rates = 0 if res else rates + 1
        time.sleep(1 if res else 60)
        if res:
            for k in ks:
                carreau(k, res, counts, dates, sites, today)
        elif len(ks) > 1:   # réponse trop grosse ou coupée : un carreau à la fois
            print(f'{" ".join(ks)} : échec, repris un par un', flush=True)
            suite += [[k] for k in ks]
        else:
            print(f'{ks[0]} : échec, ancienne version gardée', flush=True)
            err.append(ks[0])
    keep = {k for k, n in idxs.items() if n}
    reste = len([k for k in keep if k not in dates])
    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump({'d': today.isoformat(), 'm': METHODE, 'src': 'OpenStreetMap (ODbL)', 't': {k: v for k, v in sorted(counts.items()) if k in keep},
                   'u': {k: v for k, v in sorted(dates.items()) if k in keep}, 'err': err, 'reste': reste}, f, ensure_ascii=False, separators=(',', ':'))
    with open(SITES, 'w', encoding='utf-8') as f:
        json.dump({k: sites[k] for k in sorted(sites) if k in keep}, f, ensure_ascii=False, indent=0)
    print(f'{sum(counts.values())} spots avec un sentier balisé, {len(err)} carreaux en échec, {reste} jamais faits', flush=True)
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            f.write(f"suite={'oui' if suite or err or reste else 'non'}\n")


if __name__ == '__main__':
    main()
