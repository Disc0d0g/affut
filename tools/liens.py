#!/usr/bin/env python3
"""Affût : ouvre une fois par mois les liens montrés dans l'appli et signale ceux qui sont morts.

Suggestion validée par Disc0d0g le 29/12/2026. Lancé le 1er du mois (.github/workflows/liens.yml).
Un lien est « mort » si la page n'existe plus (404, 410) ou si l'adresse du site est cassée, deux fois de suite à quelques
minutes d'écart. Un site qui refuse les robots (401, 403…) ou qui ne leur répond pas (délai dépassé, connexion coupée :
c'est le cas de ge.ch, qui marche dans un navigateur) n'est pas compté comme mort : il est listé à part, à ouvrir à la main.
Sortie : liens.md, repris dans un ticket GitHub quand il y a des liens morts. Rien n'est changé dans l'appli.
"""
import concurrent.futures as cf, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'Mozilla/5.0 (compatible; Affut-liens/1.0; +https://affut-nature.fr/)'
# adresses de services (cartes, données, partage) : ce ne sont pas des pages à lire
SERVICES = re.compile(r'\$\{|\{|topografix|linkedin\.com/in/$|ebird\.org/profile/$|inpn\.mnhn\.fr/zone|/wmts|/wms|/wfs|/ows\?|/api/|//api\.|overpass|geocoding-api|\.goatcounter\.com|docs\.google\.com/forms'
                      r'|cdnjs\.|jsdelivr|unpkg|fonts\.g|w3\.org|schema\.org|action=|/interpreter|geo\.admin\.ch/\d|calendar\.google\.com/calendar/render'
                      r'|wa\.me|[?&=]$|/edit\?|google\.com/maps/dir|#focus=|upload\.wikimedia\.org')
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
            r.read(2000)
            return 'ok', str(r.status)
    except urllib.error.HTTPError as e:
        return ('mort' if e.code in (404, 410) else 'refus'), f'réponse {e.code}'
    except Exception as e:
        t = str(getattr(e, 'reason', e))
        doute = 'CERTIFICATE' in t.upper() or re.search(r'timed? ?out|reset|refused|unreachable|disconnected', t, re.I)
        return ('refus' if doute else 'mort'), 'ne répond pas (' + t[:90] + ')'


def passe(L):
    with cf.ThreadPoolExecutor(8) as ex:
        return dict(zip(L, ex.map(ouvre, L)))


def main():
    L = liens()
    if '--liste' in sys.argv:
        print('\n'.join(f'{u}  [{", ".join(sorted(f))}]' for u, f in sorted(L.items())))
        print(len(L), 'liens')
        return
    res = passe(sorted(L))
    doute = [u for u, (e, _) in res.items() if e == 'mort']
    if doute:
        time.sleep(240)   # une panne de quelques minutes ne compte pas
        res.update(passe(doute))
    mort = sorted(u for u, (e, _) in res.items() if e == 'mort')
    refus = sorted(u for u, (e, _) in res.items() if e == 'refus')
    ligne = lambda u: f'- {u} : {res[u][1]} (dans {", ".join(sorted(L[u]))})'
    txt = [f'{len(L)} liens ouverts : {len(mort)} morts, {len(refus)} à vérifier à la main.', '']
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
