#!/usr/bin/env python3
"""Prepara as texturas fotograficas (Poly Haven, CC0): NOME_a = cor; NOME_n = normal XY + rugosidade.
Uso: build_photo_textures.py PASTA_POLYHAVEN PASTA_JOGO"""
import sys, glob, numpy as np
from PIL import Image
PH, JOGO = sys.argv[1:3]
#    nome           origem                   px    saturacao, ganho, gama
T = [('asfalto', 'asphalt_04', 2048, .25, .62, 1.12), ('paralelo', 'cobblestone_floor_08', 1024, .55, .95, 1.1), ('saibro', 'gravelly_sand', 1024, .62, 1.12, 1.), ('relva', 'leafy_grass', 2048, .95, .92, 1.), ('relva2', 'forrest_ground_01', 1024, .85, .85, 1.), ('mata', 'forest_leaves_02', 2048, .62, 1.05, 1.), ('campo', 'brown_mud_03', 1024, 1.1, .95, 1.), ('berma', 'grass_path_2', 1024, .9, .95, 1.),
     ('pedra', 'old_stone_wall', 2048, .55, 1.12, 1.), ('telha', 'clay_roof_tiles_02', 2048, .82, .95, 1.), ('telhaold', 'roof_09', 1024, .9, 1., 1.), ('reboco', 'plastered_wall', 1024, 1., 1., 1.), ('reboco2', 'painted_plaster_wall', 1024, 1., 1., 1.), ('chapa', 'box_profile_metal_sheet', 1024, 1., 1., 1.), ('betao', 'concrete_wall_008', 1024, .6, 1., 1.), ('rocha', 'rock_wall_10', 1024, .8, 1.1, 1.)]
def le(o, m, px):
    f = glob.glob(f'{PH}/{o}/{m}.*'); return np.asarray(Image.open(f[0]).convert('RGB').resize((px, px), Image.LANCZOS), np.float32) / 255 if f else None
for n, o, px, sat, g, gm in T:
    a = le(o, 'Diffuse', px); l = a @ [.3, .59, .11]; a = l[..., None] + (a - l[..., None]) * sat; a = np.clip(a, 0, 1) ** gm * g
    if n in ('reboco', 'reboco2', 'chapa'): l = a.mean(2) if n != 'chapa' else a.max(2); a = np.repeat((l / l.mean() * .62)[..., None], 3, 2)     # so o relevo de luz; a cor vem da casa
    nn = le(o, 'nor_gl', px); arm = le(o, 'arm', px); rg = arm[..., 1] if arm is not None else le(o, 'Rough', px)[..., 0]
    if arm is not None: a = a * (.55 + .45 * arm[..., :1])
    for s, q in (('a', a), ('n', np.dstack([nn[..., 0], nn[..., 1], rg]))): Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{JOGO}/texturas/f_{n}_{s}.png')
    print(n, a.reshape(-1, 3).mean(0).round(2), 'rug', rg.mean().round(2))
