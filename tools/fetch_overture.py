#!/usr/bin/env python3
"""Descarrega dados Overture Maps (OSM + Microsoft/Google ML buildings) para uma bbox, direto do S3 publico.
Uso: fetch_overture.py W S E N PASTA_SAIDA [--release R] [--types a,b]"""
import argparse, json, os, concurrent.futures as cf
import pyarrow.dataset as ds, pyarrow.fs as pfs, pyarrow.compute as pc
import shapely

THEMES = dict(division='divisions', place='places', segment='transportation', connector='transportation',
    building='buildings', building_part='buildings', land='base', land_use='base', land_cover='base',
    water='base', infrastructure='base', address='addresses')

def fetch(t, bbox, release, out):
    fs = pfs.S3FileSystem(anonymous=True, region='us-west-2',
                          connect_timeout=20, request_timeout=60)
    d = ds.dataset(f'overturemaps-us-west-2/release/{release}/theme={THEMES[t]}/type={t}/', filesystem=fs, format='parquet')
    w, s, e, n = bbox
    b = lambda k: pc.field('bbox', k)
    tab = d.to_table(filter=(b('xmin') < e) & (b('xmax') > w) & (b('ymin') < n) & (b('ymax') > s))
    feats = []
    for r in tab.to_pylist():
        g = shapely.from_wkb(r.pop('geometry')); r.pop('bbox', None)
        feats.append(dict(type='Feature', geometry=shapely.geometry.mapping(g), properties=r))
    with open(os.path.join(out, t + '.geojson'), 'w', encoding='utf-8') as f:
        json.dump(dict(type='FeatureCollection', release=release, features=feats), f, ensure_ascii=False, default=str)
    return t, len(feats)

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('bbox', nargs=4, type=float); p.add_argument('out')
    p.add_argument('--release', default='2026-12-16.0'); p.add_argument('--types', default=','.join(THEMES))
    a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex:
        fut = {ex.submit(fetch, t, a.bbox, a.release, a.out): t for t in a.types.split(',')}
        for f in cf.as_completed(fut):
            try: print(*f.result(), flush=True)
            except Exception as err: print('FALHOU', fut[f], repr(err)[:300], flush=True)
