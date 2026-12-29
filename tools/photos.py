#!/usr/bin/env python3
"""Affût : une photo par espèce pour les cartes « À voir ici » et « À voir ce mois-ci ».

Lancé par GitHub Actions (.github/workflows/photos.yml) ou à la main : python3 tools/photos.py
Entrée : index-especes.json ; choix à la main dans tools/photos-choix.json ({"nom scientifique": "Nom du fichier Commons.jpg"},
ou "" pour ne pas montrer de photo).
Sortie : photos.json, {"d": date, "b": adresse de base, "s": {clé GBIF: [chemin du fichier, auteur, licence]}}.
Source : photo principale de l'article de Wikipédia en français, sinon en anglais, seulement si elle est sur Wikimedia Commons
sous licence libre. L'auteur et la licence sont affichés dans la fiche de l'espèce et sous les cartes.
"""
import datetime, html, json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'Affut-photos/1.0 (https://affut-nature.fr/)'
BASE = 'https://upload.wikimedia.org/wikipedia/commons/thumb/'
W = 330
FREE = re.compile(r'^(cc|public domain|pd|no restrictions|gfdl|fal|attribution|copyrighted free use)', re.I)


def api(host, **q):
    q.update(format='json', formatversion='2')
    url = f'https://{host}/w/api.php?' + urllib.parse.urlencode(q)
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:  # noqa: BLE001 (réseau, JSON)
            print('  nouvel essai', host, e, flush=True)
            time.sleep(6 * (i + 1))
    return None


def chunks(a, n):
    return [a[i:i + n] for i in range(0, len(a), n)]


def lead(host, names):
    """nom demandé -> fichier de la photo principale de l'article"""
    out = {}
    for c in chunks(names, 50):
        j = api(host, action='query', redirects=1, prop='pageimages', piprop='name', pilimit=50, titles='|'.join(c))
        if not j:
            continue
        q = j.get('query', {})
        step = {x['from']: x['to'] for x in q.get('normalized', []) + q.get('redirects', [])}
        img = {p['title']: p.get('pageimage') for p in q.get('pages', []) if not p.get('missing')}
        for n in c:
            t, k = n, 0
            while t in step and k < 5:
                t, k = step[t], k + 1
            if img.get(t):
                out[n] = img[t].replace('_', ' ')
        time.sleep(.4)
    return out


def text(s):
    s = re.sub(r'<(style|script)[^>]*>.*?</\1>', '', s or '', flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def credits(files):
    out = {}
    for c in chunks(files, 50):
        j = api('commons.wikimedia.org', action='query', prop='imageinfo', iiprop='url|extmetadata|mime', iiurlwidth=W,
                iiextmetadatafilter='Artist|LicenseShortName|Credit', titles='|'.join('File:' + f for f in c))
        if not j:
            continue
        q = j.get('query', {})
        back = {x['to']: x['from'] for x in q.get('normalized', [])}
        for p in q.get('pages', []):
            ii = (p.get('imageinfo') or [None])[0]
            if not ii or ii.get('mime') not in ('image/jpeg', 'image/png'):
                continue
            m = ii.get('extmetadata') or {}
            lic = text((m.get('LicenseShortName') or {}).get('value'))
            by = text((m.get('Artist') or {}).get('value')) or text((m.get('Credit') or {}).get('value'))
            if not FREE.match(lic) or not by:
                continue
            by = re.sub(r'\s*\((talk|discussion|discuter)[^)]*\)', '', by, flags=re.I)
            by = by[:57].rstrip() + '…' if len(by) > 60 else by
            u = (ii.get('thumburl') or '').split('?')[0]
            f = back.get(p['title'], p['title']).split(':', 1)[1].replace('_', ' ')
            mm = re.match(re.escape(BASE) + r'(./../([^/]+))/' + str(W) + r'px-(.+)$', u)
            out[f] = [mm.group(1) if mm and mm.group(3) == mm.group(2) else u, by, lic]
        time.sleep(.4)
    return out


def main():
    idx = json.load(open(os.path.join(ROOT, 'index-especes.json'), encoding='utf-8'))['s']
    path = os.path.join(ROOT, 'photos.json')
    old = json.load(open(path, encoding='utf-8'))['s'] if os.path.exists(path) else {}
    cp = os.path.join(ROOT, 'tools', 'photos-choix.json')
    choix = json.load(open(cp, encoding='utf-8')) if os.path.exists(cp) else {}
    names = [r[2] for r in idx if r[2]]
    ph = lead('fr.wikipedia.org', names)
    print(len(ph), 'photos sur Wikipédia en français,', len(names), 'espèces', flush=True)
    if len(ph) < len(names) * .4:
        sys.exit('Wikipédia n’a pas répondu normalement : photos.json n’est pas touché')
    en = lead('en.wikipedia.org', [n for n in names if n not in ph])
    print(len(en), 'de plus sur Wikipédia en anglais', flush=True)
    for k, v in en.items():
        ph.setdefault(k, v)
    for k, v in choix.items():
        if k.startswith('_'):
            continue
        if v:
            ph[k] = v.replace('_', ' ')
        else:
            ph.pop(k, None)
    cr = credits(sorted(set(ph.values())))
    # deuxième chance en anglais quand la photo française n'est pas libre ou pas sur Commons
    miss = [n for n in names if n in ph and ph[n] not in cr and n not in choix]
    if miss:
        e2 = lead('en.wikipedia.org', miss)
        cr.update(credits(sorted(set(e2.values()) - set(cr))))
        for k, v in e2.items():
            if v in cr:
                ph[k] = v
    out = {}
    for r in idx:
        k, n = str(r[0]), r[2]
        if n in ph and ph[n] in cr:
            out[k] = cr[ph[n]]
        elif k in old and choix.get(n, 1) and n not in ph:
            out[k] = old[k]
    json.dump({'d': datetime.date.today().isoformat(), 'src': 'Wikimedia Commons, auteurs et licences indiqués', 'b': BASE, 'w': W, 's': out},
              open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    g = {'o': [0, 0], 'm': [0, 0], 'p': [0, 0]}
    for r in idx:
        g[r[4]][1] += 1
        g[r[4]][0] += str(r[0]) in out
    print('photos.json :', len(out), 'espèces', g, os.path.getsize(path), 'octets')
    print('sans photo parmi les 200 plus observées :', [r[1] for r in idx[:200] if str(r[0]) not in out])


if __name__ == '__main__':
    main()
