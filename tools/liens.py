#!/usr/bin/env python3
"""Affût : ouvre une fois par mois les liens montrés dans l'appli et signale ceux qui sont morts.

Suggestion validée par Disc0d0g le 29/12/2026. Lancé à la fin du relevé des sentiers, le 1er du mois
(.github/workflows/liens.yml).
Un lien est « mort » si la page n'existe plus (404, 410) ou si l'adresse du site est cassée, deux fois de suite à quelques
minutes d'écart. Un site qui refuse les robots (401, 403…) ou qui ne leur répond pas (délai dépassé, connexion coupée :
c'est le cas de ge.ch, qui marche dans un navigateur) n'est pas compté comme mort : il est listé à part, à ouvrir à la main.
Une page qui répond mais dont le titre dit « page introuvable » compte comme morte.
Deux familles de liens :
- ceux que nous avons écrits dans l'appli : liens.md, repris dans un ticket GitHub quand il y en a de morts, à remplacer à la main ;
- ceux qui viennent d'OpenStreetMap (spots et sentiers) : les morts vont dans morts.json, et l'appli ne les montre plus.
"""
import concurrent.futures as cf, datetime, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'Mozilla/5.0 (compatible; Affut-liens/1.0; +https://affut-nature.fr/)'
# adresses de services (cartes, données, partage) : ce ne sont pas des pages à lire
SERVICES = re.compile(r'\$\{|\{|topografix|linkedin\.com/in/$|ebird\.org/profile/$|inpn\.mnhn\.fr/zone|/wmts|/wms|/wfs|/ows\?|/api/|//api\.|overpass|geocoding-api|\.goatcounter\.com|docs\.google\.com/forms'
                      r'|cdnjs\.|jsdelivr|unpkg|fonts\.g|w3\.org|schema\.org|action=|/interpreter|geo\.admin\.ch/\d|calendar\.google\.com/calendar/render'
                      r'|wa\.me|[?&=]$|/edit\?|google\.com/maps/dir|#focus=|upload\.wikimedia\.org')
TITRE = re.compile(r'<title[^>]*>(.*?)</title>', re.I | re.S)
VIDE = re.compile(r'\b(erreur|error)\s*404\b|\b404\b.{0,30}(not found|introuvable|erreur|error)|not found|introuvable|page non trouv|n.existe (pas|plus)'
                  r'|nicht gefunden|non trovat[ao]|^\s*404\s*$', re.I)
URL = re.compile(r'https?://[^\s"\'`<>\\)\]}]+')


def liens():
    """{adresse: fichiers où elle se trouve}"""
    out = {}
    for f in sorted(os.listdir(ROOT)):
        if not f.endswith(('.html', '.json')) or f in ('spots-leman.json', 'photos.json', 'index-especes.json', 'exclus.json'):
            continue
        s = open(os.path.join(ROOT, f), encoding='utf-8').read()
        for m in URL.finditer(s):
            fin = s[m.end():m.end() + 1]
            u = m.group(0).replace('&amp;', '&').rstrip('.,;:!?»…')
            if SERVICES.search(u) or '${' in u or (fin == "'" and s[m.end():m.end() + 2] == "'+") or 'localhost' in u:
                continue
            if urllib.parse.urlsplit(u).netloc.count('.') < 1:
                continue
            out.setdefault(u, set()).add(f)
    return out


def liens_osm():
    """Adresses notées par les contributeurs d'OpenStreetMap et montrées par l'appli, écrites comme l'appli les lit."""
    out = set()
    lit = lambda p: json.load(open(p, encoding='utf-8'))
    for d in ('spots', 'rando'):
        p = os.path.join(ROOT, d)
        for f in sorted(os.listdir(p)) if os.path.isdir(p) else []:
            if not re.fullmatch(r'-?\d+_-?\d+\.json', f):
                continue
            x = lit(os.path.join(p, f))
            if d == 'spots':
                out |= {r[4].get(k, '') for r in x for k in ('website', 'url')}
            else:
                out |= {r[4] for r in x['r'].values()}
    try:
        out |= {u for L in lit(os.path.join(ROOT, 'tools', 'rando-sites.json')).values() for u in L}
    except (OSError, ValueError):
        pass
    return {u.strip() for u in out if re.match(r'https?://[^/\s]+\.', u.strip(), re.I)}


def ouvre(u):
    """(état, détail) : ok, mort ou refus"""
    p = urllib.parse.urlsplit(u)
    try:
        hote = p.netloc.encode('idna').decode()
    except UnicodeError:
        hote = p.netloc
    v = urllib.parse.urlunsplit((p.scheme, hote, urllib.parse.quote(p.path, safe="/%:@!$&'()*+,;=~-._"), urllib.parse.quote(p.query, safe="=&%:/?@!$'()*+,;~-._"), ''))
    req = urllib.request.Request(v, headers={'User-Agent': UA, 'Accept': 'text/html,*/*', 'Accept-Language': 'fr,en;q=0.7'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            t = TITRE.search(r.read(60000).decode('utf-8', 'replace'))
            t = ' '.join(html.unescape(t.group(1)).split()) if t else ''
            return ('mort', f'page « {t[:60]} »') if VIDE.search(t) else ('ok', str(r.status))
    except urllib.error.HTTPError as e:
        return ('mort' if e.code in (404, 410) else 'refus'), f'réponse {e.code}'
    except Exception as e:
        t = str(getattr(e, 'reason', e))
        doute = 'CERTIFICATE' in t.upper() or re.search(r'timed? ?out|reset|refused|unreachable|disconnected', t, re.I)
        return ('refus' if doute else 'mort'), 'ne répond pas (' + t[:90] + ')'


def site(L):
    """Les pages d'un même site, l'une après l'autre. Un site muet trois fois de suite n'est pas insisté."""
    out, muet = {}, 0
    for u in L:
        if muet >= 3:
            out[u] = ('refus', 'site muet, page non ouverte')
            continue
        out[u] = ouvre(u)
        muet = muet + 1 if out[u][0] == 'refus' and out[u][1].startswith('ne répond pas') else 0
        if len(L) > 5:
            time.sleep(.3)
    return out


def passe(L):
    par = {}
    for u in L:
        par.setdefault(urllib.parse.urlsplit(u).netloc.lower(), []).append(u)
    res = {}
    with cf.ThreadPoolExecutor(32) as ex:
        for r in ex.map(site, sorted(par.values(), key=len, reverse=True)):
            res.update(r)
    return res


def main():
    L = liens()
    if '--liste' in sys.argv:
        print('\n'.join(f'{u}  [{", ".join(sorted(f))}]' for u, f in sorted(L.items())))
        print(len(L), 'liens')
        return
    osm = liens_osm()
    res = passe(sorted(set(L) | osm))
    doute = [u for u, (e, _) in res.items() if e == 'mort']
    if doute:
        time.sleep(240)   # une panne de quelques minutes ne compte pas
        res.update(passe(doute))
    mort = sorted(u for u in L if res[u][0] == 'mort')
    refus = sorted(u for u in L if res[u][0] == 'refus')
    caches = sorted(u for u in osm if res[u][0] == 'mort')
    if osm and len(caches) > len(osm) * .6:   # le robot n'a sans doute plus de réseau : on ne cache pas tout
        print(f'{len(caches)} liens morts sur {len(osm)} : douteux, morts.json gardé tel quel')
    else:
        with open(os.path.join(ROOT, 'morts.json'), 'w', encoding='utf-8') as f:
            json.dump({'d': datetime.date.today().isoformat(), 'u': caches}, f, ensure_ascii=False, indent=0)
    ligne = lambda u: f'- {u} : {res[u][1]} (dans {", ".join(sorted(L[u]))})'
    txt = [f'{len(L)} liens ouverts : {len(mort)} morts, {len(refus)} à vérifier à la main.', '',
           f'Liens venus d’OpenStreetMap (spots et sentiers) : {len(osm)} ouverts, {len(caches)} morts, que l’appli ne montre plus (morts.json).', '']
    if mort:
        txt += ['**Liens morts, à remplacer**', ''] + [ligne(u) for u in mort] + ['']
    if refus:
        txt += ['<details><summary>Refusent les robots ou ne leur répondent pas : à ouvrir à la main en cas de doute</summary>', ''] + [ligne(u) for u in refus] + ['', '</details>']
    open(os.path.join(ROOT, 'liens.md'), 'w', encoding='utf-8').write('\n'.join(txt) + '\n')
    print('\n'.join(txt))
    if os.environ.get('GITHUB_OUTPUT'):
        open(os.environ['GITHUB_OUTPUT'], 'a').write(f'morts={len(mort)}\n')


if __name__ == '__main__':
    main()
