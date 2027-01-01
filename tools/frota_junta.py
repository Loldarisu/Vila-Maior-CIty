"""Segunda parte de build_frota.py: junta os carros ja feitos numa malha por carro e em duas imagens de 4 x 4 quadros (15 carros e um quadro de matriculas).
Nos do glb: ID (perto), ID_longe (com as rodas, para la dos 55 m), ID_rd e ID_re (roda direita e esquerda). UV2 = (quadro + altura dos ombros de quem conduz / 4, z dos bancos da frente)."""
import os, json, struct, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from build_frota import LADO, RC, amostra
AQUI = os.path.dirname(os.path.abspath(__file__)); N = 4; CHAPAS = N * N - 1
# series que nunca existiram (K, W e Y juntos nao saiam nas chapas deste formato): nenhuma e de ninguem
TEXTOS = ['27-KW-41', '63-YK-08', '14-WY-95', '80-KY-22', '35-WK-67', '92-YW-13', '48-KW-30', '71-YK-56', '06-WY-84', '59-KY-79', '23-WK-18', '87-YW-60', '11-KW-73', '44-YK-37', '68-WY-02', '90-KY-51']
def folha():
    import sys
    im = Image.new('RGBA', (LADO, LADO), (5, 5, 5, 0)); base = Image.open(os.path.join(AQUI, '../jogo/texturas/matricula.png')).convert('RGBA').resize((504, 107), Image.LANCZOS); f = ImageFont.truetype(os.path.join(AQUI, 'letras/LiberationSans-Bold.ttf'), 84)
    for i, t in enumerate(TEXTOS): c = base.copy(); d = ImageDraw.Draw(c); d.text((272, 56), t, font=f, fill=(14, 14, 16, 255), anchor='mm'); im.paste(c, (4 + 512 * (i % 2), 4 + 128 * (i // 2)), c)
    im.putalpha(0); return im
def roda(z, n, perto):
    R, larg, xt, xb = z['roda']; an = np.arange(n) * 2 * math.pi / n; cx, cy, cr = RC; v, no, uv, f = [], [], [], []
    an_ = [(xb, .60 * R, (-1, 0), 1), (xb + .012, .97 * R, (-.5, .8), 1), (xb + .03, R, (0, 1), 1), (xt - .028, R, (0, 1), 1), (xt - .004, .955 * R, (.7, .7), 1), (xt - .004, .955 * R, (1, 0), 0), (xt - .004, .74 * R, (1, 0), 0), (xt - .028, .62 * R, (1, 0), 0)]
    if not perto: an_ = [an_[2], an_[3], an_[5]]
    for x, r, (nx, nr), pn in an_:
        for a in an: c, s = math.cos(a), math.sin(a); v.append((x, r * c, r * s)); no.append((nx, nr * c, nr * s)); uv.append(amostra(1) if pn else ((cx + c * r / (1.02 * R) * cr) / LADO, 1 - (cy - s * r / (1.02 * R) * cr) / LADO))
    for k in range(len(an_) - 1):
        if perto and k == 4: continue
        for i in range(n): a, b, c, d = k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i; f += [(a, b, c), (a, c, d)]
    v.append((xt - .018, 0, 0)); no.append((1, 0, 0)); uv.append((cx / LADO, 1 - cy / LADO)); k = (len(an_) - 1) * n; f += [(k + i, k + (i + 1) % n, len(v) - 1) for i in range(n)]
    return [np.array(q, float) for q in (v, no, uv)] + [np.array(f)]
def espelha(g): v, n, u, f = g; return [v * [-1, 1, 1], n * [-1, 1, 1], u, f[:, ::-1]]
def soma(gs):
    o = 0; F = []
    for g in gs: F.append(g[3] + o); o += len(g[0])
    return [np.concatenate([g[i] for g in gs]) for i in range(3)] + [np.concatenate(F)]
def facetas(v, f, k):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); nv = np.zeros_like(v)
    for a in range(3): np.add.at(nv, f[:, a], fn)
    nv /= np.linalg.norm(nv, axis=1)[:, None] + 1e-12; fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; V = v[f].reshape(-1, 3); M = nv[f].reshape(-1, 3); vid = np.repeat(fn[:, 1] < -.75, 3); M[vid] = (0, -1, 0); u = np.where(vid[:, None], amostra(4), amostra(k)); return [V, M, u, np.arange(len(V)).reshape(-1, 3)]
def chapa(p):
    s, x0, y0, z0, x1, y1, z1 = p; m = (z0 + z1) / 2; h = .055; w = .26; yb, yt = (y1, y0) if s > 0 else (y0, y1)      # inclinada como no carro
    if abs(z1 - z0) < .06: yb = yt = (y0 + y1) / 2
    e = .012 * s; v = np.array([(-w * s * -1, yb + e, m - h), (w * s * -1, yb + e, m - h), (w * s * -1, yt + e, m + h), (-w * s * -1, yt + e, m + h)]); n = np.array([(0, s, 0)] * 4, float); u = np.array([(4, 111), (508, 111), (508, 4), (4, 4)]) / LADO; u[:, 1] = 1 - u[:, 1]; return [v, n, u, np.array([(0, 1, 2), (0, 2, 3)])]
def chapa_em(g, x, z, s):      # y da superficie em (x, z), visto de frente (s = 1) ou de tras (-1)
    a, b, c = (g[0][g[3][:, k]] for k in range(3)); u, v = b - a, c - a; d = u[:, 0] * v[:, 2] - u[:, 2] * v[:, 0]; ok = np.abs(d) > 1e-9; a, u, v, d = a[ok], u[ok], v[ok], d[ok]
    p, q = x - a[:, 0], z - a[:, 2]; l = (p * v[:, 2] - q * v[:, 0]) / d; m = (u[:, 0] * q - u[:, 2] * p) / d; dentro = (l >= -.01) & (m >= -.01) & (l + m <= 1.01); y = (a[:, 1] + l * u[:, 1] + m * v[:, 1])[dentro]
    return round(float((y * s).max() * s), 2)
def juntar(pasta, sai):
    cfg = json.load(open(os.path.join(AQUI, 'frota.json'))); ids = [k for k in cfg if os.path.exists(os.path.join(pasta, k + '.npz'))]; cor = np.zeros((LADO * N, LADO * N, 4), np.uint8); forma = np.zeros_like(cor); forma[..., :2] = 128; malhas = {}; info = []
    def quadro(k): return slice(LADO * (k // N), LADO * (k // N + 1)), slice(LADO * (k % N), LADO * (k % N + 1))
    cor[quadro(CHAPAS)] = np.array(folha())
    for k, ID in enumerate(ids):
        z = np.load(os.path.join(pasta, ID + '.npz')); cor[quadro(k)] = z['cor']; forma[quadro(k)] = z['forma']; ex = z['eixos']; via = float(z['via']); R = float(z['roda'][0]); banco = -float(cfg[ID].get('banco', -.15)); alt = float(cfg[ID].get('ombros', 1.02))
        def parte(c): g = [z[c + str(i)] for i in range(4)]; return soma([g, espelha(g)])
        per = parte('p'); lon = parte('l'); gs = [per]
        if len(z['esf']): e = facetas(z['esv'], z['esf'], int(z['esk'])); gs += [e, espelha(e)]
        ch = [chapa(p) for p in z['placas']]; per = soma(gs); rd = roda(z, 18, True); re = espelha(rd); rl = roda(z, 9, False); L = [lon]
        for y in ex:
            for s in (1, -1): g = rl if s > 0 else espelha(rl); L.append([g[0] + [s * via / 2, y, R], g[1], g[2], g[3]])
        lon = soma(L); L2 = [per]; r14 = roda(z, 14, True)
        for y in ex:
            for s in (1, -1): g = r14 if s > 0 else espelha(r14); L2.append([g[0] + [s * via / 2, y, R], g[1], g[2], g[3]])
        par = soma(L2); pc = soma(ch) if ch else None
        def fim(g, chp=None):
            q = np.full(len(g[0]), k + alt / 4, float)
            if chp is not None: g = soma([g, chp]); q = np.concatenate([q, np.full(len(chp[0]), CHAPAS + .5)])
            return g + [q, banco]
        malhas[ID] = fim(per, pc); malhas[ID + '_parado'] = fim(par, pc); malhas[ID + '_longe'] = fim(lon); malhas[ID + '_rd'] = fim(rd); malhas[ID + '_re'] = fim(re); m = z['medidas']
        ef, zt_ = z['escala']; fb, cb = z['forma'][..., 2].astype(float), z['cor'].astype(float)
        def centro(x0, x1, cond, fim_=1008):      # meio das luzes desta vista: (x, z) em metros
            m_ = np.zeros((LADO, LADO), bool); m_[554:fim_, x0:x1] = True; m_ &= (fb > 200) & cond; yy, xx = np.where(m_); return [float(round(float(np.median(xx) - x0) / ef, 2)), round(float(zt_ - (np.median(yy) - 554) / ef), 2)] if len(xx) > 30 else [.6, .68]
        fa = centro(4, 345, cb[..., 1] > 150, int(554 + (zt_ - .5) * ef)); ft = centro(350, 695, (cb[..., 0] > 100) & (cb[..., 1] < 60))
        fa.append(-chapa_em(per, *fa, 1)); ft.append(-chapa_em(per, *ft, -1))
        info.append(dict(farol=fa, farolim=ft, id=ID, nome=cfg[ID]['nome'], via=round(via, 3), frente=round(-float(ex[0]), 3), tras=round(-float(ex[1]), 3), raio=round(R, 4), largo=round(float(m[0]) * 2, 2), alto=round(float(m[3]), 2), nariz=round(-float(m[1]), 2), cauda=round(-float(m[2]), 2), massa=cfg[ID]['massa'], peso=cfg[ID].get('peso', 1), tipo=cfg[ID].get('tipo', 'ligeiro'), cores=cfg[ID].get('cores', 'ligeiro')))
        print(ID, 'perto', len(malhas[ID][3]), '+ 4 rodas de', len(rd[3]), '| longe', len(lon[3]), fa, ft)
    bufs = []; vis = []; acc = []; me = []; nos = []; off = 0
    def por(a, alvo, tipo, ct, lim=False):
        nonlocal off
        b = a.tobytes(); b += b'\0' * (-len(b) % 4); vis.append(dict(buffer=0, byteOffset=off, byteLength=len(b), target=alvo)); off += len(b); bufs.append(b); d = dict(bufferView=len(vis) - 1, componentType=ct, count=len(a) if a.ndim > 1 else a.size, type=tipo)
        if lim: d.update(min=[float(q) for q in a.min(0)], max=[float(q) for q in a.max(0)])
        acc.append(d); return len(acc) - 1
    for nome, (v, n, u, f, q, banco) in malhas.items():
        j = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype('<f4'); u = np.stack([u[:, 0], 1 - u[:, 1]], 1).astype('<f4'); u2 = np.stack([q, np.full(len(q), banco)], 1).astype('<f4')
        at = dict(POSITION=por(j(v), 34962, 'VEC3', 5126, True), NORMAL=por(j(n), 34962, 'VEC3', 5126), TEXCOORD_0=por(u, 34962, 'VEC2', 5126), TEXCOORD_1=por(u2, 34962, 'VEC2', 5126)); me.append(dict(name=nome, primitives=[dict(attributes=at, indices=por(f.reshape(-1).astype('<u4'), 34963, 'SCALAR', 5125), material=0)])); nos.append(dict(name=nome, mesh=len(me) - 1))
    js = json.dumps(dict(asset=dict(version='2.0', generator='build_frota.py'), scene=0, scenes=[dict(nodes=list(range(len(nos))))], nodes=nos, meshes=me, materials=[dict(name='frota')], accessors=acc, bufferViews=vis, buffers=[dict(byteLength=off)])).encode(); js += b' ' * (-len(js) % 4); b = b''.join(bufs)
    os.makedirs(sai, exist_ok=True); open(os.path.join(sai, 'frota.glb'), 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(b)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(b), b'BIN\0') + b)
    Image.fromarray(cor).save(os.path.join(sai, 'frota_cor.png'), optimize=True); Image.fromarray(forma).save(os.path.join(sai, 'frota_forma.png'), optimize=True); json.dump(info, open(os.path.join(sai, 'frota.json'), 'w'), ensure_ascii=False, indent=1)
