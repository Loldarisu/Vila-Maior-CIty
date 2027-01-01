#!/usr/bin/env python3
"""Faz os carros do transito e dos estacionados a partir dos modelos detalhados do jogo.
  build_frota.py carro ID modelo.glb PASTA     um carro: casca leve, roda, versao de longe e as duas imagens (PASTA/ID.npz)
  build_frota.py juntar PASTA jogo/carros/transito   junta todos: frota.glb, frota_cor.png e frota_forma.png
O carro detalhado (100 a 200 mil triangulos) e fechado numa casca lisa, reduzida a poucos milhares, e tudo o que se perde (frinchas, puxadores,
grelhas, farois, jantes) fica desenhado em duas imagens de 1024 por carro. So se guarda a metade direita; a esquerda e o espelho.
Cor: rgb = cor com a sombra dos cantos, a = pintura (muda de cor em cada carro). Forma: rg = relevo, b = luz (1 medios e travao, .6 dia e presenca), a = vidro.
Eixos no Blender: frente = +Y, direita = +X, chao em z = 0. Precisa de bpy, numpy, scipy, scikit-image e pillow."""
import sys, os, math, json, time
import numpy as np
LADO = 1024; ESC = 226.0; ESC_F = 372.0; ZT = 1.56; YM = 0.0      # pontos por metro (lado e cima; frente e traseira), altura e meio do carro; carro() acerta-os a cada modelo
NADA = {'farol_vidro', 'farolim_vidro', 'matricula', 'autocolante', 'fundo_chapa', 'letras', 'letra_cinza'}      # nao vao para a imagem
LUZ = {'luz_medios': 1, 'luz_dia': .6, 'luz_travao': 1, 'luz_presenca': .6, 'luz_pisca_dir': 1, 'luz_pisca_esq': 1}
COR = {'vidro': (.010, .012, .014), 'farol_fundo': (.46, .47, .49), 'farol_prata': (.5, .51, .53), 'luz_dia': (.85, .88, .92), 'luz_medios': (.85, .88, .92), 'luz_presenca': (.42, .012, .012), 'luz_travao': (.50, .012, .012), 'farolim': (.30, .010, .010), 'luz_pisca_dir': (.85, .28, .03), 'luz_pisca_esq': (.85, .28, .03),
       'cromado': (.60, .61, .63), 'luz_marcha_atras': (.62, .62, .62), 'espelho': (.30, .33, .36), 'pneu': (.022, .022, .023), 'pneu_sulco': (.010, .010, .010), 'preto': (.014, .014, .015), 'plastico': (.030, .030, .032), 'junta': (.006, .006, .006), 'escape_dentro': (.004, .004, .004)}
# escuro: canto da imagem reservado as zonas sem desenho; por ordem: preto, pneu, pintura lisa, plastico, espelho
AMOSTRAS = [('preto', (.012, .012, .012), 0), ('pneu', (.022, .022, .023), 0), ('pintura', (1, 1, 1), 1), ('plastico', (.030, .030, .032), 0), ('espelho', (.30, .33, .36), 0)]
def amostra(k): return ((6 + 12 * k) / LADO, 1 - 1018 / LADO)
RC = (700 + 160, 560 + 160, 156)      # roda: centro e raio, em pontos (y para baixo)
def quadro(ch, p):
    """ponto do atlas (x, y para baixo) de um ponto da carrocaria, conforme a vista: 0 lado, 1 cima, 2 frente, 3 tras"""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    if ch == 0: return np.stack([LADO / 2 - (y - YM) * ESC, 6 + (ZT - z) * ESC], -1)
    if ch == 1: return np.stack([LADO / 2 - (y - YM) * ESC, 342 + np.abs(x) * ESC], -1)
    if ch == 2: return np.stack([4 + np.abs(x) * ESC_F, 554 + (ZT - z) * ESC_F], -1)
    return np.stack([350 + np.abs(x) * ESC_F, 554 + (ZT - z) * ESC_F], -1)

def carro(ID, glb, pasta):
    import bpy, bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from scipy import ndimage as nd
    from skimage.measure import marching_cubes
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); O = bpy.data.objects; COL = bpy.context.scene.collection
    cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frota.json'))).get(ID, {})
    def ler(nome):
        o = O[nome]; me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); v = np.array([tuple(q.co) for q in me.vertices]); v = v @ M[:3, :3].T + M[:3, 3]
        nm = [(m.name.split('.')[0] if m else 'preto') for m in me.materials]; t = np.array([tuple(q.vertices) for q in me.loop_triangles]); k = np.array([q.material_index for q in me.loop_triangles]); base = {}
        for m in me.materials:
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); base[m.name.split('.')[0]] = tuple(b.inputs['Base Color'].default_value[:3]) if b else (.02,) * 3
        return o, v, t, np.array(nm)[k], base
    ext, V, T, K, BASE = ler('exterior'); ro, VR, TR, KR, BR = ler('roda_malha'); VR = VR - np.array(ro.matrix_world)[:3, 3]; BASE = {**BR, **BASE}
    raio = float(np.abs(VR[:, 1:]).max()); larg = float(VR[:, 0].max() - VR[:, 0].min())
    d = json.load(open(os.path.join(os.path.dirname(glb), 'dados.json'))) if os.path.exists(os.path.join(os.path.dirname(glb), 'dados.json')) else {'eixos': cfg['medidas'][0], 'via': cfg['medidas'][1]}; eixos, via = float(d['eixos']), float(d['via'])
    frente = [eixos / 2, -eixos / 2]; eix = d.get('eixo_y', frente)
    C = V[T].mean(1); bom = ~np.isin(K, list(NADA)); placas = []
    for s in (1, -1):
        m = (K == 'matricula') & (C[:, 1] * s > 0)
        if m.any(): q = V[T[m]].reshape(-1, 3); placas.append((s, q.min(0), q.max(0)))
    if cfg.get('forro'):      # modelos de outros autores: tira as faces de dentro, coladas a chapa, que no jogo nao se veem por estarem de costas
        bq = BVHTree.FromPolygons([tuple(q) for q in V], [tuple(map(int, q)) for q in T]); nf = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); nf /= np.linalg.norm(nf, axis=1)[:, None] + 1e-15; livre = {}
        def sai_(i): 
            if i not in livre: livre[i] = bq.ray_cast(Vector(C[i] + nf[i] * .0015), Vector(nf[i]), 2.5)[0] is None
            return livre[i]
        tir = 0
        for i in np.where(bom)[0]:
            g = bq.ray_cast(Vector(C[i] - nf[i] * 2e-5), Vector(-nf[i]), .014)
            if g[0] is not None and g[2] != i and nf[g[2]] @ nf[i] < -.5 and not sai_(i) and sai_(g[2]): bom[i] = False; tir += 1
        print('  forro tirado', tir)
    ar_ = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); ce = np.abs(C[:, 0]) < .6; oz = np.argsort(C[ce, 2]); ac_ = np.cumsum(ar_[ce][oz]); zt = C[ce, 2][oz][np.searchsorted(ac_, ac_[-1] * .9985)] + .025; bom &= C[:, 2] < zt      # sem antena
    # letras da tampa: fora, porque do outro lado ficavam ao contrario
    for x0, x1, y0, y1, z0, z1 in cfg.get('tira', [[.085, .74, -2.5, -1.3, .55, 1.0]]): bom &= ~((C[:, 0] > x0) & (C[:, 0] < x1) & (C[:, 1] > y0) & (C[:, 1] < y1) & (C[:, 2] > z0) & (C[:, 2] < z1) & ~np.isin(K, ['pintura', 'vidro', 'plastico', 'preto', 'junta', *LUZ]))
    global ESC, ESC_F, ZT, YM
    ys_ = V[T[bom]].reshape(-1, 3)[:, 1]; ZT = zt + .01; YM = float(ys_.max() + ys_.min()) / 2; ESC = min(226.0, 1000 / float(np.ptp(ys_)), 330 / (ZT - .10), 200 / float(np.percentile(np.abs(V[T[bom]].reshape(-1, 3)[:, 0]), 99))); ESC_F = min(372.0, 454 / (ZT - .10), 342 / float(np.percentile(np.abs(V[T[bom]].reshape(-1, 3)[:, 0]), 99)))
    # largura da carrocaria sem espelhos, e espelhos a parte
    meio = (np.abs(C[:, 1]) < .9) & (C[:, 2] < .75); xl = float(np.abs(V[T[meio]].reshape(-1, 3)[:, 0]).max())
    ze, ye = cfg.get('espelho', [.80, .20]); cand = (C[:, 2] > ze) & (C[:, 2] < ze + .5) & (C[:, 1] > ye) & (C[:, 1] < ye + .95)
    vm = np.unique(T[bom & cand & (C[:, 0] > 0)]); # o espelho e o que passa para fora da linha da janela
    import itertools
    fora = np.zeros(len(T), bool)
    for y0 in np.arange(ye, ye + .95, .05):      # por fatia: o vidro e a porta estao no percentil 60; o espelho salta mais de 3 cm
        for z0 in np.arange(ze, ze + .5, .05):
            m = bom & (np.abs(C[:, 1] - y0) < .03) & (np.abs(C[:, 2] - z0) < .03) & (np.abs(C[:, 0]) > .3); g = m & np.isin(K, ['vidro', 'borracha', 'junta', 'preto_brilhante', 'pintura', 'plastico'])
            if g.any():
                xs = np.abs(C[g, 0]); xs = np.sort(xs); ref = xs[0]; 
                for a, b in zip(xs, xs[1:]):
                    if b - a > .022: break
                    ref = b
                fora |= m & (np.abs(C[:, 0]) > max(ref, xl - .14) + .02)
    marca = np.array([str(k_).startswith('esp') for k_ in K]); fora = marca if np.array([str(k_).startswith('esp_') for k_ in K]).any() else fora      # nos carros de build_frota_novos.py o espelho traz nomes proprios
    esp = fora & (C[:, 0] > 0); print(ID, 'espelho', esp.sum(), 'tri; largura', round(xl, 3), 'topo', round(zt, 3)); bom &= ~fora
    vidros = np.isin(K, ['farol_vidro', 'farolim_vidro']); pele = (bom | vidros & ~fora & (C[:, 2] < zt)); Tp = T[pele]; Tb = T[bom]; Kb = K[bom]      # a casca pousa nos vidros dos farois; a imagem mostra o que esta por tras
    # ---- casca fechada: o que o ar de fora nao alcanca e carro
    h = .014; A = np.array([-1.15, float(V[:, 1].min()) - .12, .06]); N = (np.array([2.3, float(np.ptp(V[:, 1])) + .24, zt + .12]) / h).astype(int) // 2 * 2; cheio = np.zeros(N, bool)
    P = V[Tp]; a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2; L = np.maximum.reduce([np.linalg.norm(P[:, i] - P[:, (i + 1) % 3], axis=1) for i in range(3)]); n = np.ceil(L / (h * .55)).astype(int) + 1
    for k in np.unique(n):
        q = P[n == k]; ij = np.array([(i / k, j / k) for i in range(k + 1) for j in range(k + 1 - i)])
        for s in range(0, len(q), 20000):
            w = q[s:s + 20000]; pt = w[:, None, 0] + ij[None, :, :1] * (w[:, None, 1] - w[:, None, 0]) + ij[None, :, 1:] * (w[:, None, 2] - w[:, None, 0]); g = ((pt.reshape(-1, 3) - A) / h).astype(int); cheio[tuple(np.clip(g, 0, N - 1).T)] = True
    X, Y, Zz = [A[i] + (np.arange(N[i]) + .5) * h for i in range(3)]; ax = np.abs(X); perfil = np.where(cheio, ax[:, None, None], 0).max(0)      # meia largura em cada (y, z)
    ysup = np.where(cheio.any((0, 2)))[0]; yy, zz = np.meshgrid(Y, Zz, indexing='ij'); pf = nd.maximum_filter(perfil, size=3)
    # contorno de cada cava, em 15 direcoes: onde comeca a chapa do lado
    cavas = []; ANG = np.radians(np.linspace(-14, 194, 15)); tem = nd.maximum_filter(perfil, size=3) > xl - .17
    for ey in eix:
        rs = []
        for g in ANG:
            rr_ = np.arange(raio * .9, raio + .16, .004); iy = ((ey + rr_ * np.cos(g) - A[1]) / h).astype(int); iz = np.clip(((raio + rr_ * np.sin(g) - A[2]) / h).astype(int), 0, N[2] - 1); q = tem[iy, iz]; rs.append(rr_[np.argmax(q)] + .006 if q.any() else np.nan)
        rs = np.array(rs); rs[~np.isfinite(rs)] = np.nanmedian(rs); rs = np.clip(nd.median_filter(rs, 5, mode='nearest'), raio + .012, raio + .11); cavas.append([(ey + a_ * math.cos(g), raio + a_ * math.sin(g)) for a_, g in zip(rs, ANG)])
        rt = np.interp(np.arctan2(zz - raio, yy - ey + 1e-9), ANG[ANG < math.pi - .05], rs[ANG < math.pi - .05]); rt = np.where((zz < raio) & (yy < ey), rs[-1], rt); tampa = (np.hypot(yy - ey, zz - raio) < rt + .012) | (zz < raio) & (np.abs(yy - ey) < np.where(yy > ey, rs[0], rs[-1]) * math.cos(ANG[0]) + .01)
        xe = np.array([pf[int((ey + (a_ + .022) * math.cos(g) - A[1]) / h), min(int((raio + (a_ + .022) * math.sin(g) - A[2]) / h), N[2] - 1)] for a_, g in zip(rs, ANG)]); xe = np.where(xe > .5, xe - .008, xl - .05); m_ = ANG < math.pi - .05; xt = np.where((zz < raio) & (yy < ey), xe[-1], np.interp(np.arctan2(zz - raio, yy - ey + 1e-9), ANG[m_], xe[m_]))
        for ix in range(N[0]):      # tampa por fora: a cava corta-se depois, com um bordo limpo
            if ax[ix] > .5: cheio[ix] |= tampa & (np.abs(ax[ix] - xt) < h) & (zz > .12)
    # fundo: uma chapa a altura mais baixa da carrocaria em cada sitio
    zl = np.full(N[1], np.nan); lim = perfil > .45
    for iy in range(ysup[0], ysup[-1] + 1):
        if min(abs(Y[iy] - ey) for ey in eix) > raio + .10 and lim[iy].any(): zl[iy] = Zz[np.argmax(lim[iy])]
    bons = np.isfinite(zl); zl = np.interp(np.arange(N[1]), np.where(bons)[0], zl[bons]); zl = nd.gaussian_filter1d(nd.median_filter(zl, 25), 4); wx = nd.maximum_filter(perfil, size=(5, 25)).max(1); chao_z = float(zl[bons].min())
    # dentro = tem chapa por cima, para fora, a frente e atras; por baixo manda a altura do fundo. Nao depende de a malha ser estanque
    cheio = nd.binary_closing(cheio, iterations=2); cheio |= cheio[::-1]; co = lambda a_, e_: np.maximum.accumulate(a_, axis=e_); cima = co(cheio[:, :, ::-1], 2)[:, :, ::-1]; tras_ = co(cheio, 1); fr_ = co(cheio[:, ::-1], 1)[:, ::-1]; mx = N[0] // 2
    lado_ = np.concatenate([co(cheio[:mx], 0), co(cheio[mx:][::-1], 0)[::-1]], 0); solido = cima & tras_ & fr_ & lado_ & (Zz[None, None] >= zl[None, :, None] - h)
    l2, k2 = nd.label(solido); tam = nd.sum(solido, l2, range(1, k2 + 1)); solido = l2 == 1 + int(np.argmax(tam)); solido |= solido[::-1]; assert solido.sum() * h ** 3 > 2.5, 'a casca tem um buraco: %s' % ID; print('  casca', solido.sum() * h ** 3, 'm3', round(time.time() - t0, 1), 's')
    S = nd.gaussian_filter(solido.astype(np.float32), .9); v, f, _, _ = marching_cubes(S, .5); v = (v + .5) * h + A
    bv = BVHTree.FromPolygons([tuple(q) for q in V], [tuple(map(int, q)) for q in Tp[K[pele] != 'fundo_chapa']])
    bm = bmesh.new(); vs = [bm.verts.new(q) for q in v]; [bm.faces.new([vs[i] for i in q]) for q in f]; bm.normal_update()
    if sum(q.calc_area() * q.normal.dot(q.calc_center_median() - Vector((0, 0, .7))) for q in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.normal_update()
    for _ in range(2): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); mov = 0; novo = {}
    for q in bm.verts:
        r = bv.ray_cast(q.co + q.normal * .035, -q.normal, .07)
        if r[0] is not None and r[1].dot(q.normal) > .3: novo[q] = r[0]; mov += 1
    for q, c in novo.items(): q.co = c
    for _ in range(1): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-4)
    print('  pousados', mov, 'de', len(v), round(time.time() - t0, 1), 's')
    FUNDO = .50
    def cavar(b, c):
        P = [(c[0][0], -.2)] + list(c) + [(c[-1][0], -.2)]; lados = [(P[i], P[i + 1]) for i in range(len(P) - 1)]; cy = (c[0][0] + c[-1][0]) / 2
        def corte(zona, co, no):
            z_ = [f for f in b.faces if zona(f)]
            if z_: bmesh.ops.bisect_plane(b, geom=list({x for f in z_ for x in list(f.verts) + list(f.edges)}) + z_, plane_co=co, plane_no=no, dist=1e-5)
        perto_ = lambda f: max(v.co.x for v in f.verts) > FUNDO - .01 and any(abs(v.co.y - cy) < raio + .35 for v in f.verts) and min(v.co.z for v in f.verts) < raio * 2 + .3
        corte(lambda f: perto_(f) and f.normal.z < -.3 and max(v.co.z for v in f.verts) < .6, (FUNDO, 0, 0), (1, 0, 0))
        for (y0, z0), (y1, z1) in lados:
            L = math.hypot(y1 - y0, z1 - z0); a0, a1, b0, b1 = min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
            corte(lambda f: perto_(f) and max(v.co.y for v in f.verts) > a0 and min(v.co.y for v in f.verts) < a1 and max(v.co.z for v in f.verts) > b0 and min(v.co.z for v in f.verts) < b1, (0, y0, z0), (0, -(z1 - z0) / L, (y1 - y0) / L))
        def dentro_(y, z):
            r_ = False
            for (y0, z0), (y1, z1) in lados + [(P[-1], P[0])]:
                if (z0 > z) != (z1 > z) and y < (y1 - y0) * (z - z0) / (z1 - z0) + y0: r_ = not r_
            return r_
        fora_ = [f for f in b.faces if f.calc_center_median().x > FUNDO and dentro_(f.calc_center_median().y, f.calc_center_median().z)]; bmesh.ops.delete(b, geom=fora_, context='FACES')
        from mathutils.bvhtree import BVHTree as BT
        bt = BT.FromBMesh(b); k_ = b.faces.layers.int.get('cava') or b.faces.layers.int.new('cava'); d_ = []
        for y, z in P:      # forro: da borda para dentro, e a parede do fundo
            z = max(z, chao_z + .02); hit = bt.ray_cast(Vector((1.5, y + (.006 if y > cy else -.006), z + .006)), Vector((-1, 0, 0))); xs = hit[0].x if hit[0] is not None and hit[0].x > FUNDO + .05 else xl - .03; d_.append((b.verts.new((xs - .002, y, z)), b.verts.new((FUNDO, y, z))))
        for (a_, c_), (e_, g_) in zip(d_, d_[1:]): b.faces.new((a_, e_, g_, c_))
        b.faces.new([q[1] for q in d_])
    def reduzir(bm, alvo, nome):
        me = bpy.data.meshes.new(nome); bm.to_mesh(me); o = O.new(nome, me); COL.objects.link(o); bpy.context.view_layer.objects.active = o
        q = o.modifiers.new('d', 'DECIMATE'); q.ratio = alvo / (sum(len(p.vertices) - 2 for p in me.polygons)); q.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); O.remove(o)
        if nome != 'esp':
            bm2 = bmesh.new(); bm2.from_mesh(m2); [cavar(bm2, c[::1 if nome == 'perto' else 3]) for c in cavas]; bmesh.ops.triangulate(bm2, faces=bm2.faces[:]); bm2.to_mesh(m2); bm2.free()
        vv = np.array([tuple(p.co) for p in m2.vertices]); ff = np.array([tuple(p.vertices) for p in m2.polygons]); vv[np.abs(vv[:, 0]) < .004, 0] = 0; return vv, ff
    def abrir(vv, ff):
        """normais, vista de cada triangulo e vertices repetidos onde a vista muda"""
        fn = np.cross(vv[ff[:, 1]] - vv[ff[:, 0]], vv[ff[:, 2]] - vv[ff[:, 0]]); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-9; ff, fn, ar = ff[ok], fn[ok], ar[ok]; u = fn / ar[:, None]
        e = np.stack([u[:, 0] * 1.0, u[:, 2] * 1.0, u[:, 1] * 1.05, -u[:, 1] * 1.05], 1); cc = vv[ff].mean(1)
        viz = {}; 
        for i, q in enumerate(ff):
            for a_ in range(3): viz.setdefault(frozenset((q[a_], q[(a_ + 1) % 3])), []).append(i)
        for _ in range(3):
            e2 = e.copy()
            for g in viz.values():
                if len(g) == 2: e2[g[0]] += e[g[1]] * .30; e2[g[1]] += e[g[0]] * .30
            e = e2 / 1.9
        ch = e.argmax(1); tapa = BVHTree.FromPolygons([tuple(q) for q in vv], [tuple(map(int, q)) for q in ff]); EIXOS = [Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((0, -1, 0))]
        for i in range(len(ff)):      # cada bocado vai para uma vista de onde se ve mesmo; senao dois bocados ficavam no mesmo sitio da imagem
            for c_ in (-e[i]).argsort():
                if e[i, c_] < .12: ch[i] = 4; break
                if not (c_ == 2 and cc[i, 1] < .6 or c_ == 3 and cc[i, 1] > -.3) and tapa.ray_cast(Vector(cc[i] + u[i] * 1e-3) + EIXOS[c_] * .004, EIXOS[c_])[0] is None: ch[i] = c_; break
            else: ch[i] = 4
        forro = np.zeros(len(ff), bool)
        for c_ in cavas: forro |= np.array([cc_[0] > FUNDO - .005 and min(math.hypot(cc_[1] - y_, cc_[2] - z_) for y_, z_ in c_) < .09 and (cc_[0] < FUNDO + .005 or abs(u_[0]) < .2) and math.hypot(cc_[1] - (c_[0][0] + c_[-1][0]) / 2, cc_[2] - raio) < raio + .11 and u_[1] * (cc_[1] - (c_[0][0] + c_[-1][0]) / 2) + u_[2] * (cc_[2] - raio) < .02 or abs(cc_[0] - FUNDO) < .003 and u_[0] > .95 and math.hypot(cc_[1] - (c_[0][0] + c_[-1][0]) / 2, cc_[2] - raio) < raio + .1 for cc_, u_ in zip(cc, u)])
        ch[(u[:, 2] < -.55) & (cc[:, 2] < .45) | forro] = 4
        nv = np.zeros_like(vv); 
        for a_ in range(3): np.add.at(nv, ff[:, a_], fn * (ch != 4)[:, None] + fn * 1e-3)
        nv[vv[:, 0] == 0, 0] = 0; nv /= np.linalg.norm(nv, axis=1)[:, None] + 1e-12; ix = {}; w = []; nf = []
        for q, c in zip(ff, ch): nf.append([ix.setdefault((i, c), len(ix)) for i in q])
        w = list(ix); iv = np.array([k[0] for k in w]); cv = np.array([k[1] for k in w]); p = vv[iv]; uv = np.zeros((len(w), 2))
        for c in range(4): m = cv == c; uv[m] = quadro(c, p[m]) / LADO
        uv[:, 1] = 1 - uv[:, 1]; uv[cv == 4] = amostra(0); return p, nv[iv], uv, np.array(nf), cv
    perto = abrir(*reduzir(bm, cfg.get('tri', 2100), 'perto')); longe = abrir(*reduzir(bm, 230, 'longe')); bm.free()
    print('  metade perto', len(perto[3]), 'longe', len(longe[3]), round(time.time() - t0, 1), 's')
    # ---- imagens
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 6; sc.cycles.use_denoising = False; sc.render.bake.margin = 8; sc.render.bake.use_selected_to_active = True; sc.render.bake.normal_space = 'TANGENT'
    sc.world = bpy.data.worlds.new('w'); EM = {}
    def material(n, modo):
        if (n, modo) in EM: return EM[n, modo]
        m = bpy.data.materials.new(n + modo); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); pint = n.startswith('pintura') and n not in cfg.get('fixas', [])
        if modo == 'n': s = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(s.outputs[0], out.inputs[0]); EM[n, modo] = m; return m
        s = nt.nodes.new('ShaderNodeEmission'); nt.links.new(s.outputs[0], out.inputs[0])
        if modo == 'm': s.inputs[0].default_value = (float(pint), LUZ.get(n, 0.0), float(n == 'vidro'), 1)
        else:
            c = (1, 1, 1) if pint else COR.get(n, BASE.get(n, (.03,) * 3)); ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 6; ao.inputs['Distance'].default_value = .16; ao.inputs['Color'].default_value = (1, 1, 1, 1); g = nt.nodes.new('ShaderNodeMix'); g.data_type = 'RGBA'; f0 = .9 if n in LUZ or n == 'vidro' else .25; g.inputs[6].default_value = tuple(q * f0 for q in c) + (1,); g.inputs[7].default_value = tuple(c) + (1,); nt.links.new(ao.outputs['AO'], g.inputs[0]); nt.links.new(g.outputs[2], s.inputs[0])
        EM[n, modo] = m; return m
    def alta(nome, v, t, k, orig=None):
        me = bpy.data.meshes.new(nome); us, t2 = np.unique(t, return_inverse=True); me.from_pydata([tuple(q) for q in v[us]], [], [tuple(map(int, q)) for q in t2.reshape(-1, 3)]); nm = sorted(set(k)); [me.materials.append(material(q, 'c')) for q in nm]; me.polygons.foreach_set('material_index', [nm.index(q) for q in k]); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); o = O.new(nome, me); COL.objects.link(o); o['nm'] = nm; return o
    dir_ = (V[Tb][:, :, 0].max(1) > -.03); H = alta('alta', V, Tb[dir_], Kb[dir_])
    e_ = cfg.get('roda_fundo', .05); Vd = np.array([(-e_, 0, 0)] + [(-e_, raio * .80 * math.cos(i * math.pi / 16), raio * .80 * math.sin(i * math.pi / 16)) for i in range(32)]); Td = np.array([(0, 1 + i, 1 + (i + 1) % 32) for i in range(32)]); Vt = Vd * [1, .58, .58] + [.006, 0, 0]
    HR = alta('alta_roda', np.concatenate([VR, Vd, Vt]), np.concatenate([TR, Td + len(VR), Td + len(VR) + 33]), np.concatenate([KR, ['preto'] * 32, ['farol_fundo'] * 32]))
    desloca = Vector((20, 0, 0)); HR.location = desloca
    def baixa(nome, p, n, uv, f):
        me = bpy.data.meshes.new(nome); me.from_pydata([tuple(q) for q in p], [], [tuple(map(int, q)) for q in f]); u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', uv[f.reshape(-1)].reshape(-1)); me.shade_smooth(); me.normals_split_custom_set_from_vertices([tuple(q) for q in n]); o = O.new(nome, me); COL.objects.link(o); m = bpy.data.materials.new(nome); m.use_nodes = True; me.materials.append(m); return o
    so = perto[4][perto[3][:, 0]] != 4; B = baixa('baixa', perto[0], perto[1], perto[2], perto[3][so])
    cx, cy, cr = RC; xr = float(VR[:, 0].max()) + .03; q = 1.02 * raio; u0 = lambda sx, sz: ((cx + sx * cr) / LADO, 1 - (cy - sz * cr) / LADO)
    BW = baixa('baixa_roda', np.array([(xr, -q, -q), (xr, q, -q), (xr, q, q), (xr, -q, q)]), np.array([(1, 0, 0)] * 4), np.array([u0(-1, -1), u0(1, -1), u0(1, 1), u0(-1, 1)]), np.array([(0, 1, 2), (0, 2, 3)])); BW.location = desloca
    saida = {}
    def assar(modo, tipo):
        im = bpy.data.images.new(modo, 2 * LADO, 2 * LADO, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0) if modo != 'n' else (.5, .5, 1, 1)
        for al, ba, ext_, mx in ((H, B, .03, .16), (HR, BW, 0, .2)):
            for i, nn in enumerate(al['nm']): al.data.materials[i] = material(nn, modo)
            for m in (ba.data.materials[0],): nd_ = m.node_tree.nodes.get('im') or m.node_tree.nodes.new('ShaderNodeTexImage'); nd_.name = 'im'; nd_.image = im; m.node_tree.nodes.active = nd_
            for o in O: o.select_set(False)
            al.select_set(True); ba.select_set(True); bpy.context.view_layer.objects.active = ba; bpy.ops.object.bake(type=tipo, use_clear=al is H, cage_extrusion=ext_, max_ray_distance=mx, use_selected_to_active=True, margin=12 if al is H else 0)
        r = np.empty(16 * LADO * LADO, np.float32); im.pixels.foreach_get(r); saida[modo] = r.reshape(LADO, 2, LADO, 2, 4).mean((1, 3))[::-1].copy()      # assada ao dobro, para as linhas finas nao ficarem aos degraus
    for o in list(O):
        if o not in (H, HR, B, BW): O.remove(o)
    assar('c', 'EMIT'); sc.cycles.samples = 2; assar('m', 'EMIT'); assar('n', 'NORMAL'); print('  imagens', round(time.time() - t0, 1), 's')
    c, m, n = saida['c'], saida['m'], saida['n']; c[..., 3] = m[..., 0]
    for i, (_, k, p) in enumerate(AMOSTRAS): s = (slice(1012, 1024), slice(12 * i, 12 * i + 12)); c[s] = (*k, p); n[s] = (.5, .5, 1, 1); m[s] = (p, 0, 0, 1)
    rr = lambda a_: np.where(a_ <= .0031308, a_ * 12.92, 1.055 * np.clip(a_, 1e-6, None) ** (1 / 2.4) - .055)
    cor = np.concatenate([rr(np.clip(c[..., :3], 0, 1)), c[..., 3:]], 2); forma = np.stack([n[..., 0], n[..., 1], m[..., 1], m[..., 2]], 2); im8 = lambda a_: (np.clip(a_, 0, 1) * 255 + .5).astype(np.uint8)
    # ---- espelho: envolvente simples
    esv = np.zeros((0, 3)); esf = np.zeros((0, 3), int); esk = 2
    if esp.sum() > 20:
        pe = V[np.unique(T[esp])]; pt_ = pe[pe[:, 0].argsort()[-40:]].mean(0); pe = pe[(pe[:, 0] > pt_[0] - .21) & (np.abs(pe[:, 1] - pt_[1]) < .13) & (np.abs(pe[:, 2] - pt_[2]) < .11)]; be = bmesh.new(); [be.verts.new(q) for q in pe]; r = bmesh.ops.convex_hull(be, input=be.verts[:]); bmesh.ops.delete(be, geom=list({q for q in r['geom_interior'] + r['geom_unused'] if isinstance(q, bmesh.types.BMVert)}), context='VERTS'); esv, esf = reduzir(be, 44, 'esp'); be.free()
        ke, ce = np.unique(K[esp], return_counts=True); esk = 2 if str(ke[ce.argmax()]).startswith(('pintura', 'esp_pintura')) else 3
    np.savez_compressed(os.path.join(pasta, ID + '.npz'), cor=im8(cor), forma=im8(forma), **{k + str(i): a_ for k, g in (('p', perto), ('l', longe)) for i, a_ in enumerate(g)}, esv=esv, esf=esf, esk=esk, placas=np.array([[s, *a_, *b_] for s, a_, b_ in placas]).reshape(-1, 7), roda=np.array([raio, larg, float(VR[:, 0].max()), float(VR[:, 0].min())]), eixos=np.array(eix), via=via, escala=np.array([ESC_F, ZT]), medidas=np.array([xl, float(V[:, 1].max()), float(V[:, 1].min()), zt]))
    print(ID, 'feito em', round(time.time() - t0), 's', flush=True)

if __name__ == '__main__':
    if sys.argv[1] == 'carro': carro(*sys.argv[2:5])
    else: from frota_junta import juntar; juntar(*sys.argv[2:4])
