"""As pessoas da vila: quatro corpos (homem, mulher, idoso, idosa), cada um de perto, a meia distancia e de longe, com roupas e objetos que se ligam e desligam. Inventadas, nao imitam ninguem.
Campo de distancias passado a malha e simplificado. Precisa de numpy, scikit-image e fast-simplification (tools/requirements-carros.txt nao faz falta). Demora menos de 1 minuto.
  python tools/build_gente.py        escreve jogo/pessoas/gente.bin, no formato de texturas/arvores.bin (ver Mundo._ler_bin)
Metros, pes em y = 0, virados para -z, a direita e +x. Os ossos mexem-se em shaders/gente.gdshader:
  UV = (osso, peso do osso contra o pai)   UV2 = (cor: ver SLOT, peca que se liga e desliga: ver PECA)"""
import gzip, json, struct
from pathlib import Path
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification as fs
SAI = Path(__file__).resolve().parent.parent / 'jogo/pessoas/gente.bin'
SLOT = dict(pele=1, cabelo=2, cima=3, baixo=4, sapato=5, manga=6, peito=7, avental=8, olho=9, iris=10, boca=11, gola=12, branco=13, preto=14, madeira=15, saco=16, palha=17, bone=18, metal=19, sobr=20, mochila=21)
PECA = dict(sempre=0, bone=1, avental=2, chavena=3, telemovel=4, saco=5, vassoura=6, enxada=7, jornal=8, mochila=9, semchapeu=10, bengala=11)
BACIA, TRONCO, CABECA, BRACO, ANTE, COXA, CANELA, PE, SAIA, FERR = 0, 1, 2, 3, 5, 7, 9, 11, 13, 14      # os do lado esquerdo sao os seguintes (+1)

v3 = lambda *a: np.array(a, float)
def elip(c, r):
    c, r = v3(*c), v3(*r)
    def f(P): q = P - c; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / r ** 2, axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
    return f
def osso(a, b, ra, rb=None):
    a, b = v3(*a), v3(*b); rb = ra if rb is None else rb; d = b - a; L = d @ d
    def f(P): q = P - a; h = np.clip(q @ d / L, 0, 1); return np.linalg.norm(q - h[..., None] * d, axis=-1) - ra - (rb - ra) * h
    return f
def caixa(c, s, r=.006):
    c, s = v3(*c), v3(*s) / 2 - r
    def f(P): q = np.abs(P - c) - s; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    return f
corta = lambda f, c, n: (lambda P: np.maximum(f(P), (P - v3(*c)) @ (v3(*n) / np.linalg.norm(n))))
fora = lambda f, g: (lambda P: np.maximum(f(P), -g(P)))
def une(*ps):
    """ps: (campo, suavidade)"""
    def f(P):
        d = None
        for g, k in ps:
            e = g(P)
            if d is None: d = e; continue
            h = np.maximum(k - np.abs(d - e), 0) / k; d = np.minimum(d, e) - h * h * k * .25
        return d
    return f
def malha(f, lo, hi, s, n):
    """superficie com cerca de n triangulos; normais do proprio campo"""
    eixos = [np.arange(lo[i], hi[i] + s, s) for i in range(3)]; G = np.stack(np.meshgrid(*eixos, indexing='ij'), -1); D = f(G); V, F, _, _ = marching_cubes(D, 0, spacing=(s, s, s)); V = V + np.array(lo); F = F[:, ::-1]
    if len(F) > n: V, F = fs.simplify(V.astype(np.float32), F.astype(np.int32), 1 - n / len(F), agg=3)
    V = V.astype(float); e = .003; N = np.stack([f(V + d) - f(V - d) for d in np.eye(3) * e], -1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); m = (c * N[F].mean(1)).sum(1) > 0; F[m] = F[m][:, ::-1]; return V, N, F      # no Godot a frente roda no sentido dos ponteiros
def reta(l, n_):
    """prisma simples para objetos: lista de caixas (centro, medidas, eixo opcional)"""
    V, N, F = [], [], []
    for c, s, *r in l:
        R = r[0] if r else np.eye(3)
        for ax in range(3):
            for sg in (-1, 1):
                nn = np.zeros(3); nn[ax] = sg; u = np.zeros(3); u[(ax + 1) % 3] = 1; w = np.cross(nn, u); o = len(V)
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append(v3(*c) + R @ ((nn + u * a + w * b) * v3(*s) / 2)); N.append(R @ nn)
                F += [[o, o + 2, o + 1], [o, o + 3, o + 2]]
    return np.array(V), np.array(N), np.array(F)
suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

class Corpo:
    def __init__(s, perto): s.V, s.N, s.F, s.U, s.W = [], [], [], [], []; s.n = 0; s.perto = perto
    def poe(s, M, osso_, peso, slot, peca='sempre'):
        V, N, F = M; k = len(V); w = np.ones(k) if peso is None else np.broadcast_to(peso(V), k); o = np.full(k, osso_) if np.isscalar(osso_) else osso_(V); sl = np.full(k, SLOT[slot]) if isinstance(slot, str) else slot(V, N)
        s.V.append(V); s.N.append(N); s.F.append(F + s.n); s.U.append(np.stack([o, w], 1)); s.W.append(np.stack([sl, np.full(k, PECA[peca])], 1)); s.n += k
    def sai(s): return [np.concatenate(x) for x in (s.V, s.N, s.U, s.W)] + [np.concatenate(s.F)]

# medidas de cada corpo: o shader recebe as mesmas (cabecalho do ficheiro). ombro e anca a direita; c1: cotovelo, p: pulso
MED = {
    'homem': dict(ombro=(.188, 1.405, .005), anca=(.088, .915, .005), joelho=.49, pe=.085, cot=.275, mao=.255, cinta=1.03, pesc=1.475),
    'mulher': dict(ombro=(.158, 1.385, .005), anca=(.085, .925, .005), joelho=.50, pe=.085, cot=.265, mao=.245, cinta=1.05, pesc=1.455),
    'idoso': dict(ombro=(.185, 1.385, .010), anca=(.088, .905, .005), joelho=.485, pe=.085, cot=.27, mao=.25, cinta=1.02, pesc=1.455),
    'idosa': dict(ombro=(.172, 1.355, .010), anca=(.090, .900, .005), joelho=.48, pe=.085, cot=.26, mao=.24, cinta=1.02, pesc=1.425)}

def corpo(qual, perto):
    m = MED[qual]; C = Corpo(perto); q = 1.0 if perto else .20; ox, oy, oz = m['ombro']; ax, ay, az = m['anca']; jy, py, cy, ny = m['joelho'], m['pe'], m['cinta'], m['pesc']; fem = qual in ('mulher', 'idosa'); velho = qual in ('idoso', 'idosa'); T = lambda n: max(20, int(n * q)); s = 1.0 if perto else 1.5
    # ---- tronco
    if qual == 'homem': t = une((elip((0, cy + .235, .008), (.172, .185, .108)), .1), (elip((0, cy + .03, -.004), (.152, .15, .104)), .09), *[(osso((x * (ox - .015), oy - .014, oz), (x * .045, oy + .030, oz + .004), .056, .050), .06) for x in (-1, 1)], (elip((0, cy - .07, .006), (.166, .07, .118)), .06))
    elif qual == 'mulher': t = une((elip((0, cy + .215, .008), (.142, .175, .094)), .1), (elip((0, cy + .01, 0), (.122, .13, .086)), .09), *[(osso((x * (ox - .015), oy - .014, oz), (x * .045, oy + .030, oz + .004), .046, .050), .06) for x in (-1, 1)], (elip((-.066, cy + .215, -.072), (.060, .060, .040)), .05), (elip((.066, cy + .215, -.072), (.060, .060, .040)), .05), (elip((0, cy - .09, .008), (.158, .07, .112)), .07))
    elif qual == 'idoso': t = une((elip((0, cy + .225, .012), (.168, .18, .112)), .1), (elip((0, cy + .035, -.040), (.172, .165, .148)), .09), *[(osso((x * (ox - .015), oy - .014, oz), (x * .045, oy + .030, oz + .004), .056, .050), .06) for x in (-1, 1)], (elip((0, cy - .065, 0), (.170, .07, .128)), .06))
    else: t = une((elip((0, cy + .20, .010), (.164, .18, .116)), .1), (elip((0, cy + .01, -.022), (.172, .16, .138)), .09), *[(osso((x * (ox - .015), oy - .014, oz), (x * .045, oy + .030, oz + .004), .054, .050), .06) for x in (-1, 1)], (elip((-.072, cy + .165, -.088), (.078, .072, .066)), .05), (elip((.072, cy + .165, -.088), (.078, .072, .066)), .05), (elip((0, cy - .08, .008), (.188, .08, .142)), .07))
    bainha = cy - .115 if not fem else cy - .125; t = corta(t, (0, bainha, 0), (0, -1, 0))
    def borda(M, y): V = M[0]; k = np.abs(V[:, 1] - y) < .019; V[k, 1] = y; return M      # a ponta cortada fica direita
    def cor_t(V, N): r = np.full(len(V), SLOT['cima']); r[(np.abs(V[:, 0]) < .030) & (N[:, 2] < -.2)] = SLOT['peito']; return r
    C.poe(borda(malha(t, (-.28, bainha - .03, -.24), (.28, oy + .12, .20), .013 * s, T(900)), bainha), TRONCO, lambda V: suave(cy - .10, cy + .07, V[:, 1]), cor_t)
    C.poe(malha(corta(corta(osso((0, oy + .005, .012), (0, ny + .03, .004), .060 if not fem else .050, .057 if not fem else .047), (0, oy + .066, 0), (0, 1, -.45)), (0, oy - .02, 0), (0, -1, 0)), (-.09, oy - .05, -.09), (.09, oy + .12, .10), .008 * s, T(120)), TRONCO, None, 'gola')      # gola
    # ---- cabeca: pescoco, cara, orelhas, olhos, sobrancelhas, boca
    h = ny; g = .95 if fem else 1.0; E = lambda c, r: elip((c[0] * g, h + c[1] * g, c[2] * g), tuple(x * g for x in r)); O = lambda a, b, ra, rb=None: osso((a[0] * g, h + a[1] * g, a[2] * g), (b[0] * g, h + b[1] * g, b[2] * g), ra * g, (rb or ra) * g)
    ps = [(osso((0, h - .055, .012), (0, h + .055, .004), .054 * g, .050 * g), .03), (E((0, .140, .006), (.074, .104, .092)), .035), (E((0, .062, -.046), (.042 if fem else .050, .034, .040)), .04), (E((-.036, .098, -.048), (.032, .030, .034)), .03), (E((.036, .098, -.048), (.032, .030, .034)), .03), (O((0, .143, -.088), (0, .112, -.108), .0085, .0135 if not velho else .0160), .014)]
    if perto: ps += [(E((x * .080, .128, .010), (.011, .028, .017)), .008) for x in (-1, 1)] + [(O((x * .016, .1600, -.0860), (x * .046, .1560, -.0750), .0075), .008) for x in (-1, 1)] + [(O((-.020, .0800, -.0830), (.020, .0800, -.0830), .0095), .008)]
    f = une(*ps)
    if perto:
        for x in (-1, 1): f = fora(f, E((x * .0320, .1405, -.0990), (.0150, .0062, .0120)))
    def cor_c(V, N): y, z = (V[:, 1] - h) / g, V[:, 2] / g; r = np.full(len(V), SLOT['pele']); a = np.abs(V[:, 0]) / g; return r
    C.poe(malha(f, (-.11, h - .07, -.135), (.11, h + .27, .12), .0055 if perto else .012, 1500 if perto else 190), CABECA, lambda V: suave(h - .045, h + .045, V[:, 1]), cor_c)
    if perto:
        for x in (-1, 1):
            C.poe(malha(E((x * .0315, .1400, -.0785), (.0138, .0088, .0125)), (x * .0315 * g - .02, h + .12, -.10), (x * .0315 * g + .02, h + .15, -.05), .004, 40), CABECA, None, 'olho'); C.poe(malha(E((x * .0310, .1402, -.0885), (.0056, .0058, .0040)), (x * .031 * g - .01, h + .125, -.10), (x * .031 * g + .01, h + .145, -.075), .002, 20), CABECA, None, 'iris')
            C.poe(malha(O((x * .0150, .1625, -.0925), (x * .0480, .1610, -.0800), .0042 if not fem else .0030, .0026), (min(x * .01, x * .06) - .01, h + .135, -.105), (max(x * .01, x * .06) + .01, h + .17, -.065), .0035, 36), CABECA, None, 'sobr')
    C.poe(malha(une((O((-.0215, .0810, -.0865), (0, .0795, -.0925), .0036, .0054), .01), (O((.0215, .0810, -.0865), (0, .0795, -.0925), .0036, .0054), .004)), (-.04, h + .06, -.11), (.04, h + .09, -.07), .0025, 110 if perto else 12), CABECA, None, 'boca')
    # ---- cabelo
    cap = corta(E((0, .150, .016), (.0860, .108, .098)), (0, h + .186 * g, -.056 * g), (0, -.45, -.89))
    if qual == 'homem': cab = une((fora(cap, E((0, .06, -.02), (.2, .055, .2))), .01), (corta(E((0, .205, -.022), (.070, .046, .076)), (0, h + .178 * g, 0), (0, -1, 0)), .02))
    elif qual == 'mulher': cab = une((cap, .01), (corta(E((0, .205, -.018), (.078, .046, .080)), (0, h + .180 * g, 0), (0, -1, -.1)), .02), (E((0, .070, .068), (.088, .150, .044)), .04), (E((-.080, .090, .010), (.020, .110, .046)), .03), (E((.080, .090, .010), (.020, .110, .046)), .03), (E((0, -.050, .088), (.078, .090, .030)), .04))
    elif qual == 'idoso': cab = fora(fora(E((0, .140, .018), (.0850, .100, .094)), E((0, .245, -.030), (.095, .095, .115))), E((0, .09, -.090), (.14, .16, .098)))
    else: cab = une((cap, .01), (E((.034, .200, -.046), (.048, .034, .044)), .02), (E((-.034, .200, -.046), (.048, .034, .044)), .01), (E((0, .215, -.010), (.074, .040, .078)), .03), (E((0, .205, .098), (.043, .040, .038)), .012))
    liso = cab; cab = lambda P: liso(P) + .0032 * np.sin(P[..., 0] * 95 + 2 * np.sin(P[..., 1] * 30)) * np.cos(P[..., 1] * (22 if fem else 50) + P[..., 2] * 40)      # madeixas
    C.poe(malha(cab, (-.13, h - .17, -.13), (.13, h + .28, .16), .0070 if perto else .014, T(900)), CABECA, None, 'cabelo', 'semchapeu' if qual == 'idoso' else 'sempre')
    if qual == 'idoso': C.poe(malha(cab, (-.13, h - .17, -.13), (.13, h + .165, .16), .0075 if perto else .014, T(200)), CABECA, None, 'cabelo', 'bone')
    bo = une((corta(E((0, .186, .008), (.0960, .072, .106)), (0, h + .178 * g, 0), (0, -1, -.12)), .01), (E((0, .178, -.122), (.072, .0085, .058)), .012)) if qual != 'idoso' else une((corta(E((0, .190, .000), (.1020, .046, .118)), (0, h + .176 * g, 0), (0, -1, -.10)), .01), (E((0, .176, -.108), (.070, .010, .036)), .012)); C.poe(malha(bo, (-.13, h + .15, -.20), (.13, h + .28, .14), .007 if perto else .012, T(260)), CABECA, None, 'bone', 'bone')
    # ---- bacia e pernas
    if qual != 'idosa':
        cz = .096 if fem else .0; perna = lambda x: une((osso((x * ax, ay - .03, az), (x * (ax + .008), jy, 0), .083 if not fem else .080, .060 if not fem else .054), .04), (osso((x * (ax + .008), jy, 0), (x * (ax + .010), .085, .012), .058 if not fem else .052, .053 if not fem else .042), .03))
        f = une((elip((0, ay + .025, .008), (.160, .10, .112)), .03), (perna(-1), .035), (perna(1), .035)); f = corta(corta(f, (0, .045, 0), (0, -1, 0)), (0, cy - .02, 0), (0, 1, 0))
        def o_p(V): y = V[:, 1]; d = (V[:, 0] < 0).astype(int); return np.where(y > (ay + jy) / 2, COXA, CANELA) + d
        def w_p(V): y = V[:, 1]; c = suave(ay + .06, ay - .10, y) if False else 1 - suave(ay - .10, ay + .07, y); return np.where(y > (ay + jy) / 2, c, 1 - suave(jy - .055, jy + .055, y))
        # a meio da coxa o osso muda de coxa para canela: ali o peso da canela e 0, que da o mesmo que a coxa inteira
        C.poe(malha(f, (-.24, .02, -.17), (.24, cy + .02, .17), .0125 * s, T(1150)), o_p, w_p, 'baixo')
    else:
        def saia(P):
            x, y, z = P[..., 0], P[..., 1], P[..., 2]; t = np.clip((cy - y) / (cy - .42), 0, 1); a = np.arctan2(z, x); r = .150 + .055 * np.sin(np.clip(t * 2.4, 0, 1.57)) + .020 * t + .007 * t * np.sin(9 * a); d = (np.hypot(x, (z - .008) / .84) - r) * .85; return np.maximum(np.maximum(d, y - cy), .42 - y)
        C.poe(malha(saia, (-.30, .38, -.28), (.30, cy + .03, .28), .0135 * s, T(620)), SAIA, lambda V: 1 - suave(ay - .16, ay + .05, V[:, 1]), 'baixo')
        for d, x in enumerate((1, -1)): C.poe(malha(corta(osso((x * ax, .56, 0), (x * (ax - .006), .08, .012), .056, .040), (0, .55, 0), (0, 1, 0)), (x * ax - .08, .03, -.08), (x * ax + .08, .58, .09), .011 * s, T(170)), CANELA + d, lambda V: 1 - suave(jy - .05, jy + .05, V[:, 1]), 'pele')
    for d, x in enumerate((1, -1)):      # sapatos
        X = x * (ax + .009); f = corta(une((elip((X, .040, -.050), (.044, .046, .128)), .03), (elip((X, .060, .030), (.041, .056, .052)), .03)), (0, .0, 0), (0, -1, 0)); C.poe(malha(f, (X - .07, -.01, -.20), (X + .07, .14, .11), .010 * s, T(190)), PE + d, None, 'sapato')
    # ---- bracos: pendurados a direito, a palma virada para a coxa
    lc, lm = m['cot'], m['mao']; gr = .88 if fem else 1.0
    for d, x in enumerate((1, -1)):
        X = x * ox; yc = oy - lc; yp = yc - lm
        C.poe(borda(malha(corta(osso((X, oy - .010, oz), (X, yc, oz), .054 * gr, .0445 * gr), (0, yc - .012, 0), (0, -1, 0)), (X - .09, yc - .07, oz - .08), (X + .09, oy + .08, oz + .08), .010 * s, T(230)), yc - .012), BRACO + d, None, 'cima')
        C.poe(borda(malha(corta(osso((X, yc, oz), (X, yp, oz), .0420 * gr, .0275 * gr), (0, yp + .012, 0), (0, -1, 0)), (X - .07, yp - .05, oz - .07), (X + .07, yc + .06, oz + .07), .009 * s, T(200)), yp + .012), ANTE + d, None, 'manga')
        mao = [(osso((X, yp + .05, oz), (X, yp - .005, oz), .0255 * gr, .0245 * gr), .01), (elip((X, yp - .047, oz), (.0165, .046, .037)), .022)]
        if perto: mao += [(osso((X, yp - .080, oz + z), (X - x * .010, yp - .080 - L, oz + z * 1.05 - .004), .0092, .0078), .007) for z, L in ((-.027, .050), (-.009, .060), (.009, .056), (.026, .042))] + [(osso((X, yp - .025, oz - .026), (X - x * .012, yp - .072, oz - .050), .0110, .0088), .010)]
        else: mao += [(elip((X - x * .006, yp - .105, oz - .004), (.011, .042, .034)), .02)]
        C.poe(malha(une(*mao), (X - .06, yp - .17, oz - .08), (X + .06, yp + .09, oz + .07), .0055 if perto else .011, 420 if perto else 60), ANTE + d, None, 'pele')
    # ---- pecas que se ligam e desligam
    f = fora(une((t, .01)), lambda P: t(P) + .004) if False else None
    def avental(P): a = t(P) - .012; return np.maximum(np.maximum(np.maximum(a, -(t(P) + .004)), P[..., 2] + .01), np.maximum(np.abs(P[..., 0]) - np.where(P[..., 1] > cy + .10, .095, .17), P[..., 1] - (cy + .27)))
    C.poe(malha(avental, (-.20, bainha - .02, -.26), (.20, cy + .29, .01), .0125 * s, T(300)), TRONCO, lambda V: suave(cy - .10, cy + .07, V[:, 1]), 'avental', 'avental')
    f = lambda P: np.maximum(np.maximum(np.abs(np.hypot(P[..., 0], (P[..., 2]) / .84) - (.185 if qual != "idosa" else .225)) - (.007 if perto else .014), P[..., 2] + .035), np.maximum(P[..., 1] - cy + .03, .58 - P[..., 1])); C.poe(malha(f, (-.25, .55, -.25), (.25, cy, .0), .0125 * s, T(200)), SAIA, lambda V: 1 - suave(ay - .16, ay + .05, V[:, 1]), 'avental', 'avental')
    X = ox; yp = oy - lc - lm      # objetos na mao direita, no referencial do braco pendurado: a mao fechada aponta para -y e o polegar para -z
    ch = [malha(corta(fora(elip((0, 0, 0), (.036, .036, .034)), elip((0, 0, -.012), (.031, .031, .034))), (0, 0, -.012), (0, 0, -1)), (-.05, -.05, -.05), (.05, .05, .05), .006, 90)]; V, N, F = ch[0]; C.poe((V + v3(X - .030, yp - .065, oz - .045), N, F), ANTE, None, 'branco', 'chavena')
    C.poe(reta([((X - .024, yp - .085, oz - .020), (.010, .145, .072))], 0), ANTE, None, 'preto', 'telemovel')
    Xe = -ox; C.poe(malha(une((caixa((Xe, yp - .330, oz), (.10, .27, .25), .03), .01), (caixa((Xe, yp - .15, oz), (.014, .14, .10), .006), .05)), (Xe - .08, yp - .50, oz - .16), (Xe + .08, yp - .05, oz + .16), .014, T(190)), ANTE + 1, None, 'saco', 'saco')
    # ferramentas de duas maos: origem na mao de cima, o cabo desce por -y (osso FERR)
    C.poe(reta([((0, -.60, 0), (.024, 1.36, .024))], 0), FERR, None, 'madeira', 'vassoura'); C.poe(reta([((0, -1.32, 0), (.34, .16, .05)), ((0, -1.235, 0), (.30, .03, .06))], 0), FERR, None, 'palha', 'vassoura')
    C.poe(reta([((0, -.58, 0), (.028, 1.30, .028))], 0), FERR, None, 'madeira', 'enxada'); C.poe(reta([((0, -1.215, .085), (.15, .014, .19))], 0), FERR, None, 'metal', 'enxada')
    C.poe(reta([((0, 0, 0), (.022, .022, .12)), ((0, -.42, 0), (.020, .84, .020))], 0), FERR, None, 'madeira', 'bengala')
    an = np.radians(14)
    for x in (-1, 1): c_, s_ = np.cos(x * an), np.sin(x * an); R = np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]]); C.poe(reta([((x * .135, 0, -.03), (.28, .36, .004), R)], 0), FERR, None, 'branco', 'jornal')
    C.poe(malha(une((elip((0, oy - .19, .165), (.125, .175, .075)), .01), (caixa((0, oy - .26, .215), (.17, .15, .06), .025), .03)), (-.16, oy - .42, .05), (.16, oy + .03, .30), .016, T(220)), TRONCO, None, 'mochila', 'mochila')
    return C.sai()

def leve(r, g=.050):
    """para muito longe e para as sombras: sem objetos na mao e com os pontos juntos em celulas de 5 cm, osso a osso"""
    V, N, U, W, F = r; F = F[np.isin(W[F[:, 0], 1], [PECA[k] for k in ('sempre', 'semchapeu', 'bone', 'avental')])]
    k = np.c_[np.round(V / g), np.round(U[:, 0]), W]; _, i, inv, n = np.unique(k, axis=0, return_index=True, return_inverse=True, return_counts=True); inv = inv.ravel(); m = lambda A: np.stack([np.bincount(inv, A[:, c]) for c in range(A.shape[1])], 1) / n[:, None]
    V2, N2, U2 = m(V), m(N), m(U); N2 /= np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-9); F = inv[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; _, u = np.unique(np.sort(F, 1), axis=0, return_index=True); F = F[u]
    usa, F = np.unique(F, return_inverse=True); return V2[usa], N2[usa], U2[usa], W[i][usa], F.reshape(-1, 3)
def confere(nome, r):
    V, N, U, W, F = r; assert F.max() < len(V) and np.isfinite(V).all() and np.isfinite(N).all(); print('%-14s %5d triangulos  %5d pontos  altura %.2f' % (nome, len(F), len(V), V[:, 1].max()))
if __name__ == '__main__':
    cab, dados = [], b''
    for q in MED:
        for d, perto in enumerate((True, False, False)):
            r = corpo(q, perto); V, N, U, W, F = r = leve(r) if d == 2 else r; confere(q + ('', ' ao meio', ' ao longe')[d], r); cab.append([q + ('', '_meio', '_longe')[d], len(V), F.size])
            for a in (V, N, U, W, np.ones((len(V), 4))): dados += a.astype('<f4').tobytes()
            dados += F.astype('<i4').tobytes()
    h = json.dumps(dict(s=cab, med=MED)).encode(); raw = struct.pack('<i', len(h)) + h + dados; SAI.write_bytes(struct.pack('<i', len(raw)) + gzip.compress(raw, 9, mtime=0)); print(SAI.stat().st_size // 1024, 'KB')
