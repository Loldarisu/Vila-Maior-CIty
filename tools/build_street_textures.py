#!/usr/bin/env python3
"""Texturas das ruas: pavimentos de passeio (Poly Haven, CC0) e azulejo (desenho proprio).
Uso: build_street_textures.py PASTA_POLYHAVEN PASTA_JOGO   (antes: fetch_polyhaven.py PASTA 1k tex:pavement_06 tex:granite_tile_04)"""
import sys, numpy as np
from PIL import Image, ImageDraw
PH, JOGO = sys.argv[1:3]; le = lambda o, m: np.asarray(Image.open(f'{PH}/{o}/{m}.jpg').convert('RGB').resize((1024, 1024), Image.LANCZOS), np.float32) / 255
def grava(n, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{JOGO}/texturas/{n}.png')
for n, o, alvo, tom in (('f_blocos', 'pavement_06', .47, (1.0, .985, .955)), ('f_lajetas', 'granite_tile_04', .52, (1.0, .985, .95))):
    a = le(o, 'Diffuse') @ [.3, .59, .11]; a = a / a.mean() * alvo; arm = le(o, 'arm'); nn = le(o, 'nor_gl')
    grava(n + '_a', (a * (.6 + .4 * arm[..., 0]))[..., None] * tom); grava(n + '_n', np.dstack([nn[..., 0], nn[..., 1], arm[..., 1]]))
# azulejo: cada canal e um padrao (2 x 2 azulejos); alfa = junta. A cor vem da casa.
S = 1024; can = []
def dobra(f):      # simetria de quatro em cada azulejo
    im = Image.new('L', (S // 2, S // 2), 0); f(ImageDraw.Draw(im), S // 2); q = np.asarray(im); q = np.maximum(q, q.T); m = np.block([[q, q[:, ::-1]], [q[::-1], q[::-1, ::-1]]]); return m
def p1(d, n): d.ellipse((-n * .62, -n * .62, n * .62, n * .62), outline=255, width=n // 9); d.ellipse((-n * .22, -n * .22, n * .22, n * .22), fill=255); d.polygon([(n, n), (n * .52, n), (n * .74, n * .74), (n, n * .52)], fill=255); d.ellipse((n * .40, n * .40, n * .60, n * .60), fill=200)
def p2(d, n): d.polygon([(0, n * .5), (n * .5, 0), (n * .5, n * .12), (n * .12, n * .5)], fill=255); d.polygon([(n, n * .5), (n * .5, n), (n * .5, n * .88), (n * .88, n * .5)], fill=255); d.ellipse((n * .36, n * .36, n * .64, n * .64), fill=255); d.ellipse((n * .43, n * .43, n * .57, n * .57), fill=0)
def p3(d, n): [d.line((0, y, y, 0), fill=170, width=n // 26) for y in range(n // 4, 2 * n, n // 4)]; d.pieslice((n * .45, n * .45, n * 1.55, n * 1.55), 180, 270, fill=255); d.pieslice((n * .68, n * .68, n * 1.32, n * 1.32), 180, 270, fill=0)
can = [dobra(p) for p in (p1, p2, p3)]
y, x = np.mgrid[0:S, 0:S]; j = np.minimum(np.minimum(x % 512, 511 - x % 512), np.minimum(y % 512, 511 - y % 512)); im = Image.fromarray(np.dstack(can + [np.where(j < 6, 0, 255).astype(np.uint8)]).astype(np.uint8), 'RGBA'); im.resize((512, 512), Image.LANCZOS).save(f'{JOGO}/texturas/azulejo.png')
