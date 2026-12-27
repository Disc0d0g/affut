#!/usr/bin/env python3
"""Affût : récupère la légende officielle des couches d'espaces naturels (WMS PatriNat / IGN et OFEV / swisstopo).

Lancé par GitHub Actions (.github/workflows/legendes.yml) quand ce fichier change, ou à la main.
Sortie : legend/<clé>.png (image de légende du serveur) et legend/index.json (adresse utilisée pour chaque couche).
Ces images servent à recopier les couleurs dans la légende de l'appli (fonction legend() d'index.html) :
à relancer si une couche change de style.
"""
import json, os, re, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'legend')
UA = 'Affut-legendes/1.0 (+https://disc0d0g.github.io/affut/)'
GEOPF = 'https://data.geopf.fr/wms-v/ows'
CH = 'https://wms.geo.admin.ch/'
LAYERS = {
    'rnn': (GEOPF, 'Patrinat_RNN_France'), 'rnr': (GEOPF, 'Patrinat_RNR_France'), 'zps': (GEOPF, 'Patrinat_ZPS_France'),
    'apb': (GEOPF, 'Patrinat_APB_France'), 'cen': (GEOPF, 'Patrinat_CEN_France'), 'z1': (GEOPF, 'Patrinat_ZNIEFF1_France'),
    'rnc': (GEOPF, 'Patrinat_RNC_France'), 'pn': (GEOPF, 'Patrinat_PN2_France'), 'vog': (CH, 'ch.bafu.bundesinventare-vogelreservate'),
    'jbg': (CH, 'ch.bafu.bundesinventare-jagdbanngebiete'), 'wrz': (CH, 'ch.bafu.wrz-wildruhezonen_portal'),
    'pnr': (GEOPF, 'Patrinat_PNR_France'), 'ram': (GEOPF, 'Patrinat_RAMSAR_France'), 'rb': (GEOPF, 'Patrinat_RB_France'),
    'cdl': (GEOPF, 'Patrinat_CDL_France'), 'z2': (GEOPF, 'Patrinat_ZNIEFF2_France'), 'sic': (GEOPF, 'Patrinat_SIC_France'),
    'rncfs': (GEOPF, 'Patrinat_RNCFS_France'),
}


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.headers.get('Content-Type', ''), r.read()


def capabilities_legends():
    """Adresses LegendURL annoncées par le GetCapabilities de la Géoplateforme, au cas où GetLegendGraphic échoue."""
    try:
        _, xml = get(GEOPF + '?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetCapabilities')
    except Exception as e:
        print('GetCapabilities :', e)
        return {}
    txt = xml.decode('utf-8', 'replace')
    noms = sorted(set(re.findall(r'<Name>([^<]*(?:Patrinat|PATRINAT|parc|PARC|Parc|PNR|PN_)[^<]*)</Name>', txt)))
    print(f'Couches PatriNat ou parcs dans le GetCapabilities ({len(noms)}) :', ', '.join(noms))
    out = {}
    for name in [l for s, l in LAYERS.values() if s == GEOPF]:
        i = txt.find(f'<Name>{name}</Name>')
        if i < 0:
            continue
        m = re.search(r'<LegendURL.*?xlink:href="([^"]+)"', txt[i:i + 20000], re.S)
        if m:
            out[name] = m.group(1).replace('&amp;', '&')
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    caps = capabilities_legends()
    done = {}
    for k, (srv, layer) in LAYERS.items():
        q = {'SERVICE': 'WMS', 'VERSION': '1.3.0', 'REQUEST': 'GetLegendGraphic', 'FORMAT': 'image/png',
             'LAYER': layer, 'SLD_VERSION': '1.1.0'}
        urls = [srv + '?' + urllib.parse.urlencode(q)]
        if srv == CH:
            urls[0] += '&LANG=fr'
            urls.append(f'https://api3.geo.admin.ch/static/images/legends/{layer}_fr.png')
        if layer in caps:
            urls.append(caps[layer])
        for u in urls:
            try:
                ct, data = get(u)
            except Exception as e:
                print(f'{k} : {u} : {e}')
                continue
            if 'image' in ct and data[:4] == b'\x89PNG':
                open(os.path.join(OUT, k + '.png'), 'wb').write(data)
                done[k] = u
                print(f'{k} : {len(data)} octets ({u})')
                break
            print(f'{k} : pas une image ({ct}) : {data[:200]!r}')
    # Sans légende du serveur : un extrait de carte sur une zone connue, pour lire la couleur affichée.
    SAMPLE = {'pn': '45.2,6.5,45.7,7.1'}  # Vanoise : cœur et aire d'adhésion
    for k, bb in SAMPLE.items():
        if k in done:
            continue
        srv, layer = LAYERS[k]
        q = {'SERVICE': 'WMS', 'VERSION': '1.3.0', 'REQUEST': 'GetMap', 'FORMAT': 'image/png', 'TRANSPARENT': 'true',
             'LAYERS': layer, 'STYLES': '', 'CRS': 'EPSG:4326', 'BBOX': bb, 'WIDTH': '512', 'HEIGHT': '512'}
        u = srv + '?' + urllib.parse.urlencode(q)
        try:
            ct, data = get(u)
            if data[:4] == b'\x89PNG':
                open(os.path.join(OUT, k + '-carte.png'), 'wb').write(data)
                done[k + '-carte'] = u
                print(f'{k} : extrait de carte, {len(data)} octets')
            else:
                print(f'{k} : extrait de carte refusé ({ct}) : {data[:600]!r}')
        except Exception as e:
            print(f'{k} : extrait de carte : {e}')
    json.dump(done, open(os.path.join(OUT, 'index.json'), 'w'), ensure_ascii=False, indent=1)
    print(f'{len(done)} légendes sur {len(LAYERS)}')


if __name__ == '__main__':
    main()
