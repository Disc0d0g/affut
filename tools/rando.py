#!/usr/bin/env python3
"""Affût : sentiers balisés qui passent à côté des spots (France et Suisse), d'après OpenStreetMap.

Demandé par Disc0d0g le 29/12/2026. Lancé le 1er du mois par GitHub Actions (.github/workflows/rando.yml).
Pour chaque spot de spots/, on cherche les itinéraires de randonnée qui ont un nom et qui passent à moins de 300 m.
Sortie : rando/<carreau>.json = {"r": {id: [nom, numéro, réseau, km, lien, ffr]}, "s": {spot: [ids]}} et rando/index.json.
  réseau : i international, n national, r régional, l local ; ffr : 1 pour les GR et GR de Pays.
Les tracés des GR appartiennent à la Fédération française de randonnée : l'appli les nomme et renvoie vers mongr.fr,
sans jamais les dessiner. Données © les contributeurs d'OpenStreetMap, licence ODbL.
"""
import datetime, json, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spots as S

OUT = os.path.join(S.ROOT, 'rando')
FRESH_DAYS = 25
PAQUET = 40   # spots par requête
RAYON = 300   # mètres
MAXI = 8      # sentiers gardés par spot
GR = re.compile(r'^\s*(GRP?\s?®|GRP?\s?\d|GRP\b|GR\s+de\s+Pays|Grande Randonnée)', re.I)
DOUANE = re.compile(r'(chemin|sentier) des douaniers', re.I)
FFR = re.compile(r'\bFFRP?\b|FFRandonn|f[ée]d[ée]ration fran[çc]aise de (la )?randonn', re.I)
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
    if not nom:
        return None
    ref = ' '.join(str(t.get('ref', '')).split())[:14]
    web = next((t[k].strip() for k in ('website', 'url', 'contact:website') if t.get(k, '').strip().startswith('http')), '')
    op = ' '.join(str(t.get(k, '')) for k in ('operator', 'brand', 'operator:short'))
    ffr = bool(GR.match(ref) or GR.match(nom) or FFR.search(op) or DOUANE.search(nom)) and 'schweizmobil' not in web
    return [nom, ref, RES.get(t.get('network'), 'l'), km(t), web if len(web) < 260 else '', 1 if ffr else 0]


def demande(rows):
    q = '[out:json][timeout:170];' + ''.join(
        f'way(around:{RAYON},{r[2]},{r[3]})[highway]->.w;'
        f'rel(bw.w)["route"~"^(hiking|foot)$"]["name"]->.r;.r out count;.r convert rel ::id=id(),::=::,_len=length();out;' for r in rows)
    els = S.run(q, 200)
    if els is None:
        return None
    out, cur = [], None
    for e in els:
        if e['type'] == 'count':
            cur = []
            out.append(cur)
        elif cur is not None:
            cur.append(e)
    return out if len(out) == len(rows) else None


def main():
    os.makedirs(OUT, exist_ok=True)
    idxs = json.load(open(os.path.join(S.OUT, 'index.json'), encoding='utf-8'))['t']
    try:
        old = json.load(open(os.path.join(OUT, 'index.json'), encoding='utf-8'))
    except (OSError, ValueError):
        old = {}
    counts, dates = dict(old.get('t', {})), dict(old.get('u', {}))
    today = datetime.date.today()
    fresh = lambda k: k in dates and (today - datetime.date.fromisoformat(dates[k])).days < FRESH_DAYS
    todo = sorted((k for k, n in idxs.items() if n and not fresh(k)), key=lambda k: dates.get(k, ''))
    print(f'{len(todo)} carreaux à faire', flush=True)
    err = []
    for k in todo:
        if S.over():
            print('Temps écoulé : la suite au prochain passage', flush=True)
            break
        rows = json.load(open(os.path.join(S.OUT, k + '.json'), encoding='utf-8'))
        rel, par, ko = {}, {}, False
        for i in range(0, len(rows), PAQUET):
            lot = rows[i:i + PAQUET]
            res = demande(lot)
            if res is None:
                ko = True
                break
            for r, els in zip(lot, res):
                vus, ids = set(), []
                for e in els:
                    x = sentier(e)
                    if not x:
                        continue
                    cle = (x[0].lower(), x[1])   # même sentier découpé en morceaux : une seule ligne
                    if cle in vus:
                        continue
                    vus.add(cle)
                    rel[str(e['id'])] = x
                    ids.append(e['id'])
                ids.sort(key=lambda d: (ORD[rel[str(d)][2]], rel[str(d)][3] or 9999))
                if ids:
                    par[r[0]] = ids[:MAXI]
            time.sleep(1)
        if ko:
            print(f'{k} : échec, ancienne version gardée', flush=True)
            err.append(k)
            continue
        path = os.path.join(OUT, k + '.json')
        used = {str(d) for v in par.values() for d in v}
        if par:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump({'r': {d: rel[d] for d in sorted(used, key=int)}, 's': dict(sorted(par.items()))}, f, ensure_ascii=False, separators=(',', ':'))
        elif os.path.exists(path):
            os.remove(path)
        counts[k], dates[k] = len(par), today.isoformat()
        print(f'{k} : {len(rows)} spots, {len(par)} avec un sentier, {len(used)} sentiers', flush=True)
    keep = {k for k, n in idxs.items() if n}
    reste = len([k for k in keep if k not in dates])
    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump({'d': today.isoformat(), 'src': 'OpenStreetMap (ODbL)', 't': {k: v for k, v in sorted(counts.items()) if k in keep},
                   'u': {k: v for k, v in sorted(dates.items()) if k in keep}, 'err': err, 'reste': reste}, f, ensure_ascii=False, separators=(',', ':'))
    print(f'{sum(counts.values())} spots avec un sentier balisé, {len(err)} carreaux en échec, {reste} jamais faits', flush=True)


if __name__ == '__main__':
    main()
