#!/usr/bin/env python3
"""Descarrega recursos CC0 do Poly Haven. Uso: fetch_polyhaven.py PASTA RES tex:asphalt_02 mod:shrub_01 ...
Texturas: Diffuse, nor_gl, arm (AO, rugosidade, metal) e Displacement. Modelos: glTF com texturas."""
import sys, os, json, hashlib, urllib.request as U, concurrent.futures as cf
OUT, RES = sys.argv[1:3]
def get(u, path=None, md5=None):
    q = U.Request(u, headers={'User-Agent': 'fetch-polyhaven/1'})
    if path and os.path.exists(path) and (not md5 or hashlib.md5(open(path, 'rb').read()).hexdigest() == md5): return
    b = U.urlopen(q, timeout=90).read()
    if not path: return json.loads(b)
    if md5 and hashlib.md5(b).hexdigest() != md5: raise IOError('md5 errado: ' + u)
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(b)
def limpo(p): p = os.path.normpath(p); assert not p.startswith(('..', '/')); return p
jobs = []
for a in sys.argv[3:]:
    t, n = a.split(':'); f = get('https://api.polyhaven.com/files/' + n)
    if t == 'tex':
        for m in ('Diffuse', 'nor_gl', 'arm', 'Rough', 'Displacement'):
            r = f.get(m, {}).get(RES)
            if r and not (m == 'Rough' and 'arm' in f): e = r.get('jpg') or r.get('png'); jobs.append((e['url'], f'{OUT}/{n}/{m}.' + e['url'].rsplit('.', 1)[1], e['md5']))
    else:
        g = f['gltf'].get(RES) or f['gltf'][min(f['gltf'])]; g = g['gltf']; jobs.append((g['url'], f'{OUT}/{n}/{n}.gltf', g['md5']))
        jobs += [(i['url'], f'{OUT}/{n}/' + limpo(p), i['md5']) for p, i in g['include'].items()]
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(lambda j: get(*j), jobs))
print(len(jobs), 'ficheiros')
