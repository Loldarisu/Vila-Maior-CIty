"""Recheio das ruas e luz da noite, feitos por cima do mapa ja gerado: nao muda casas, ruas, muros, passeios nem o relevo.
  python tools/povoar.py jogo/mapas/vila_maior         menos de dois minutos; build_map.py chama-o no fim
Le mapa.json, estradas.json, alturas.f32 e blocos/. Escreve, na mesma pasta:
  luz_rua.bin       luz dos candeeiros no chao, com a sombra das casas (3 m por ponto), lida pelos shaders (luz_rua.gdshaderinc)
  recheio/X_Z.bin   pecas de cada bloco, juntas em quadrados de 64 m (jogo/codigo/recheio.gd)
  sinais_rua.png    textura das setas com terras, sinais e azulejos novos
  rua.json          carros parados e contas do que entrou
Real: as casas, portas, garagens, portoes, curvas e distancias por estrada de onde isto parte. Estimado: o que cada casa tem a porta, onde esta cada caixote, cada seta e cada carro.
Regras: nada em cima do alcatrao nem dos passeios, a nao ser preso a uma parede; nada a menos de 6 m de uma paragem, de um sitio dos trabalhos ou de uma oficina. Tudo depende so da posicao: o mesmo mapa da sempre o mesmo recheio."""
import collections as C, glob, gzip, heapq, json, math, os, re, struct, sys, time, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); PISO = 2.95; PX = .5; LUZ_PX = 3.0; CEL = 64
GRAN, INOX, BRANCO, PRETO = (.60, .58, .54), (.55, .56, .57), (.86, .85, .82), (.05, .05, .055)
T0 = time.time()
def log(*a): print('  povoar %5.1f s' % (time.time() - T0), *a, flush=True)
def _mist(a):
    a &= 0xffffffff
    for _ in range(2): a = ((a ^ (a >> 16)) * 0x45d9f3b) & 0xffffffff
    return a ^ (a >> 16)
def dado(x, z, k=0): return _mist(_mist(_mist(int(round(x * 20)) + 7919 * k) + int(round(z * 20))) + k * 0x9e3779b1) / 0x100000000      # acaso preso ao sitio

# ------------------------------------------------------------------ geometria
class Malha:
    def __init__(s): s.v, s.n, s.u, s.c, s.i, s.k = [], [], [], [], [], 0
    def face(s, p, n, cor, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        m = len(p); (ax, ay, az), (bx, by, bz), (cx, cy, cz) = p[:3]; nx, ny, nz = n; l = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; cx -= ax; cy -= ay; cz -= az; bx -= ax; by -= ay; bz -= az
        f = (cy * bz - cz * by) * nx + (cz * bx - cx * bz) * ny + (cx * by - cy * bx) * nz > 0; s.v += [tuple(q) for q in p]; s.n += [(nx / l, ny / l, nz / l)] * m; s.u += [tuple(q) for q in uv[:m]]; s.c += [tuple(cor)] * m
        for j in range(1, m - 1): s.i += (s.k, s.k + j, s.k + j + 1) if f else (s.k, s.k + j + 1, s.k + j)
        s.k += m
class Ref:
    """u ao longo, v para cima, o para fora (como em ruas.py)."""
    def __init__(s, a, t, y): s.a = np.asarray(a, float); s.t = np.asarray(t, float) / np.hypot(*t); s.n = np.array([-s.t[1], s.t[0]]); s.y = y
    def p(s, u, v, o): q = s.a + s.t * u + s.n * o; return (q[0], s.y + v, q[1])
    def d(s, u, v, o): q = s.t * u + s.n * o; return (q[0], v, q[1])
def caixa(M, r, u0, u1, v0, v1, o0, o1, cor, b=0., faces='fcted'):
    F = {'f': (((u0, v0, o1), (u1, v0, o1), (u1, v1, o1), (u0, v1, o1)), (0, 0, 1)), 't': (((u1, v0, o0), (u0, v0, o0), (u0, v1, o0), (u1, v1, o0)), (0, 0, -1)), 'c': (((u0, v1, o1), (u1, v1, o1), (u1, v1, o0), (u0, v1, o0)), (0, 1, 0)),
         'b': (((u0, v0, o0), (u1, v0, o0), (u1, v0, o1), (u0, v0, o1)), (0, -1, 0)), 'e': (((u0, v0, o0), (u0, v0, o1), (u0, v1, o1), (u0, v1, o0)), (-1, 0, 0)), 'd': (((u1, v0, o1), (u1, v0, o0), (u1, v1, o0), (u1, v1, o1)), (1, 0, 0))}
    for f in faces: M.face([r.p(*q) for q in F[f][0]], r.d(*F[f][1]), (*cor, b))
def torno(M, r, u, o, perfil, cor, b=0., n=8, tampa=True):
    """Peca redonda de pe: perfil = (raio, altura) de baixo para cima."""
    a = [(math.cos(k * math.tau / n), math.sin(k * math.tau / n)) for k in range(n)]
    for (r0, v0), (r1, v1) in zip(perfil, perfil[1:]):
        for k in range(n):
            p, q = a[k], a[(k + 1) % n]; h = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; pt = [r.p(u + p[0] * r0, v0, o + p[1] * r0), r.p(u + q[0] * r0, v0, o + q[1] * r0), r.p(u + q[0] * r1, v1, o + q[1] * r1), r.p(u + p[0] * r1, v1, o + p[1] * r1)]
            if r1 < 1e-4: pt = pt[:3]
            elif r0 < 1e-4: pt = [pt[0], pt[2], pt[3]]
            M.face(pt, r.d(h[0], (r0 - r1) / max(abs(v1 - v0), .01), h[1]), (*cor, b))
    if tampa and perfil[-1][0] > .01: M.face([r.p(u + x * perfil[-1][0], perfil[-1][1], o + z * perfil[-1][0]) for x, z in a], (0, 1, 0), (*cor, b), ((0, 0),) * n)
def barra(M, r, a, b, e, cor, bri=.5):
    """Tubo fino de tres lados entre dois pontos (u, v, o)."""
    a, b = np.array(r.p(*a)), np.array(r.p(*b)); d = (b - a) / (np.linalg.norm(b - a) + 1e-9); s = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); t = np.cross(d, s); q = [s * math.cos(k * math.tau / 3) * e + t * math.sin(k * math.tau / 3) * e for k in range(3)]
    for k in range(3): x, y = q[k], q[(k + 1) % 3]; M.face((a + x, a + y, b + y, b + x), x + y, (*cor, bri))
def bola(M, r, u, v, o, raio, cor, b=0., n=6, alto=1.): torno(M, r, u, o, [(.0, v - raio * alto), (raio, v), (.0, v + raio * alto)] if n < 5 else [(.35 * raio, v - raio * .8 * alto), (raio, v - .1 * raio), (raio * .72, v + raio * .68 * alto), (.0, v + raio * alto)], cor, b, n, False)
def placa(M, r, u, v, o, w, h, cel, frente=True):
    u0, v0, u1, v1 = cel; M.face([r.p(u - w / 2, v - h / 2, o), r.p(u + w / 2, v - h / 2, o), r.p(u + w / 2, v + h / 2, o), r.p(u - w / 2, v + h / 2, o)], r.d(0, 0, 1 if frente else -1), (1, 1, 1, 1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)) if r.n @ np.array([-r.t[1], r.t[0]]) > 0 and frente else ((u1, v1), (u0, v1), (u0, v0), (u1, v0)))

# ------------------------------------------------------------------ o mapa pronto
class Mapa:
    def __init__(s, pasta):
        s.pasta = pasta; s.info = json.load(open(pasta + '/mapa.json', encoding='utf-8')); s.est = json.load(open(pasta + '/estradas.json', encoding='utf-8')); s.ox, s.oz = s.info['origem']; s.lx, s.lz = s.info['medida']; s.tam = s.info['tamanho']; s.H = np.fromfile(pasta + '/alturas.f32', '<f4').reshape(s.lz // 2 + 1, s.lx // 2 + 1)
        W, A = int(s.lx / PX), int(s.lz / PX); cheio, rua, pas, casas = (Image.new('L', (W, A)) for _ in range(4)); dc, dr, dp, dh = (ImageDraw.Draw(i) for i in (cheio, rua, pas, casas)); s.fach = []; s.pil = []; s.vivos = set()
        for f in sorted(glob.glob(pasta + '/blocos/*.bin')):
            cx, cz = map(int, os.path.basename(f)[:-4].split('_')); s.vivos.add((cx, cz)); raw = gzip.decompress(open(f, 'rb').read()[4:]); n = struct.unpack('<i', raw[:4])[0]; h = json.loads(raw[4:4 + n]); o = 4 + n; bx, bz = cx * 256 - s.tam / 2 + 128, cz * 256 - s.tam / 2 + 128
            for lay, nv, ni in h['s']:
                v = np.frombuffer(raw, '<f4', nv * 3, o).reshape(-1, 3).astype(float) + (bx, 0, bz); nn = np.frombuffer(raw, '<f4', nv * 3, o + nv * 12).reshape(-1, 3); uv = np.frombuffer(raw, '<f4', nv * 2, o + nv * 24).reshape(-1, 2); u2 = np.frombuffer(raw, '<f4', nv * 2, o + nv * 32).reshape(-1, 2); co = np.frombuffer(raw, '<f4', nv * 4, o + nv * 40).reshape(-1, 4); ix = np.frombuffer(raw, '<i4', ni, o + nv * 56); o += nv * 56 + ni * 4
                if lay in ('cabos', 'marcas', 'tampas', 'agua', 'relva'): continue
                d = dr if lay in ('asfalto', 'terra', 'paralelo', 'tabuleiro') else dp if lay in ('passeio', 'lancil') else dc; q = (v[:, [0, 2]] - (s.ox, s.oz)) / PX; tr = q[ix].reshape(-1, 6)
                for t in tr.tolist(): d.polygon(t, 1, 1)
                if lay in ('fachada', 'anexo', 'nave', 'igreja', 'telhado', 'cobertura', 'metal'): [dh.polygon(t, 1, 1) for t in tr.tolist()]
                if lay == 'fachada':
                    for k in range(0, nv - 3, 4): s.fach.append((v[k + 1], v[k], uv[k + 1, 1], u2[k], co[k]))
                if lay == 'detalhe':      # capas dos pilares de portao (ruas.portao): quadrados de 48 cm
                    k = np.nonzero(nn[:, 1] > .99)[0]; k = k[:len(k) // 4 * 4].reshape(-1, 4); k = k[(k[:, 3] - k[:, 0]) == 3]; a, b, c = v[k[:, 0]], v[k[:, 1]], v[k[:, 2]]; ok = (abs(np.linalg.norm(b - a, axis=1) - .48) < .004) & (abs(np.linalg.norm(c - b, axis=1) - .48) < .004)
                    for z in k[ok]: s.pil.append((*v[z].mean(0), *((v[z[1]] - v[z[0]])[[0, 2]] / .48)))
        s.cheio, s.rua, s.pas, s.casas = (np.array(i, bool) for i in (cheio, rua, pas, casas)); s.novo = np.zeros_like(s.cheio)
        for a in s.info['adereços']:
            r = {'candeeiro': .5, 'poste': .5, 'madeira': .4, 'paragem': 6, 'carro': 3, 'torre': 4, 'semaforo': 2}.get(a['t'], 1.2); s.ocupa(a['x'], a['z'], r)
        for a in s.info['locais_jogo']: s.ocupa(a['x'], a['z'], 11)
        for x, z in s.sitios_do_jogo(): s.ocupa(x, z, 7)
        f = os.path.join(AQUI, '../jogo/pessoas/portas.bin')      # 2 m livres a frente de cada porta, para as pessoas entrarem (tools/portas.py)
        if os.path.exists(f):
            for x, _, z, nx, nz, w, *_ in np.fromfile(f, '<f4').reshape(-1, 8).tolist():
                if s.dentro(x, z, 6): s.marca(Ref((x, z), (-nz, nx), 0), -.45, .45, .2, 2.) if Ref((0, 0), (-nz, nx), 0).n @ (nx, nz) > 0 else s.marca(Ref((x, z), (nz, -nx), 0), -.45, .45, .2, 2.)
        s.ocupa(s.info['partida'][0], s.info['partida'][2], 12); log('mapa lido:', len(s.fach), 'paredes', len(s.pil), 'pilares')
    def sitios_do_jogo(s):
        """Todos os pares de coordenadas escritos no codigo do jogo: garagens, oficinas, missoes, cafes. Mais vale deixar sitios a mais livres."""
        N = r'(-?\d+(?:\.\d+)?)'; out = []
        for f in glob.glob(os.path.join(AQUI, '../jogo/codigo/*.gd')):
            t = open(f, encoding='utf-8').read(); out += re.findall(r'Vector2\(%s, *%s\)' % (N, N), t) + re.findall(r'Vector3\(%s, *-?[\d.]+, *%s\)' % (N, N), t) + re.findall(r'\bx *[=:] *%s, *(?:y *[=:] *-?[\d.]+, *)?z *[=:] *%s' % (N, N), t) + re.findall(r'\[%s, *%s[,\]]' % (N, N), t)
        return [(x, z) for x, z in ((float(a), float(b)) for a, b in out) if abs(x) + abs(z) > 300 and s.dentro(x, z)]
    def dentro(s, x, z, f=4): return s.ox + f < x < s.ox + s.lx - f and s.oz + f < z < s.oz + s.lz - f and (int((x + s.tam / 2) // 256), int((z + s.tam / 2) // 256)) in s.vivos
    def y(s, x, z):
        u, v = min(max((x - s.ox) / 2, 0), s.H.shape[1] - 1.001), min(max((z - s.oz) / 2, 0), s.H.shape[0] - 1.001); j, i = int(u), int(v); fu, fv = u - j, v - i; H = s.H; b, c = H[i, j + 1], H[i + 1, j]
        if fu + fv <= 1: return float(H[i, j] + (b - H[i, j]) * fu + (c - H[i, j]) * fv)
        d = H[i + 1, j + 1]; return float(d + (c - d) * (1 - fu) + (b - d) * (1 - fv))
    def jan(s, x, z, r): return slice(max(0, int((z - r - s.oz) / PX)), int((z + r - s.oz) / PX) + 1), slice(max(0, int((x - r - s.ox) / PX)), int((x + r - s.ox) / PX) + 1)
    def ocupa(s, x, z, r): s.novo[s.jan(x, z, r)] = True
    def pontos(s, r, u0, u1, o0, o1):
        u, o = np.meshgrid(np.arange(u0, u1 + .01, .3), np.arange(o0, o1 + .01, .3)); q = r.a + u.reshape(-1, 1) * r.t + o.reshape(-1, 1) * r.n; return q
    def livre(s, r, u0, u1, o0, o1, rua=True, pas=True, folga=0.):
        q = s.pontos(r, u0 - folga, u1 + folga, o0 - folga, o1 + folga); j, i = ((q[:, 0] - s.ox) / PX).astype(int), ((q[:, 1] - s.oz) / PX).astype(int)
        if i.min() < 0 or j.min() < 0 or i.max() >= s.cheio.shape[0] or j.max() >= s.cheio.shape[1] or not s.dentro(*r.p((u0 + u1) / 2, 0, (o0 + o1) / 2)[::2]): return False
        return not (s.cheio[i, j].any() or s.novo[i, j].any() or (rua and s.rua[i, j].any()) or (pas and s.pas[i, j].any()))
    def marca(s, r, u0, u1, o0, o1): q = s.pontos(r, u0, u1, o0, o1); s.novo[((q[:, 1] - s.oz) / PX).astype(int), ((q[:, 0] - s.ox) / PX).astype(int)] = True
    def chao(s, r, u0, u1, o0, o1): h = [s.y(*(r.a + r.t * u + r.n * o)) for u in (u0, (u0 + u1) / 2, u1) for o in (o0, (o0 + o1) / 2, o1)]; return min(h), max(h)
    def em(s, G, x, z): i, j = int((z - s.oz) / PX), int((x - s.ox) / PX); return 0 <= i < G.shape[0] and 0 <= j < G.shape[1] and bool(G[i, j])
    def vista(s, a, b): n = int(math.dist(a, b) / .25) + 1; return not any(s.em(s.cheio, a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1))      # nenhum muro nem casa pelo meio

# ------------------------------------------------------------------ luz dos candeeiros
LED = ('primary', 'secondary')
def luzes(m, portas=()):
    """Cada ponto guarda quanta luz recebe (r, em raiz quadrada), de que lado vem (g, b) e quanto dela e branca (a). A sombra das casas ja vai contada."""
    cand = [a for a in m.info['adereços'] if a['t'] == 'candeeiro']; W, A = int(m.lx / LUZ_PX), int(m.lz / LUZ_PX); E, X, Z, B = (np.zeros((A, W), np.float32) for _ in range(4)); R = 10; k = np.arange(-R, R + 1)
    for a in cand:
        x, z = a['x'] - math.sin(a['r']) * 1.7, a['z'] - math.cos(a['r']) * 1.7; j, i = int((x - m.ox) / LUZ_PX), int((z - m.oz) / LUZ_PX)
        if not (R < j < W - R - 1 and R < i < A - R - 1): continue
        px, pz = np.meshgrid(m.ox + (j + k + .5) * LUZ_PX, m.oz + (i + k + .5) * LUZ_PX); dx, dz = x - px, z - pz; d = np.hypot(dx, dz); e = np.exp(-(d / 10.5) ** 2) + .26 * np.exp(-(d / 17) ** 2); e *= np.clip((31 - d) / 6, 0, 1)
        vis = np.zeros_like(d)      # quantas casas ha no caminho: cada ponto anda em direcao ao candeeiro; o proprio sitio (a parede iluminada) nao conta
        for f in np.linspace(.12, .9, 14):
            q, p = ((px + dx * f - m.ox) / PX).astype(int), ((pz + dz * f - m.oz) / PX).astype(int); vis += m.casas[p, q] & (d * f > 2.2)
        e *= np.where(vis > 1, .10, np.where(vis > 0, .5, 1)); sl = slice(i - R, i + R + 1), slice(j - R, j + R + 1); E[sl] += e; X[sl] += e * dx / (d + 2); Z[sl] += e * dz / (d + 2); B[sl] += e * (0 if a.get('b') else 1)
    k = np.arange(-2, 3)
    for x, z, f in portas:      # candeeiros das portas e dos portoes: pouca luz, so a volta
        j, i = int((x - m.ox) / LUZ_PX), int((z - m.oz) / LUZ_PX)
        if not (3 < j < W - 4 and 3 < i < A - 4): continue
        px, pz = np.meshgrid(m.ox + (j + k + .5) * LUZ_PX, m.oz + (i + k + .5) * LUZ_PX); dx, dz = x - px, z - pz; d = np.hypot(dx, dz); e = f * np.exp(-(d / 2.9) ** 2); sl = slice(i - 2, i + 3), slice(j - 2, j + 3); E[sl] += e; X[sl] += e * dx / (d + 2); Z[sl] += e * dz / (d + 2)
    n = np.maximum(E, 1e-4); im = np.dstack([np.sqrt(np.clip(E / 1.7, 0, 1)), X / n * .5 + .5, Z / n * .5 + .5, B / n]); im[E < 2e-4] = (0, .5, .5, 0); im = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
    b = struct.pack('<2i', W, A) + im.tobytes(); open(m.pasta + '/luz_rua.bin', 'wb').write(struct.pack('<i', len(b)) + gzip.compress(b, 6, mtime=0)); log('luz de', len(cand), 'candeeiros', W, 'x', A)

# ------------------------------------------------------------------ pecas pequenas
FLORES = [(.72, .08, .12), (.80, .25, .45), (.85, .55, .10), (.78, .76, .74), (.45, .12, .50)]; VERDE = [(.16, .30, .09), (.20, .34, .12), (.13, .25, .10)]; BARRO = [(.56, .28, .17), (.50, .25, .15), (.70, .68, .64), (.32, .33, .34)]
esc = lambda l, d: l[int(d * len(l)) % len(l)]
def vaso(M, r, u, o, d, e=1.):
    cor = esc(BARRO, d * 7.3 % 1); q = d * 13.7 % 1; torno(M, r, u, o, [(.11 * e, 0), (.18 * e, .33 * e)], cor, 0, 6)
    if q < .35: bola(M, r, u, .52 * e, o, .24 * e, esc(VERDE, d), .3, 5); [bola(M, r, u + x * e, (.58 + y) * e, o + z * e, .06 * e, esc(FLORES, d * 5), 0, 4) for x, y, z in ((.14, .04, .1), (-.12, .1, .12), (-.02, .0, .2))]
    elif q < .6: torno(M, r, u, o, [(.20 * e, .42 * e), (.17 * e, .9 * e), (0, 1.4 * e)], esc(VERDE, d), .3, 5, False)
    elif q < .8: barra(M, r, (u, .3 * e, o), (u, .85 * e, o), .02, (.28, .20, .13), 0); bola(M, r, u, 1.08 * e, o, .30 * e, esc(VERDE, d), .3, 6)
    else: [barra(M, r, (u, .3 * e, o), (u + .3 * e * math.cos(k), (.85 - .1 * (k % 2)) * e, o + .3 * e * math.sin(k)), .022, esc(VERDE, d * 3), .3) for k in range(6)]
def floreira(M, r, u, v, d):
    caixa(M, r, u - .5, u + .5, v - .16, v, .09, .27, esc(BARRO, d * 3 % 1), 0, 'fcbed'); caixa(M, r, u - .47, u + .47, v, v + .13, .11, .30, esc(VERDE, d), .3, 'fced'); [bola(M, r, u + x, v + .12, .27, .055, esc(FLORES, d * 5), 0, 4) for x in (-.36, -.12, .12, .34)]
def antena(M, r, u, v):
    barra(M, r, (u, v - .25, 0), (u, v, .28), .02, INOX); c = np.array(r.p(u, v + .05, .34)); ei = np.array(r.d(.35, .45, 1.)); ei /= np.linalg.norm(ei); a = np.cross(ei, (0, 1, 0)); a /= np.linalg.norm(a); b = np.cross(a, ei); q = [c + (a * math.cos(k * math.tau / 9) + b * math.sin(k * math.tau / 9)) * .36 + ei * .07 for k in range(9)]
    M.face(q, ei, (.74, .74, .72, .1), ((0, 0),) * 9); M.face(q, -ei, (.60, .60, .58, .1), ((0, 0),) * 9); barra(M, r, (u, v - .22, .36), (u + .18, v + .24, .84), .012, INOX); 
def lanterna(M, L, r, u, v, o=0.):
    caixa(M, r, u - .05, u + .05, v - .08, v + .10, o, o + .05, PRETO, .2, 'fced'); barra(M, r, (u, v + .08, o + .03), (u, v + .16, o + .16), .012, PRETO); torno(M, r, u, o + .16, [(.09, v + .14), (.0, v + .2)], PRETO, .2, 4); torno(L, r, u, o + .16, [(.05, v - .05), (.075, v + .14)], (1., .78, .46), 0, 4, False)
def mesa(M, r, u, o, d):
    c = (.82, .82, .80) if d < .6 else (.10, .24, .14); torno(M, r, u, o, [(.03, 0), (.03, .68)], c, .1, 5, False); torno(M, r, u, o, [(.48, .68), (.48, .72)], c, .1, 10)
    for k in range(3 + int(d * 9) % 2):
        a = k * 1.7 + d * 6; p = np.array(r.p(u + .86 * math.cos(a), 0, o + .86 * math.sin(a)))[[0, 2]]; q = np.array(r.p(u, 0, o))[[0, 2]]; z = q - p; R2 = Ref(p, (z[1], -z[0]), r.y); caixa(M, R2, -.22, .22, .40, .44, -.2, .22, c, .1, 'fcbed'); caixa(M, R2, -.22, .22, .44, .86, -.22, -.18, c, .1, 'fcted'); [barra(M, R2, (x, 0, w), (x, .42, w), .018, c, .1) for x in (-.19, .19) for w in (-.17, .19)]
    if d * 17 % 1 < .5: g = esc([(.70, .62, .46), (.10, .28, .18), (.55, .10, .10), (.14, .22, .42)], d * 29 % 1); barra(M, r, (u, .7, o), (u, 2.35, o), .02, (.5, .42, .32), 0); torno(M, r, u, o, [(1.35, 1.98), (0, 2.42)], g, 0, 8, False); torno(M, r, u, o, [(0, 2.37), (1.33, 1.96)], tuple(x * .5 for x in g), 0, 8, False)
def estendal(M, r, u, o, d):
    for x in (-1.5, 1.5): barra(M, r, (u + x, 0, o), (u + x, 1.9, o), .03, (.62, .63, .62)); barra(M, r, (u + x, 1.85, o - .45), (u + x, 1.85, o + .45), .025, (.62, .63, .62))
    for z in (-.4, 0, .4): barra(M, r, (u - 1.5, 1.86, o + z), (u + 1.5, 1.86, o + z), .006, (.7, .7, .7), 0)
    x = -1.3; k = 0
    while x < 1.1:
        w = .32 + .5 * (d * (31 + k) % 1); h = .5 + .55 * (d * (47 + 3 * k) % 1); c = esc([(.86, .86, .84), (.24, .36, .58), (.66, .20, .20), (.84, .74, .40), (.55, .68, .74), (.16, .17, .22)], d * (11 + 7 * k) % 1); w = min(w, 1.35 - x)
        if d * (5 + k * 13) % 1 < .8: o_ = o + (-.4, 0, .4)[k % 3]; q = [r.p(u + x, 1.86 - h, o_ + .04), r.p(u + x + w, 1.86 - h, o_ + .02), r.p(u + x + w, 1.87, o_), r.p(u + x, 1.87, o_)]; M.face(q, r.d(0, 0, 1), (*c, 0)); M.face(q, r.d(0, 0, -1), (*(y * .9 for y in c), 0))
        x += w + .1; k += 1
def lenha(M, r, u, o, d):
    for j in range(3):
        for k in range(7 - j): x = u - .9 + k * .27 + j * .135; c = (.42, .30, .19) if (k + j) % 3 else (.50, .38, .25); torno_d(M, r, x, .13 + j * .235, o, .125, .42, c)
def torno_d(M, r, u, v, o, raio, w, c, n=6):
    a = [(math.cos(k * math.tau / n + .5), math.sin(k * math.tau / n + .5)) for k in range(n)]; M.face([r.p(u + x * raio, v + y * raio, o + w / 2) for x, y in a], r.d(0, 0, 1), (*(min(1, x * 1.5) for x in c), 0), ((0, 0),) * n)
    for k in range(n): p, q = a[k], a[(k + 1) % n]; M.face([r.p(u + p[0] * raio, v + p[1] * raio, o - w / 2), r.p(u + q[0] * raio, v + q[1] * raio, o - w / 2), r.p(u + q[0] * raio, v + q[1] * raio, o + w / 2), r.p(u + p[0] * raio, v + p[1] * raio, o + w / 2)], r.d(p[0] + q[0], p[1] + q[1], 0), (*c, 0))
def casota(M, r, u, o, d):
    c = esc([(.50, .34, .20), (.60, .58, .54), (.38, .14, .10)], d); caixa(M, r, u - .38, u + .38, 0, .55, o - .45, o + .45, c); caixa(M, r, u - .17, u + .17, .03, .42, o + .45, o + .455, (.03, .03, .03), 0, 'f')
    for s in (1, -1): M.face([r.p(u + s * .48, .5, o - .52), r.p(u + s * .48, .5, o + .52), r.p(u, .86, o + .52), r.p(u, .86, o - .52)], r.d(s * .6, 1, 0), (.34, .14, .10, 0))
    for z, n in ((.45, 1), (-.45, -1)): M.face([r.p(u - .38, .55, o + z), r.p(u + .38, .55, o + z), r.p(u, .84, o + z)], r.d(0, 0, n), (*c, 0))
def churrasqueira(M, r, u, o, d):
    c = (.52, .27, .18) if d < .6 else GRAN; caixa(M, r, u - .6, u - .45, 0, .95, o - .35, o + .35, c); caixa(M, r, u + .45, u + .6, 0, .95, o - .35, o + .35, c); caixa(M, r, u - .6, u + .6, .85, .95, o - .35, o + .38, (.56, .55, .52), 0, 'fctbed'); caixa(M, r, u - .6, u + .6, .95, 1.6, o - .35, o - .25, c)
    for a, b in ((-.6, -.48), (.48, .6)): caixa(M, r, u + a, u + b, .95, 1.6, o - .25, o + .3, c)
    caixa(M, r, u - .62, u + .62, 1.6, 1.7, o - .37, o + .32, c, 0, 'fctbed'); caixa(M, r, u - .2, u + .2, 1.7, 2.55, o - .3, o + .05, c); caixa(M, r, u - .26, u + .26, 2.55, 2.62, o - .36, o + .11, (.56, .55, .52), 0, 'fctbed'); caixa(M, r, u - .44, u + .44, .95, .97, o - .24, o + .3, (.04, .04, .04), 0, 'c')
def banco(M, r, u, o, d): c = (.36, .22, .12); [caixa(M, r, u + x - .04, u + x + .04, 0, .42, o - .18, o + .2, (.20, .21, .22), .2) for x in (-.6, .6)]; [caixa(M, r, u - .75, u + .75, .42, .46, o + z, o + z + .11, c, 0, 'fctbed') for z in (-.18, -.04, .1)]; [caixa(M, r, u - .75, u + .75, v, v + .1, o - .25, o - .21, c, 0, 'fcted') for v in (.58, .74)]
def poco(M, r, u, o, d): torno(M, r, u, o, [(.75, 0), (.75, .75), (.68, .75)], GRAN, 0, 10); torno(M, r, u, o, [(.56, .76), (.56, .765)], (.03, .03, .03), 0, 10); [barra(M, r, (u + x, .7, o), (u + x, 1.75, o), .035, (.25, .17, .11), 0) for x in (-.7, .7)]; barra(M, r, (u - .75, 1.72, o), (u + .75, 1.72, o), .05, (.25, .17, .11), 0); barra(M, r, (u, 1.7, o), (u, 1.1, o), .008, (.6, .6, .55), 0); torno(M, r, u, o, [(.10, .86), (.13, 1.1)], INOX, .5, 7)
def caixote(M, r, u, o, c):
    """Caixote de rodas de 120 litros."""
    P = [(.19, .08, .20), (.24, .88, .26)]; pt = [[r.p(u + sx * w, v, o + sz * f) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for w, v, f in P]
    for k, n in enumerate(((0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0))): j = (k + 1) % 4; M.face((pt[0][k], pt[0][j], pt[1][j], pt[1][k]), r.d(*n), (*c, .12))
    t = tuple(x * .8 for x in c); caixa(M, r, u - .26, u + .26, .88, .94, o - .28, o + .29, t, .15, 'fctbed'); caixa(M, r, u - .2, u + .2, .90, .97, o - .33, o - .29, t, .15, 'fcted'); [torno_l(M, r, u + s * .2, .09, o - .2, .09, .05) for s in (1, -1)]
def torno_l(M, r, u, v, o, raio, w, c=(.04, .04, .04), n=8):
    a = [(math.cos(k * math.tau / n), math.sin(k * math.tau / n)) for k in range(n)]
    for s in (1, -1): M.face([r.p(u + s * w / 2, v + y * raio, o + x * raio) for x, y in a], r.d(s, 0, 0), (*c, .1), ((0, 0),) * n)
    for k in range(n): p, q = a[k], a[(k + 1) % n]; M.face([r.p(u - w / 2, v + p[1] * raio, o + p[0] * raio), r.p(u - w / 2, v + q[1] * raio, o + q[0] * raio), r.p(u + w / 2, v + q[1] * raio, o + q[0] * raio), r.p(u + w / 2, v + p[1] * raio, o + p[0] * raio)], r.d(0, p[1] + q[1], p[0] + q[0]), (*c, .1))
def contentor(M, r, u, c):
    """Contentor de 800 litros, tampa redonda e rodas; 1,36 m de frente."""
    P = [(.56, .17, .34), (.66, 1.05, .46)]; pt = [[r.p(u + sx * w, v, sz * f) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for w, v, f in P]
    for k, n in enumerate(((0, .1, 1), (1, .1, 0), (0, .1, -1), (-1, .1, 0))): j = (k + 1) % 4; M.face((pt[0][k], pt[0][j], pt[1][j], pt[1][k]), r.d(*n), (*c, .12))
    t = tuple(x * .78 for x in c); caixa(M, r, u - .70, u + .70, 1.05, 1.11, -.50, .50, t, .15, 'ftbed'); a = [(-.50 + k / 6, 1.11 + .20 * math.sin(k * math.pi / 6)) for k in range(7)]
    for (o0, v0), (o1, v1) in zip(a, a[1:]): M.face([r.p(u - .70, v0, o0), r.p(u + .70, v0, o0), r.p(u + .70, v1, o1), r.p(u - .70, v1, o1)], r.d(0, 1, -(v1 - v0) / (o1 - o0)), (*t, .15))
    for s in (1, -1): M.face([r.p(u + s * .70, v, o) for o, v in a], r.d(s, 0, 0), (*t, .15), ((0, 0),) * 7); barra(M, r, (u + s * .66, .86, -.2), (u + s * .78, .86, -.2), .03, t, .1); [torno_l(M, r, u + s * .48, .1, z, .1, .05) for z in (-.3, .3)]
    for x in (-.3, 0, .3): caixa(M, r, u + x - .02, u + x + .02, .3, .95, .40, .455, t, .1, 'fed')
    caixa(M, r, u - .55, u + .55, .92, .97, .47, .49, (.78, .76, .30), .6, 'fc')      # fita refletora
def papeleira(M, r, u, o): barra(M, r, (u, 0, o), (u, 1.05, o), .035, (.16, .17, .18)); torno(M, r, u, o + .2, [(.13, .45), (.17, .95)], (.10, .22, .15), .15, 8, False); torno(M, r, u, o + .2, [(.175, .95), (.14, .96)], (.04, .04, .04), .1, 8)

# ------------------------------------------------------------------ textura dos sinais
AW, AH = 2048, 1024
class Atlas:
    """Setas com terras (512 x 96), sinais novos (256 x 256) e paineis de azulejo."""
    def __init__(s, nomes):
        s.nomes = nomes; s.im = Image.new('RGBA', (AW, AH), (128, 128, 128, 0)); d = ImageDraw.Draw(s.im); F = os.path.join(AQUI, 'letras/LiberationSans-Bold.ttf'); ft = lambda k: ImageFont.truetype(F, k); W, K, R = (240, 240, 236, 255), (14, 14, 14, 255), (184, 16, 24, 255); s.cel = {}
        for i, n in enumerate(nomes):
            for lado in (0, 1):      # 0 aponta para a direita de quem le
                x, y = (i * 2 + lado) % 4 * 512, 512 + (i * 2 + lado) // 4 * 96; q = [(2, 2), (440, 2), (509, 48), (440, 93), (2, 93)]; w = [(9, 9), (436, 9), (498, 48), (436, 86), (9, 86)]; X = lambda l: [(x + (511 - a if lado else a), y + b) for a, b in l]; d.polygon(X(q), fill=K); d.polygon(X(w), fill=W); k = 56
                while ft(k).getlength(n) > 400: k -= 1
                d.text((x + (290 if lado else 222), y + 47), n, font=ft(k), fill=K, anchor='mm'); s.cel[(n, lado)] = ((x + 1) / AW, (y + 1) / AH, (x + 511) / AW, (y + 95) / AH)
        S = 4
        def sinal(nome, i, f): im = Image.new('RGBA', (256 * S, 256 * S), (128, 128, 128, 0)); g = ImageDraw.Draw(im); f(g, lambda *p: [(a * S, b * S) for a, b in p]); s.im.paste(im.resize((256, 256), Image.LANCZOS), (i % 8 * 256, i // 8 * 256)); x, y = i % 8 * 256, i // 8 * 256; s.cel[nome] = ((x + 2) / AW, (y + 2) / AH, (x + 254) / AW, (y + 254) / AH)
        tri = lambda g, q: (g.polygon(q((128, 14), (253, 234), (3, 234)), fill=R), g.polygon(q((128, 62), (212, 210), (44, 210)), fill=W))
        def baia(v): X = lambda a: 128 + (a - 128) * v; return lambda g, q: (g.rectangle(q((4, 4), (252, 252)), fill=W), [g.polygon(q((X(a), 12), (X(a + 52), 12), (X(a + 104), 128), (X(a + 52), 244), (X(a), 244), (X(a + 52), 128)), fill=R) for a in (24, 120)])
        sinal('baia_dir', 0, baia(1)); sinal('baia_esq', 1, baia(-1))
        sinal('lomba', 2, lambda g, q: (tri(g, q), g.rectangle(q((66, 190), (190, 202)), fill=K), g.pieslice([86 * S, 150 * S, 170 * S, 234 * S], 180, 360, fill=K), g.rectangle(q((60, 202), (196, 209)), fill=W)))
        def criancas(g, q): tri(g, q); [(g.ellipse(q((x - 9, 108 + k), (x + 9, 126 + k)), fill=K), g.line(q((x, 128 + k), (x + 3, 164)), fill=K, width=15 * S), g.line(q((x + 3, 162), (x - 12, 198)), fill=K, width=9 * S), g.line(q((x + 3, 162), (x + 20, 196)), fill=K, width=9 * S), g.line(q((x - 18, 150), (x, 136 + k), (x + 20, 152)), fill=K, width=7 * S)) for x, k in ((108, 0), (150, 10))]
        sinal('criancas', 3, criancas)
        def espelho(g, q):
            g.ellipse(q((3, 3), (253, 253)), fill=(196, 62, 22, 255)); [g.line(q((20 + 0, 20 + k), (236, 20 + k)), fill=c, width=6 * S) for k, c in []]
            for k in range(2 * 104 * S): yy = 24 * S + k; h = k / (208 * S); w = math.sqrt(max(0, 1 - (2 * h - 1) ** 2)) * 104 * S; c = (int(150 - 60 * h), int(176 - 62 * h), int(198 - 70 * h)) if h < .5 else (int(88 - 30 * h), int(96 - 34 * h), int(84 - 34 * h)); g.line([(128 * S - w, yy), (128 * S + w, yy)], fill=(*c, 255))
            g.polygon(q((116, 130), (140, 130), (176, 222), (80, 222)), fill=(70, 72, 74, 255)); g.polygon(q((34, 104), (92, 118), (92, 134), (34, 150)), fill=(176, 168, 152, 255)); g.polygon(q((222, 104), (164, 118), (164, 134), (222, 150)), fill=(150, 120, 96, 255))
        sinal('espelho', 4, espelho)
        sinal('marco', 5, lambda g, q: (g.rectangle(q((0, 0), (255, 255)), fill=W), g.rectangle(q((0, 0), (255, 84)), fill=(200, 24, 24, 255))))
        sinal('refletor', 6, lambda g, q: g.rectangle(q((0, 0), (255, 255)), fill=(230, 120, 20, 255)))
        for z in range(4):      # paineis de azulejo azul e branco, com moldura; desenho proprio
            def painel(g, q, z=z):
                A, B, C_ = (28, 56, 128, 255), (236, 236, 226, 255), (74, 110, 176, 255); g.rectangle(q((0, 0), (255, 255)), fill=B); g.rectangle(q((8, 8), (247, 247)), outline=A, width=7 * S); g.rectangle(q((22, 22), (233, 233)), outline=C_, width=3 * S)
                for a, b in ((30, 30), (226, 30), (30, 226), (226, 226)): g.ellipse(q((a - 12, b - 12), (a + 12, b + 12)), fill=(212, 166, 40, 255)); g.ellipse(q((a - 5, b - 5), (a + 5, b + 5)), fill=A)
                if z == 0: g.rectangle(q((120, 56), (136, 196)), fill=A); g.rectangle(q((84, 92), (172, 108)), fill=A); g.polygon(q((92, 212), (164, 212), (150, 194), (106, 194)), fill=C_)
                if z == 1: g.ellipse(q((92, 44), (164, 116)), outline=(212, 166, 40, 255), width=5 * S); g.ellipse(q((112, 60), (144, 96)), fill=C_); g.polygon(q((128, 78), (176, 208), (80, 208)), fill=A); g.polygon(q((128, 112), (148, 208), (108, 208)), fill=B)
                if z == 2: [g.ellipse(q((128 + 46 * math.cos(k) - 24, 128 + 46 * math.sin(k) - 24), (128 + 46 * math.cos(k) + 24, 128 + 46 * math.sin(k) + 24)), fill=A if int(k * 2) % 2 else C_) for k in np.arange(0, 6.2, 1.0472)]; g.ellipse(q((104, 104), (152, 152)), fill=(212, 166, 40, 255))
                if z == 3: g.polygon(q((56, 196), (56, 128), (100, 92), (144, 128), (144, 196)), fill=C_); g.rectangle(q((150, 84), (184, 196)), fill=A); g.polygon(q((144, 84), (167, 48), (190, 84)), fill=A); g.rectangle(q((90, 156), (110, 196)), fill=B); g.line(q((44, 200), (212, 200)), fill=A, width=5 * S)
                [g.line(q((k, 0), (k, 255)), fill=(196, 198, 196, 255), width=S) for k in (64, 128, 192)]; [g.line(q((0, k), (255, k)), fill=(196, 198, 196, 255), width=S) for k in (64, 128, 192)]
            sinal(f'azulejo{z}', 8 + z, painel)

# ------------------------------------------------------------------ o que se poe
class Recheio:
    def __init__(s, m): s.m = m; s.cel = C.defaultdict(Malha); s.col = C.defaultdict(list); s.S = C.Counter(); s.carros = []; s.portas = []; s.onde = C.defaultdict(list)
    def M(s, r, lay):
        if os.environ.get('POVOAR_ONDE'): s.onde[sys._getframe(1).f_code.co_name + ' ' + lay].append((round(float(r.a[0]), 1), round(float(r.a[1]), 1), round(float(r.n[0]), 2), round(float(r.n[1]), 2)))
        k = int((r.a[0] + s.m.tam / 2) // CEL), int((r.a[1] + s.m.tam / 2) // CEL); return s.cel[(*k, lay)]
    def choca(s, r, u0, u1, v1, o0, o1):      # caixa de choque, em triangulos
        M = Malha(); caixa(M, r, u0, u1, -.3, v1, o0, o1, (0, 0, 0), 0, 'fcted'); k = int((r.a[0] + s.m.tam / 2) // 256), int((r.a[1] + s.m.tam / 2) // 256); s.col[k].append(np.array(M.v)[M.i])
def paredes(m):
    for a3, b3, du, u2, co in m.fach:
        a, b = a3[[0, 2]], b3[[0, 2]]; L = float(np.hypot(*(b - a)))
        if L < 1.5: continue
        r = Ref(a, b - a, a3[1] - du); H = float(u2[1]); e = int(H / 100 + .02) if H > 50 else 0; c = [int(x * 255 + .5) for x in co]; r.L = L; r.H = H - 100 * e; r.lat = e & 1; r.mon = e >= 2; r.porta = c[1] & 15; r.gar = c[1] >> 4; r.vn = c[2] >> 4; r.nb = min(15, int((L - .4) / 2.7)); r.casa = c[3]; yield r
def casas(R):
    m = R.m; S = R.S
    for r in paredes(m):
        d = lambda k: dado(*r.a, k)
        if r.nb < 1 or r.H < 2.2: continue
        bw = r.L / r.nb; frente = r.porta > 0 or r.gar > 0; meio = r.a + r.t * r.L / 2
        if r.mon: continue      # as lojas ja tem montra, toldo e mesas
        if r.lat and r.H > 2.6 and d(1) < .05 and not m.em(m.novo, *r.p(r.L / 2, 0, -2.)[::2]): m.ocupa(*r.p(r.L / 2, 0, -3.)[::2], 5); antena(R.M(r, 'med'), r, .7 + d(2) * (r.L - 1.4), r.H - .55); S['antenas'] += 1
        elif r.lat and d(15) < .11 and r.L > 3:      # caixotes encostados ao lado da casa
            u = .7 + d(16) * (r.L - 2); n = 1 + (d(17) < .6)
            if m.livre(r, u - .4, u + .4 + .62 * (n - 1), 1., 1.5) and abs(_ch(m, r, u, .5) - r.y) < .5:
                z = Ref(r.a, r.t, _ch(m, r, u, .5)); [caixote(R.M(z, 'med'), z, u + .62 * q, .42, esc([(.10, .22, .12), (.16, .17, .18), (.08, .18, .42), (.62, .50, .08)], d(18 + q))) for q in range(n)]; R.choca(z, u - .3, u + .3 + .62 * (n - 1), .95, .1, .75); m.marca(r, u - .4, u + .4 + .62 * (n - 1), .3, 1.); S['caixotes'] += n
        if frente:
            if d(3) < .16 and r.L > 4:      # floreiras nas janelas da frente toda: 0 = janela, ver tipo_vao em ruas.py
                for fl in range(int((r.H + .35) / PISO)):
                    for b in range(r.nb):
                        if _vao(r, b, fl) == 0: floreira(R.M(r, 'peq'), r, (b + .5) * bw, fl * PISO + .93, dado(*r.a, 90 + b + 9 * fl)); S['floreiras'] += 1
            if r.porta:
                u = (r.porta - .5) * bw; q = r.p(u, 0, .6); y0 = m.y(q[0], q[2]) - r.y; lado = 1 if d(4) < .5 else -1
                if d(5) < .5: lanterna(R.M(r, 'peq'), R.M(r, 'luz'), r, u - lado * .80, 2.0); R.portas.append((*r.p(u - lado * .8, 0, .6)[::2], .42)); S['luzes de porta'] += 1
                if d(6) < .14: placa(R.M(r, 'sinal'), r, u + lado * 1.13, 1.75, .02, .40, .40, R.A.cel['azulejo%d' % int(d(7) * 4)]); S['azulejos'] += 1; R.onde['azul'].append((*[round(float(x), 1) for x in r.p(u + lado * 1.05, 0, 0)[::2]], *[round(float(x), 2) for x in r.n]))
                if abs(y0) < .5:
                    for k, x in enumerate((-1.12, 1.12, -1.55, 1.55)):
                        if d(8) < (.42, .42, .13, .13)[k] + (.2 if d(9) < .5 else 0) and .3 < u + x < r.L - .3 and not (r.gar and abs((r.gar - .5) * bw - u - x) < 1.6) and _so_chao(m, r, u + x, .34): z = Ref(r.a, r.t, _ch(m, r, u + x, .34)); vaso(R.M(r, 'peq'), z, u + x, .34, dado(*r.a, 20 + k), .9 + .3 * d(21 + k)); m.ocupa(*z.p(u + x, 0, .34)[::2], .2); S['vasos'] += 1
            if r.gar:      # carro a frente da garagem
                para(R, r, (r.gar - .5) * bw, d(12), 'casa')
            elif r.L > 5 and d(13) < .4: para(R, r, r.L * (.25 if r.porta * 2 > r.nb else .75), d(14), 'casa')
        # quintal: uma ou duas pecas a frente ou atras, onde haja chao livre
        for k in range(2 if frente else 1):
            if d(30 + k) > (.5 if not r.lat else .22): continue
            u, o = d(31 + k) * r.L, 2.2 + d(33 + k) * 5; t, (f, a, b, alto, choca) = _peca(d(35 + k))
            if t == 'lenha': o = .5
            if not m.livre(r, u - a, u + a, o - b, o + b, folga=.35 if t != 'lenha' else 0) or any(m.em(G, *r.p(u, 0, o + x)[::2]) for G in (m.rua, m.pas) for x in (0, 1, 2)): continue
            lo, hi = m.chao(r, u - a, u + a, o - b, o + b)
            if hi - lo > .22: continue
            z = Ref(r.a, r.t, (lo + hi) / 2 - .01); f(R.M(z, 'med'), z, u, o, dado(*r.a, 40 + k)); m.marca(r, u - a, u + a, o - b, o + b); S[t] += 1
            if choca: R.choca(z, u - a * .8, u + a * .8, alto, o - b * .8, o + b * .8)
PECAS = [('mesas de jardim', .20, (mesa, 1.2, 1.2, .7, 0)), ('estendais', .22, (estendal, 1.6, .5, 1.8, 0)), ('lenha', .10, (lenha, 1.05, .3, .7, 1)), ('casotas', .09, (casota, .5, .6, .8, 1)), ('churrasqueiras', .10, (churrasqueira, .7, .5, 1.7, 1)), ('bancos', .09, (banco, .8, .35, .5, 1)), ('pocos', .05, (poco, .85, .85, .8, 1)), ('vasos grandes', .15, (lambda M, r, u, o, d: vaso(M, r, u, o, d, 1.7), .35, .35, .6, 1))]
def _peca(d):
    for n, p, q in PECAS:
        if d < p: return n, q
        d -= p
    return PECAS[-1][0], PECAS[-1][2]
def _ch(m, r, u, o): q = r.p(u, 0, o); return m.y(q[0], q[2])
def _so_chao(m, r, u, o): q = r.p(u, 0, o + .2); return not any(m.em(G, q[0] + x, q[2] + z) for G in (m.rua, m.pas) for x in (-.4, .4) for z in (-.4, .4))
def _sorte(s, b, f, k): return (_mist(_mist(_mist(s * 7 + k) + b) + f) & 0xffff) / 65536
def _vao(r, b, fl):
    """Copia de tipo_vao (ruas.py) e de vao() (casa.gdshader)."""
    if fl == 0 and r.porta == b + 1: return 1
    if fl == 0 and r.gar == b + 1: return 2
    k = _sorte(r.casa, b + int(math.floor(r.L * 20 + .5)) * 31, fl, 1)
    if r.vn and fl > 0: return 3      # com varanda nao leva floreiras
    return 4 if k < .10 else 9 if k > .90 else 0
def para(R, r, u, d, quando, prob=.58):
    """Carro parado de frente ou de costas para a parede, fora da rua e do passeio, em chao quase plano."""
    m = R.m
    if d > prob or len(R.carros) >= 800: return
    for o in (3.1, 3.7, 4.5):
        if not m.livre(r, u - 1.05, u + 1.05, o - 2.35, o + 2.45): continue
        lo, hi = m.chao(r, u - .8, u + .8, o - 2.1, o + 2.1)
        if hi - lo > .30: continue
        q = r.a + r.t * u + r.n * o; n = r.n if d * 37 % 1 < .5 else -r.n; k = d * 91 % 1; R.carros.append(dict(x=round(float(q[0]), 2), y=round((lo + hi) / 2, 2), z=round(float(q[1]), 2), r=round(math.atan2(-n[0], -n[1]), 3), mod=0 if k < .45 else 1 if k < .8 else 2, h=('noite' if d * 53 % 1 < .45 else '') if quando == 'casa' else quando)); m.marca(r, u - 1.1, u + 1.1, o - 2.4, o + 2.5); R.S['carros'] += 1; return
def bermas(R):
    """Carros parados ao comprido na berma, fora do alcatrao, onde a rua tem casas e uma faixa livre e plana ao lado."""
    m = R.m; casas_ = np.array([q[:2] for q in m.info['moradas']])
    for e in m.est:
        if e['c'] not in ('residential', 'tertiary', 'secondary') or e['s'] == 3: continue
        p, d = eixo(e); s = 9 + 12 * dado(*p[0], 50)
        while s < d[-1] - 9:
            q, t = em(p, d, s); k = dado(*q, 51); s += 7
            if k > .5 or (np.hypot(*(casas_ - q).T) < 50).sum() < 3: continue
            r = next((x for sg in ((1, -1) if k < .25 else (-1, 1)) for o in (1.35, 1.8) if (x := borda(R, e, p, d, s - 7, sg, o, 2.5, 1.0, .25))), None)
            if r is None: continue
            f = 1 if k * 40 % 1 < .8 else -1; n = -r.t * f if r.t @ np.array([-t[0], -t[1]]) > 0 else r.t * f; z = k * 97 % 1; y0, y1 = m.chao(r, -2, 2, -.8, .8); R.carros.append(dict(x=round(float(r.a[0]), 2), y=round((y0 + y1) / 2, 2), z=round(float(r.a[1]), 2), r=round(math.atan2(-n[0], -n[1]), 3), mod=0 if z < .4 else 1 if z < .75 else 2 if z < .9 else 3, h='noite' if z * 31 % 1 < .4 else 'dia' if z * 31 % 1 < .55 else '')); m.marca(r, -2.9, 2.9, -1.1, 1.1); R.S['carros na berma'] += 1; s += 16 * (k * 13 % 1)
def portoes(R):
    """Entradas: candeeiro ou pinha em cima dos pilares, caixa do correio, campainha, soleira de granito e acesso calcetado ate a rua."""
    m = R.m; P = np.array([q[:3] for q in m.pil]).reshape(-1, 3); feitos = set()
    for i, (x, y, z, tx, tz) in enumerate(m.pil):
        if i in feitos: continue
        d = np.hypot(P[:, 0] - x, P[:, 2] - z); js = [j for j in np.nonzero((d > 2.3) & (d < 6.1) & (abs(P[:, 1] - y) < 1.2))[0] if j not in feitos and abs(abs((P[j, 0] - x) * tx + (P[j, 2] - z) * tz) - d[j]) < .05]
        if not js: continue
        j = min(js, key=lambda j: d[j]); feitos |= {i, j}; a, b = np.array([x, z]), P[j][[0, 2]]; L = d[j]; c = (a + b) / 2; n = np.array([-(b - a)[1], (b - a)[0]]) / L; f = lambda s: next((k for k in np.arange(.4, 9, .4) if m.em(m.rua, *(c + n * s * k))), 99); s1, s2 = f(1), f(-1)
        if min(s1, s2) > 8: continue
        if s2 < s1: a, b = b, a; ya, yb = P[j][1], y; rua = s2
        else: ya, yb = y, P[j][1]; rua = s1
        r = Ref(a, b - a, 0); k = dado(x, z, 1); R.S['entradas'] += 1
        for u, yy, e in ((0, ya, 1), (L, yb, -1)):
            r.y = yy
            if k < .20: torno(R.M(r, 'peq'), r, u, 0, [(.05, 0), (.05, .08)], PRETO, .2, 4, False); bola(R.M(r, 'luz'), r, u, .19, 0, .13, (.95, .84, .62), 0, 6); R.portas.append((*r.p(u, 0, .3)[::2], .32))
            elif k < .42: torno(R.M(r, 'peq'), r, u, 0, [(.13, 0), (.05, .06), (.13, .17), (0, .36)], GRAN, 0, 6, False)
            elif k < .52: vaso(R.M(r, 'peq'), r, u, 0, k * 9 % 1, .85)
        r.y = ya; h = ya - min(m.y(*a), ya - .8); M = R.M(r, 'peq')
        if dado(x, z, 2) < .62: cor = esc([(.13, .14, .15), (.55, .09, .08), (.10, .24, .16), (.70, .70, .68)], dado(x, z, 3)); caixa(M, r, -.14, .14, -.52, -.24, .19, .30, cor, .2, 'fcbed'); caixa(M, r, -.10, .10, -.31, -.285, .30, .304, (.02, .02, .02), 0, 'f'); R.S['caixas do correio'] += 1
        r.y = yb; M = R.M(r, 'peq')
        if dado(x, z, 4) < .55: caixa(M, r, L - .05, L + .05, -.42, -.24, .19, .215, INOX, .6, 'fced'); caixa(M, r, L - .015, L + .015, -.38, -.35, .215, .22, PRETO, .2, 'f')
        # chao: soleira entre os pilares e acesso ate ao alcatrao, colados ao terreno. Onde ha passeio fica o passeio
        r.y = 0; lay = 'detalhe' if k * 7 % 1 < .4 else 'paralelo'; G = R.M(r, 'acesso')
        def faixa(o0, o1, u0, u1, dy, cor):
            us = np.linspace(u0, u1, max(2, int((u1 - u0) / .8) + 1)); os_ = np.linspace(o0, o1, max(2, int(abs(o1 - o0) / .8) + 1)); Y = [[_ch(m, r, u, o) + dy for o in os_] for u in us]
            for p in range(len(us) - 1):
                for q in range(len(os_) - 1): G.face([r.p(us[p], Y[p][q], os_[q]), r.p(us[p + 1], Y[p + 1][q], os_[q]), r.p(us[p + 1], Y[p + 1][q + 1], os_[q + 1]), r.p(us[p], Y[p][q + 1], os_[q + 1])], (0, 1, 0), cor, [(u, o) for u, o in ((us[p], os_[q]), (us[p + 1], os_[q]), (us[p + 1], os_[q + 1]), (us[p], os_[q + 1]))])
        if not m.em(m.pas, *c): faixa(-.22, .24, .2, L - .2, .045, (1, 0, 0, 1))
        if 1.0 < rua < 6 and not any(m.em(m.pas, *(r.a + r.t * L / 2 + r.n * o)) for o in np.arange(.3, rua, .4)): faixa(.24, rua - .25, .1, L - .1, .035, (1, 0, 0, 1)); R.S['acessos calcetados'] += 1
        # caixotes junto ao pilar, encostados ao muro e do lado de fora
        if dado(x, z, 5) < .17:
            e = -1 if dado(x, z, 6) < .5 else 1; u0 = -.75 if e < 0 else L + .75; cs = [(.10, .22, .12), (.16, .17, .18), (.08, .18, .42), (.62, .50, .08)]
            if m.livre(r, u0 - .7, u0 + .7, .65, 1.15):
                lo, hi = m.chao(r, u0 - .6, u0 + .6, .5, 1.1); n_ = 1 + (dado(x, z, 7) < .5); z_ = Ref(r.a, r.t, lo)
                if hi - lo < .15:
                    for q in range(n_): caixote(R.M(z_, 'med'), z_, u0 + (q - (n_ - 1) / 2) * .62, .72, esc(cs, dado(x, z, 8 + q)))
                    R.choca(z_, u0 - .3 * n_, u0 + .3 * n_, .95, .45, 1.0); m.marca(r, u0 - .7, u0 + .7, .5, 1.1); R.S['caixotes'] += n_

# ------------------------------------------------------------------ ao longo das ruas
def eixo(e): p = np.array(e['p'])[:, [0, 2]]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; return p, d
def em(p, d, s): q = np.array([np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])]); a, b = max(s - 1.5, 0), min(s + 1.5, d[-1]); t = np.array([np.interp(b, d, p[:, k]) - np.interp(a, d, p[:, k]) for k in (0, 1)]); return q, t / (np.hypot(*t) + 1e-9)
def borda(R, e, p, d, s, sg, o, a, b, tol=.2, **k):
    """Lugar de 2a x 2b na berma, do lado sg, virado para a rua; None se nao couber."""
    q, t = em(p, d, s); n = np.array([-t[1], t[0]]) * sg; r = Ref(q + n * (e['w'] / 2 + o), (-n[1], n[0]), 0); r = r if r.n @ n < 0 else Ref(r.a, -r.t, 0)
    if not R.m.livre(r, -a, a, -b, b, **k): return None
    lo, hi = R.m.chao(r, -a, a, -b, b)
    if hi - lo > tol or abs(lo - float(np.interp(s, d, [x[1] for x in e['p']]))) > .8: return None
    r.y = lo; return r
def contentores(R):
    m = R.m; postos = []; casas_ = np.array([q[:2] for q in m.info['moradas']])
    for e in m.est:
        if e['c'] not in ('residential', 'tertiary', 'secondary') or e['s'] == 3: continue
        p, d = eixo(e); L = d[-1]
        if L < 45: continue
        for s in np.arange(20 + 25 * dado(*p[0]), L - 10, 9):
            q, _ = em(p, d, s)
            if any(math.dist(q, o) < 210 for o in postos) or (np.hypot(*(casas_ - q).T) < 60).sum() < 4: continue
            n = 3 if dado(*q, 3) < .35 else 2 if dado(*q, 3) < .75 else 1; a = .75 * n
            r = next((x for sg in ((1, -1) if dado(*q, 2) < .5 else (-1, 1)) for o in (1.05, 1.5, 2.1) if (x := borda(R, e, p, d, s, sg, o, a + .1, .6))), None)
            if r is None: continue
            postos.append(q); cs = [(.07, .22, .11)] * 3 if n < 3 else [(.06, .20, .46), (.08, .34, .15), (.72, .54, .06)]; M = R.M(r, 'med')
            for k in range(n): contentor(M, r, (k - (n - 1) / 2) * 1.5, cs[k])
            R.choca(r, -a + .05, a - .05, 1.25, -.5, .5); m.marca(r, -a - .4, a + .4, -.9, .9); R.S['contentores'] += n; R.S['ecopontos'] += n == 3
def poste(R, r, v): barra(R.M(r, 'med'), r, (0, -.3, 0), (0, v, 0), .032, INOX); R.m.ocupa(*r.a, .6)
def sinal(R, r, nome, v, t, costas=True):
    poste(R, r, v + t * .95); S = R.M(r, 'sinal'); placa(S, r, 0, v + t / 2, .045, t, t, R.A.cel[nome])
    if costas: q = Ref(r.a, -r.t, r.y); u0, v0, u1, v1 = R.A.cel[nome]; placa(S, q, 0, v + t / 2, -.037, t, t, (u1, v0, u0, v1)); S.c[-4:] = [(.30, .31, .32, 0)] * 4
def curvas(R):
    """Baias direcionais por fora das curvas apertadas das estradas principais e postes com refletores fora das zonas com casas."""
    m = R.m; casas_ = np.array([q[:2] for q in m.info['moradas']])
    for e in m.est:
        if e['c'] not in ('primary', 'secondary', 'tertiary') or e['l'] or e['s'] != 1: continue
        p, d = eixo(e); L = d[-1]
        if L < 40: continue
        s = np.arange(0, L, 3.); q = np.array([em(p, d, x)[0] for x in s]); h = np.unwrap(np.arctan2(*np.gradient(q, axis=0).T[::-1])) if len(s) > 2 else np.zeros(len(s)); w = 12; ult = -99
        if len(s) > w + 2:
            vir = h[w:] - h[:-w]
            for k in range(len(vir)):
                if abs(vir[k]) > .95 and abs(vir[k]) >= abs(vir[max(0, k - 12):k + 13]).max() and s[k] - ult > 60:
                    ult = s[k]; sg = -1 if vir[k] > 0 else 1; n = 0      # por fora da curva
                    for j in (1, 4, 7, 10):
                        x = s[k + j]; c, t = em(p, d, x); nn = np.array([-t[1], t[0]]) * sg
                        for o in (.9, 1.3, 2.):
                            a = c + nn * (e['w'] / 2 + o); r = Ref(a, (-nn[1], nn[0]), 0); r = r if r.n @ nn < 0 else Ref(a, -r.t, 0)
                            if not m.livre(r, -.35, .35, -.2, .2): continue
                            r.y = m.y(*a)
                            if abs(r.y - float(np.interp(x, d, [z[1] for z in e['p']]))) > 1: break
                            poste(R, r, 1.45); n += 1
                            for v in (1, -1):      # uma chapa para cada sentido, meio virada para quem chega
                                k_ = -t * v - nn * .55; q = Ref(a, (k_[1], -k_[0]), r.y); q = q if q.n @ k_ > 0 else Ref(a, -q.t, r.y); placa(R.M(r, 'sinal'), q, 0, 1.1, .045, .62, .62, R.A.cel['baia_dir' if (q.t @ nn) < 0 else 'baia_esq'])
                            break
                    R.S['baias nas curvas'] += n
        if e['c'] == 'tertiary': continue
        for x in np.arange(15, L - 10, 50):
            c, t = em(p, d, x)
            if (np.hypot(*(casas_ - c).T) < 55).sum() > 1: continue
            for sg in ((1, -1) if not e['o'] else (1,)):
                nn = np.array([-t[1], t[0]]) * sg; a = c + nn * (e['w'] / 2 + .8)
                for face_ in (1,):
                    r = Ref(a, (-t[1] * sg, t[0] * sg), 0); r = r if r.n @ (t * sg) < 0 else Ref(a, -r.t, 0)
                    if not m.livre(r, -.3, .3, -.3, .3): continue
                    r.y = m.y(*a); M = R.M(r, 'med'); caixa(M, r, -.06, .06, -.2, .95, -.02, .02, BRANCO, 0, 'fcted'); caixa(M, r, -.061, .061, .68, .86, -.021, .021, PRETO, 0, 'fted'); placa(R.M(r, 'sinal'), r, 0, .77, .024, .05, .14, R.A.cel['refletor']); m.ocupa(*a, .3); R.S['postes refletores'] += 1
def setas(R):
    """Setas com as terras nos cruzamentos das estradas principais, pelo caminho mais curto por estrada."""
    m = R.m; viz = C.defaultdict(list); pos = {}; BOAS = ('primary', 'secondary', 'tertiary')
    for i, e in enumerate(m.est):
        if e['c'] in ('track', 'pedestrian', 'service', 'motorway', 'unknown') or e['s'] == 3: continue
        p, d = eixo(e); viz[e['a']].append((e['b'], d[-1], i)); pos[e['a']] = p[0]; pos[e['b']] = p[-1]
        if not e['o']: viz[e['b']].append((e['a'], d[-1], i))
    nos = list(pos); XZ = np.array([pos[n] for n in nos]); terras = [l for l in m.info['localidades'] if l['c'] in ('village', 'town')]; inv = C.defaultdict(list)
    for n, l in viz.items():
        for b, L, i in l: inv[b].append((n, L * (1 if m.est[i]['c'] in BOAS else 1.6)))
    dist = {}
    for l in terras:
        D = {}; h = [(0., nos[int(np.argmin(np.hypot(*(XZ - (l['x'], l['z'])).T)))])]
        while h:
            c, n = heapq.heappop(h)
            if n in D: continue
            D[n] = c; [heapq.heappush(h, (c + L, b)) for b, L in inv[n] if b not in D]
        dist[l['n']] = D
    feitos = []
    for n in sorted(pos, key=lambda n: -sum(m.est[i]['c'] in BOAS for _, _, i in viz[n])):
        br = [(b, L, i) for b, L, i in viz[n] if m.est[i]['c'] in BOAS]; c = pos[n]
        if len(br) < 3 or any(math.dist(c, o) < 260 for o in feitos): continue
        pl = []      # (terra, direcao, km)
        for b, L, i in br:
            e = m.est[i]; p, d = eixo(e); p = p if e['a'] == n else p[::-1]; d2 = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = em(p, d2, min(12, d2[-1] - .1))[0] - c; t /= np.hypot(*t) + 1e-9
            ok = sorted((D[n], q) for q, D in dist.items() if n in D and b in D and 350 < D[n] < 7000 and D[b] + L <= D[n] + 1)[:2]; pl += [(q, t, k) for k, q in ok]
        if len(pl) < 2: continue
        sitio = None
        for raio in (6, 7.5, 9, 11, 13):
            for a in np.arange(0, math.tau, .35):
                q = c + raio * np.array([math.cos(a), math.sin(a)]); r = Ref(q, (1, 0), 0)
                if m.livre(r, -.9, .9, -.9, .9) and m.vista(c, q) and abs(m.y(*q) - m.y(*c)) < .8: sitio = q; break
            if sitio is not None: break
        if sitio is None: continue
        feitos.append(c); y = m.y(*sitio); pl = sorted(pl, key=lambda z: z[2])[:4]; r0 = Ref(sitio, (1, 0), y); poste(R, r0, 2.25 + .26 * len(pl)); m.ocupa(*sitio, 1)
        for k, (nome, t, _) in enumerate(pl):
            v = 2.3 + .26 * k; r = Ref(sitio, t, y); S = R.M(r, 'sinal'); placa(S, r, .55, v, .04, 1.25, .234, R.A.cel[(nome, 0)]); z = Ref(sitio, -t, y); placa(S, z, -.55, v, .04, 1.25, .234, R.A.cel[(nome, 1)]); R.S['setas com terras'] += 1
def pequenos(R):
    """Espelhos nos entroncamentos apertados, sinais das lombas e das escolas, papeleiras junto as lojas."""
    m = R.m; grau = C.Counter(); BOM = ('primary', 'secondary', 'tertiary', 'residential'); ult = []
    for e in m.est:
        if e['c'] in BOM: grau[e['a']] += 1; grau[e['b']] += 1; [grau.update([k]) or grau.update([k]) for k in e['k'] if k not in (e['a'], e['b'])]
    for e in m.est:
        if e['c'] != 'residential' or e['w'] > 6.5 or e['s'] == 3: continue
        p, d = eixo(e)
        for s, fim in ((0, 'a'), (d[-1], 'b')):
            if grau[e[fim]] != 3 or dado(*em(p, d, s)[0], 5) > .30: continue
            c, t = em(p, d, s); t = -t if s == 0 else t       # em frente a quem sai da rua
            if any(math.dist(c, o) < 120 for o in ult): continue
            for o in np.arange(3, 8, .4):
                a = c + t * o; r = Ref(a, (-t[1], t[0]), 0); r = r if r.n @ t < 0 else Ref(a, -r.t, 0)
                if m.livre(r, -.3, .3, -.25, .25) and m.vista(c, a) and abs(m.y(*a) - m.y(*c)) < .7: r.y = m.y(*a); sinal(R, r, 'espelho', 2.1, .7); ult.append(c); R.S['espelhos'] += 1; break
    def antes(x, z, nome, longe):
        b = min(((np.hypot(*(eixo(e)[0] - (x, z)).T).min(), i) for i, e in enumerate(m.est) if e['c'] in BOM and e['s'] == 1 and abs(e['p'][0][0] - x) < 600 and abs(e['p'][0][2] - z) < 600), default=(99, 0))
        if b[0] > 60: return
        e = m.est[b[1]]; p, d = eixo(e); s0 = d[int(np.argmin(np.hypot(*(p - (x, z)).T)))]
        for sg in (1, -1):
            for k in (0, 6, -6, 12, -12):
                s = s0 - sg * (longe + k)
                if not 2 < s < d[-1] - 2: continue
                c, t = em(p, d, s); nn = np.array([-t[1], t[0]]) * sg; r = next((q for o in (2.3, 1.8, 1.2, .7) for q in [Ref(c + nn * (e['w'] / 2 + o), nn, 0)] if m.livre(q, -.25, .25, -.25, .25, pas=False) and m.vista(c, q.a)), None)
                if r is None: continue
                r = r if r.n @ (t * sg) < 0 else Ref(r.a, -r.t, 0); r.y = m.y(*r.a); sinal(R, r, nome, 2.1, .72); R.S['sinais de ' + nome] += 1; break
    g = open(os.path.join(AQUI, '../jogo/codigo/lombas.gd'), encoding='utf-8').read(); g = g[g.index('const LISTA'):]; g = g[:g.index('\n]') if '\n]' in g else 900]; [antes(float(a), float(b), 'lomba', 40) for a, b in re.findall(r'Vector2\((-?\d{3,}[\d.]*), *(-?\d{3,}[\d.]*)\)', g)]
    f = os.path.join(AQUI, '../dados/overture_grande/land_use.geojson')
    if os.path.exists(f) and m.tam > 4000:
        from pyproj import Transformer
        T = Transformer.from_crs(4326, 3763, always_xy=True); E0, N0 = m.info['origem_epsg3763']; vis = []
        for q in json.load(open(f, encoding='utf-8'))['features']:
            pr = q['properties']; g = q['geometry']['coordinates']
            if pr.get('class') not in ('school', 'kindergarten') or 'inactiva' in str(pr.get('names')): continue
            while isinstance(g[0][0], list): g = g[0]
            x, y = T.transform(*np.array(g)[:, :2].mean(0)); x, z = x - E0, N0 - y
            if m.dentro(x, z) and all(math.dist((x, z), o) > 150 for o in vis): vis.append((x, z)); antes(x, z, 'criancas', 60)
    for q in m.info['pontos']:
        if q['t'] in ('igreja', 'posto'): continue
        r0 = min((e for e in m.est if abs(e['p'][0][0] - q['x']) < 400 and abs(e['p'][0][2] - q['z']) < 400 and e['c'] in BOM), key=lambda e: np.hypot(*(eixo(e)[0] - (q['x'], q['z'])).T).min(), default=None)
        if r0 is None: continue
        p, d = eixo(r0); s0 = d[int(np.argmin(np.hypot(*(p - (q['x'], q['z'])).T)))]
        for s in (s0 + 9, s0 - 9, s0 + 14, s0 - 14):
            if not 1 < s < d[-1] - 1: continue
            r = next((x for sg in (1, -1) for o in (.9, 1.6, 2.2) if (x := borda(R, r0, p, d, s, sg, o, .3, .35))), None)
            if r: papeleira(R.M(r, 'peq'), r, 0, -.1); R.choca(r, -.17, .17, 1., -.1, .3); m.ocupa(*r.a, .6); R.S['papeleiras'] += 1; break

# ------------------------------------------------------------------ escrita
ORDEM = ['peq', 'med', 'sinal', 'luz', 'acesso']
def escreve(R):
    m = R.m; os.makedirs(m.pasta + '/recheio', exist_ok=True); [os.remove(f) for f in glob.glob(m.pasta + '/recheio/*.bin')]; bl = C.defaultdict(list); tri = C.Counter(); peso = 0
    for (i, j, lay), M in sorted(R.cel.items()):
        if M.k: bl[(i // 4, j // 4)].append((i, j, lay, M))
    for c in sorted(set(bl) | set(R.col)):
        if c not in m.vivos: continue
        ox, oz = c[0] * 256 - m.tam / 2 + 128, c[1] * 256 - m.tam / 2 + 128; s = []; corpo = b''
        for i, j, lay, M in bl.get(c, []):
            v = np.array(M.v) - (ox, 0, oz); s.append([lay, i % 4, j % 4, M.k, len(M.i)]); tri[lay] += len(M.i) // 3
            corpo += b''.join((v.astype('<f4').tobytes(), np.array(M.n).astype('<f4').tobytes(), np.array(M.u).astype('<f4').tobytes(), np.zeros((M.k, 2), '<f4').tobytes(), np.array(M.c).astype('<f4').tobytes(), np.array(M.i, '<i4').tobytes()))
        k = (np.concatenate(R.col[c]) - (ox, 0, oz)).astype('<f4') if R.col.get(c) else np.zeros((0, 3), '<f4'); h = json.dumps(dict(s=s, col=len(k))).encode(); h += b' ' * (-len(h) % 4); raw = struct.pack('<i', len(h)) + h + corpo + k.tobytes(); z = struct.pack('<i', len(raw)) + gzip.compress(raw, 6, mtime=0); peso += len(z); open(f'{m.pasta}/recheio/{c[0]}_{c[1]}.bin', 'wb').write(z)
    R.A.im.save(m.pasta + '/sinais_rua.png'); json.dump(dict(carros=R.carros, contas=dict(R.S), triangulos=dict(tri)), open(m.pasta + '/rua.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); log('escrito', round(peso / 1e6, 1), 'MB', dict(tri)); log(dict(R.S))
    if os.environ.get('POVOAR_ONDE'): json.dump(R.onde, open(os.environ['POVOAR_ONDE'], 'w'))
def faz(pasta):
    global T0
    T0 = time.time(); m = Mapa(pasta); R = Recheio(m); R.A = Atlas([l['n'] for l in m.info['localidades'] if l['c'] in ('village', 'town')]); setas(R); log('setas'); pequenos(R); log('sinais'); curvas(R); contentores(R); log('contentores'); bermas(R); log('bermas'); portoes(R); log('portoes'); casas(R); log('casas'); luzes(m, R.portas); escreve(R); return R.S
if __name__ == '__main__': faz(sys.argv[1])
