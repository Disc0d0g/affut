#!/usr/bin/env python3
"""Affût : une photo par espèce pour les cartes « À voir ici » et « À voir ce mois-ci ».

Lancé par GitHub Actions (.github/workflows/photos.yml) ou à la main : python3 tools/photos.py
Entrée : index-especes.json ; choix à la main dans tools/photos-choix.json ({"nom scientifique": "Nom du fichier Commons.jpg"},
"en" pour la photo de Wikipédia en anglais, "" pour ne pas montrer de photo).
Sortie : photos.json, {"d": date, "b": adresse de base, "w": largeur, "s": {clé GBIF: [chemin du fichier, auteur, licence, 1 si la photo est en hauteur]}}.
Adresse d'une vignette : b + chemin + '/' + w + 'px-' + nom du fichier (le chemin est écrit en clair, l'appli l'encode).
Même travail pour index-nature.json (amphibiens, reptiles, papillons, libellules, plantes, champignons) : photos-nature.json,
seulement pour les espèces les plus observées de chaque groupe (NATURE), et sans les planches de botanique dessinées.
Source : photo principale de l'article de Wikipédia en français, sinon en anglais, seulement si elle est sur Wikimedia Commons
sous licence libre. L'auteur et la licence sont affichés dans la fiche de l'espèce et sous les cartes.
"""
import datetime, glob, html, json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'Affut-photos/1.0 (https://affut-nature.fr/)'
THUMB = re.compile(r'^(https://[a-z]+\.wikimedia\.org/wikipedia/commons/thumb/)(./../([^/]+))/(\d+)px-(.+)$')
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


bases = {}
# groupes de index-nature.json : nombre d'espèces avec photo (les plus observées)
NATURE = {'a': 70, 'r': 70, 'l': 260, 'd': 80, 'v': 520, 'f': 200}
# planches dessinées, cartes et schémas : on préfère la photo de Wikipédia en anglais, sinon rien
DESSIN = re.compile(r'illustration|k(ö|oe|o)hler|medizinal|thom[eéè]|\bsturm\d*|lindman|flora[ _]batava|nordens flora|deutschlands|flora von|bilder|billeder|plate[ _]|tafel|atlas|britton|curtis|\bmap\b|range|herbar|farm weeds|abbildung|bollettino|album des|naturalis|^koeh|_nf\.jpg|^\d{2,3}[ _][A-Z][a-zé]+|\.(svg|gif|tiff?)$', re.I)


def text(s):
    s = re.sub(r'<(style|script)[^>]*>.*?</\1>', '', s or '', flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def auteur(raw):
    """Nom de l'auteur, sans les adresses, les noms de fichiers ni les phrases automatiques de Commons (la page de la photo reste en lien)"""
    s = raw
    flickr = re.search(r'flickr\.com/(?:photos|people)/([^/\s)]+)', s)
    s = re.sub(r'\S+@\S+\.\w+', '', s)
    s = re.sub(r'(https?://|www\.)[^\s)]+', '', s)
    s = re.sub(r'^(File:)?[\w\-,.’\']+\.(jpe?g|png|JPG)\s*:\s*', '', s, flags=re.I)
    m = re.search(r'No machine-readable author provided\.\s*(.+?)\s+assumed', s) \
        or re.search(r'^(?:The )?original uploader was\s+(.+?)\s+at\s', s, re.I) \
        or re.search(r'^(?:This|The) (?:picture|photo|image|illustration)\b.*?\bby\s*\(?\s*(?:user\s*:?\s*)?(.+)$', s, re.I) \
        or re.search(r'^(?:photography captured|photo taken|creator\s*:|photo by|flickr user)\s*(?:by\s+)?(.+)$', s, re.I) \
        or re.search(r'references to\s+(\S+)|sur fli\w+ par\s+(\S+)', s, re.I)
    if m:
        s = next(g for g in m.groups() if g)
    s = re.split(r'\s+(?:by using|derivative work|camera location|original(?:ly)? upload|you must credit|this (?:file|image|photo)|uploader\s*:|if you plan|and release|at waarneming|at obser|see also|photo uploaded|sur flikr)'
                 r'|,? some rights reserved|\s*;\s*posted|\s+\.\s|\s*\(\s*(?:=|user|there are|to contact|original text|inaturalist|talk|\)|$)|\)\w|\s*\[|,? first upload|\s+at \w+ wikipedia|\s+on de\.wiki| from (?=[A-Z])', s, flags=re.I)[0]
    s = re.sub(r'^\(c\)\s*', '', s)
    s = re.sub(r'\(\s*\)|\(\s*$', '', s)
    s = re.sub(r'\s+([,.)])', r'\1', re.sub(r'\(\s+', '(', s))
    s = re.sub(r'^unknown,\s*', '', re.sub(r'\s+', ' ', s), flags=re.I).strip(' ,;:/.-("“”')
    if s.count(')') > s.count('('):
        s = s.replace(')', '')
    if re.match(r'(anonymous|unknown author|unknown)\b', s, re.I):
        s = 'Auteur inconnu'
    if len(s) < 2 or re.match(r'this is', s, re.I):
        s = flickr.group(1) + ' (Flickr)' if flickr else 'Voir la page de la photo'
    if len(s) > 52:
        s = s[:50].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
    return s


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
            by = auteur(by)
            u = (ii.get('thumburl') or '').split('?')[0]
            f = back.get(p['title'], p['title']).split(':', 1)[1].replace('_', ' ')
            mm = THUMB.match(u)
            if mm and mm.group(5) == mm.group(3) and mm.group(4) == str(W):
                bases[mm.group(1)] = bases.get(mm.group(1), 0) + 1
                u = mm.group(1), urllib.parse.unquote(mm.group(2))
            out[f] = [u, by, lic] + ([1] if ii.get('thumbheight', 0) > ii.get('thumbwidth', 1) else [])
        time.sleep(.4)
    return out


def table(idx, nom, choix, dessins=False):
    path = os.path.join(ROOT, nom)
    old = json.load(open(path, encoding='utf-8'))['s'] if os.path.exists(path) else {}
    bases.clear()
    names = [r[2] for r in idx if r[2]]
    ph = lead('fr.wikipedia.org', names)
    if dessins:
        ph = {k: v for k, v in ph.items() if not DESSIN.search(v)}
    print(len(ph), 'photos sur Wikipédia en français,', len(names), 'espèces', flush=True)
    if len(ph) < len(names) * .4:
        sys.exit(f'Wikipédia n’a pas répondu normalement : {nom} n’est pas touché')
    en = lead('en.wikipedia.org', [n for n in names if n not in ph or choix.get(n) == 'en'])
    if dessins:
        en = {k: v for k, v in en.items() if not DESSIN.search(v)}
    print(len(en), 'de plus sur Wikipédia en anglais', flush=True)
    for k, v in en.items():
        ph.setdefault(k, v)
    for k, v in choix.items():
        if k.startswith('_'):
            continue
        if v == 'en':
            ph[k] = en.get(k) or ph.get(k, '')
        elif v:
            ph[k] = v.replace('_', ' ')
        else:
            ph.pop(k, None)
    ph = {k: v for k, v in ph.items() if v}
    cr = credits(sorted(set(ph.values())))
    # deuxième chance en anglais quand la photo française n'est pas libre ou pas sur Commons
    miss = [n for n in names if n in ph and ph[n] not in cr and n not in choix]
    if miss:
        e2 = lead('en.wikipedia.org', miss)
        if dessins:
            e2 = {k: v for k, v in e2.items() if not DESSIN.search(v)}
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
    base = max(bases, key=bases.get) if bases else ''
    for k, v in out.items():
        if isinstance(v[0], tuple):
            out[k] = [v[0][1] if v[0][0] == base else v[0][0] + urllib.parse.quote(v[0][1]) + f'/{W}px-' + urllib.parse.quote(v[0][1].rsplit('/', 1)[1])] + v[1:]
    json.dump({'d': datetime.date.today().isoformat(), 'src': 'Wikimedia Commons, auteurs et licences indiqués', 'b': base, 'w': W, 's': out},
              open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    g = {}
    for r in idx:
        g.setdefault(r[4], [0, 0])
        g[r[4]][1] += 1
        g[r[4]][0] += str(r[0]) in out
    print(nom, ':', len(out), 'espèces', g, os.path.getsize(path), 'octets')
    print('sans photo parmi les 200 plus observées :', [r[1] for r in idx[:200] if str(r[0]) not in out])


def main():
    idx = json.load(open(os.path.join(ROOT, 'index-especes.json'), encoding='utf-8'))['s']
    cp = os.path.join(ROOT, 'tools', 'photos-choix.json')
    choix = json.load(open(cp, encoding='utf-8')) if os.path.exists(cp) else {}
    # espèces des listes « À voir ici » absentes de l'index : on demande leur nom scientifique à GBIF
    have = {r[0] for r in idx}
    more = set()
    for f in glob.glob(os.path.join(ROOT, 'voir', '*_*.json')):
        more |= {k for k in json.load(open(f, encoding='utf-8'))['k'] if isinstance(k, int) and k not in have}
    for k in sorted(more):
        try:
            with urllib.request.urlopen(urllib.request.Request(f'https://api.gbif.org/v1/species/{k}', headers={'User-Agent': UA}), timeout=40) as r:
                n = json.loads(r.read().decode('utf-8')).get('canonicalName')
            if n:
                idx.append([k, '', n, '', 'x', 0, ''])
        except Exception as e:  # noqa: BLE001
            print('  GBIF', k, e, flush=True)
    table(idx, 'photos.json', choix)
    np = os.path.join(ROOT, 'index-nature.json')
    if os.path.exists(np):
        rows = json.load(open(np, encoding='utf-8'))['s']
        pris = [r for c, n in NATURE.items() for r in sorted((x for x in rows if x[4] == c), key=lambda x: -x[5])[:n]]
        table(pris, 'photos-nature.json', choix, True)


if __name__ == '__main__':
    main()
