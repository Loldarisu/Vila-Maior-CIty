#!/usr/bin/env python3
"""Carros que so existem no transito, feitos de raiz com carroca.py: furgao pequeno (Citroen Berlingo), SUV (Nissan Qashqai), carrinha familiar (Renault Megane Break) e furgao grande (Ford Transit).
  build_frota_novos.py ID saida.glb      depois passa-se por build_frota.py, que os torna leves
So tem o que se ve por fora. Medidas das fichas publicas; formas desenhadas a olho. Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import carroca as C; from carroca import *; import bpy
ID = sys.argv[1]; K = C.K
def _bis(f, a, c):
    for _ in range(44):
        m = (a + c) / 2
        if f(m) < 0: a = m
        else: c = m
    return a
um = lambda x, y, z: C.F(np.array([float(x)]), np.array([float(y)]), np.array([float(z)]))[0]
C._acha = _acha = lambda x, z, s: s * _bis(lambda m: um(abs(x), s * m, z), 0, 3.2)
C._lado = _lado = lambda y, z: _bis(lambda m: um(m, y, z), 0, 1.3)
C._cima = _cima = lambda x, y: _bis(lambda m: um(abs(x), y, m), .4, 2.6)
CARROS = dict(
 berlingo=dict(eixo=1.3465, r=.292, rp=.338, via=1.42, comp=2.24, alto=1.90, nariz=(.9, .10), canto=(.060, .34, .030, .16), coroa=.030, vidro=(.30, 1.10),
  topo=[(-2.05, 1.62), (-1.95, 1.72), (-1.80, 1.765), (-1.5, 1.79), (-1.0, 1.805), (-.3, 1.80), (.0, 1.785), (.18, 1.755), (.34, 1.69), (.60, 1.50), (.86, 1.30), (1.08, 1.135), (1.18, 1.085), (1.40, 1.045), (1.65, .985), (1.88, .905), (2.02, .83), (2.13, .72), (2.4, .4)],
  frente=[(.10, 1.98), (.18, 2.05), (.27, 2.105), (.36, 2.140), (.50, 2.150), (.57, 2.135), (.66, 2.100), (.76, 2.050), (.86, 1.96), (.95, 1.78), (1.05, 1.45), (1.3, .9), (1.9, .2)],
  tras=[(.10, 1.86), (.2, 1.92), (.3, 1.970), (.45, 1.990), (.55, 1.985), (.66, 1.955), (.9, 1.945), (1.2, 1.930), (1.5, 1.895), (1.68, 1.850), (1.80, 1.76), (1.95, 1.5)],
  largo=[(.10, .77), (.2, .822), (.32, .850), (.6, .862), (.85, .860), (1.0, .850), (1.15, .828), (1.4, .783), (1.6, .742), (1.72, .710), (1.9, .62)]),
 qashqai=dict(eixo=1.315, r=.340, rp=.392, via=1.54, comp=2.30, alto=1.72, nariz=(.9, .12), canto=(.080, .42, .060, .26), coroa=.030, vidro=(.24, .98),
  topo=[(-2.25, 1.10), (-2.10, 1.30), (-1.95, 1.425), (-1.75, 1.505), (-1.4, 1.560), (-.8, 1.598), (-.35, 1.605), (-.02, 1.585), (.18, 1.540), (.45, 1.420), (.72, 1.270), (.96, 1.130), (1.08, 1.085), (1.30, 1.060), (1.60, 1.010), (1.85, .955), (2.02, .890), (2.14, .790), (2.4, .45)],
  frente=[(.10, 1.98), (.2, 2.08), (.3, 2.155), (.45, 2.200), (.6, 2.215), (.72, 2.200), (.82, 2.150), (.92, 2.04), (1.0, 1.82), (1.1, 1.45), (1.7, .4)],
  tras=[(.10, 1.84), (.22, 1.95), (.35, 2.045), (.55, 2.095), (.68, 2.080), (.85, 2.055), (1.0, 2.035), (1.08, 2.005), (1.2, 1.915), (1.35, 1.790), (1.5, 1.60), (1.65, 1.3)],
  largo=[(.10, .80), (.2, .842), (.35, .876), (.6, .892), (.8, .889), (.93, .873), (1.03, .845), (1.2, .783), (1.35, .727), (1.5, .665), (1.65, .58)]),
 megane=dict(eixo=1.343, r=.316, rp=.362, via=1.515, comp=2.40, alto=1.60, nariz=(.9, .12), canto=(.085, .46, .050, .26), coroa=.030, vidro=(.20, 1.00),
  topo=[(-2.42, .90), (-2.27, 1.10), (-2.17, 1.25), (-2.02, 1.360), (-1.8, 1.415), (-1.2, 1.450), (-.6, 1.463), (-.20, 1.455), (.05, 1.425), (.22, 1.375), (.50, 1.245), (.78, 1.105), (1.00, 1.000), (1.12, .965), (1.35, .935), (1.62, .890), (1.88, .825), (2.05, .745), (2.16, .645), (2.4, .35)],
  frente=[(.10, 1.95), (.17, 2.04), (.25, 2.125), (.38, 2.190), (.5, 2.210), (.6, 2.190), (.7, 2.125), (.78, 2.02), (.86, 1.82), (.95, 1.45), (1.5, .2)],
  tras=[(.10, 2.04), (.2, 2.15), (.32, 2.245), (.5, 2.290), (.65, 2.280), (.8, 2.265), (.95, 2.235), (1.05, 2.190), (1.2, 2.085), (1.33, 1.95), (1.45, 1.7)],
  largo=[(.10, .78), (.18, .826), (.3, .862), (.5, .884), (.7, .886), (.84, .872), (.94, .845), (1.1, .778), (1.3, .682), (1.42, .612), (1.55, .50)]),
 transit=dict(eixo=1.65, r=.345, rp=.400, via=1.72, comp=2.74, alto=2.36, larg=1.06, nariz=(1.3, .12), canto=(.060, .30, .016, .09), coroa=.035, vidro=(.95, 1.70),
  topo=[(-2.75, 2.02), (-2.62, 2.14), (-2.45, 2.20), (-2.0, 2.235), (-1.0, 2.25), (.2, 2.245), (.55, 2.215), (.78, 2.130), (.95, 2.000), (1.20, 1.775), (1.45, 1.545), (1.68, 1.335), (1.80, 1.265), (1.95, 1.225), (2.20, 1.145), (2.40, 1.040), (2.52, .925), (2.8, .5)],
  frente=[(.10, 2.34), (.2, 2.42), (.3, 2.500), (.42, 2.560), (.6, 2.580), (.78, 2.565), (.92, 2.515), (1.04, 2.42), (1.14, 2.22), (1.25, 1.9), (2.4, .4)],
  tras=[(.10, 2.46), (.25, 2.56), (.4, 2.635), (.55, 2.650), (.7, 2.640), (1.2, 2.630), (1.7, 2.605), (2.0, 2.570), (2.15, 2.52), (2.35, 2.35)],
  largo=[(.10, .87), (.22, .925), (.35, .965), (.6, .985), (1.0, .986), (1.25, .970), (1.6, .935), (1.9, .893), (2.1, .855), (2.3, .76)]))
c = CARROS[ID]; EIXO, R, RP = c['eixo'], c['r'], c['rp']; ZR = R; TOPO, FRENTE, TRAS, LARGO = (curva(c[k]) for k in ('topo', 'frente', 'tras', 'largo')); W = max(p[1] for p in c['largo'])
def forma(x, y, z):
    a = np.abs(x); u = a / W; yn = c['frente'][4][1]; yt = c['tras'][3][1]
    cava = sum(.016 * np.exp(-((np.hypot(y - s * EIXO, z - ZR) - RP - .020) / .055) ** 2) for s in (-1, 1)) * (z < RP + ZR + .25)
    lado = a - LARGO(z) - cava + c['nariz'][1] * np.clip((y - c['nariz'][0]) / (yn - c['nariz'][0]), 0, 1) ** 2.2 + .030 * np.clip((-y - .8) / (yt - .8), 0, 1) ** 2
    lado = lado - .007 * np.exp(-((z - (.62 + .03 * y / 2)) / .05) ** 2)      # vinco ao longo das portas
    k = c['canto']; frente = y - FRENTE(z) + k[0] * u ** 2 + k[1] * u ** 7; tras = -y - TRAS(z) + k[2] * u ** 2 + k[3] * u ** 9
    v0, v1 = c['vidro']; vid = np.clip((y - v0) / .3, 0, 1) * np.clip((v1 + .35 - y) / .3, 0, 1) * .13 * u ** 2; capo = np.clip((y - v1) / .25, 0, 1)
    topo = z - TOPO(y + vid) + (c['coroa'] + .030 * capo) * u ** 2.4; topo = topo - .008 * capo * np.exp(-((a - .46 * W / .88) / .05) ** 2)
    return smax([smax([lado, topo], .085), smax([frente, tras, .165 - z], .04)], .050)
corpo(forma, EIXO, RP, ZR, alto=c['alto'], comp=c['comp'], larg=c.get('larg', .98))
for e in (EIXO, -EIXO): recorte('lado', circulo(e, ZR, RP), 'cava')
P_ = ('pintura',); FN = lambda q: q.y > EIXO + .05; TR = lambda q: q.y < -EIXO - .1; CP = lambda q: q.y > 0
def janela(P, r=.03, aro=.022): P = cantos(P, r); recorte('lado', P, 'borracha', P_); recorte('lado', encolher(P, aro), 'vidro', ('borracha',))
def costura(P, v='lado', filtro=None, l=.006): linha(v, suave(P, 3, False), l, filtro=filtro)
def farol(P, luzes, pisca=None):      # contorno de frente, circulos de luz (x, z, raio) e zona do pisca
    recorte('frente', P, 'junta', P_, FN, .03); q = encolher(P, .008); recorte('frente', q, 'farol_fundo', ('junta',), FN, .03)
    if pisca: recorte('frente', pisca, 'pisca', ('farol_fundo',), FN, .03)
    for x, z, r in luzes: recorte('frente', circulo(x, z, r + .008, 20), 'cromado', ('farol_fundo',), FN, .03); recorte('frente', circulo(x, z, r, 20), 'luz_medios', ('cromado',), FN, .03)
TRAS_ = []
def farolim(P, zonas, v='tras', f=TR):      # zonas: (nome, z0, z1). Chama-se de tras e depois de lado: a lente e o que cabe nos dois contornos
    if v == 'tras': TRAS_[:] = [P, zonas]; return
    _lente(P, zonas, 'lado', lambda q: TR(q) and abs(q.x) > .78); _lente(*TRAS_, 'tras', lambda q: TR(q) and (abs(q.x) < .78 or dentro((q.y, q.z), P)))
def _lente(P, zonas, v, f):
    recorte(v, P, 'junta', P_, f, .03)
    for n, z0, z1 in zonas: recorte(v, [(-3, z0), (3, z0), (3, z1), (-3, z1)], n, ('junta',), (lambda q: f(q) and dentro((q.x if v == 'tras' else q.y, q.z), encolher(P, .004))), .03)
def para_brisas(y0, z_alto, x0, x1, yb, yc):      # visto de cima: baixo (yb ao meio, yc no canto) e cima
    G = [(-.01, yb), (x0 * .6, yb - (yb - yc) * .42), (x0, yc), (x1, y0 - .04), (x1 * .6, y0 - .008), (-.01, y0)]; recorte('cima', [(x + .022 * (x > 0), y + (.022 if i < 3 else -.022)) for i, (x, y) in enumerate(G)], 'borracha', P_, CP, .05); recorte('cima', G, 'vidro', ('borracha',), CP, .05)
def grelha_(P, n='grelha', f=FN): recorte('frente', P, n, None, f, .05)
ESP = None; PUX = []; CH = []; JANTE = 'liga'
if ID == 'berlingo':
    janela([(1.03, 1.085), (.96, 1.16), (.47, 1.555), (.34, 1.605), (-.27, 1.625), (-.29, 1.070)]); para_brisas(.315, 1.69, .700, .585, 1.075, .90)
    costura([(1.07, 1.06), (1.06, .80), (.99, .50), (.93, .30), (.6, .275), (-.25, .275), (-.32, .32), (-.33, .9), (-.33, 1.55), (-.30, 1.655), (.30, 1.64)]); costura([(-.37, 1.655), (-.37, 1.0), (-.37, .30)]); costura([(-.40, .285), (-.93, .285)]); costura([(-1.13, .74), (-1.13, 1.66)]); costura([(-.37, 1.66), (-1.13, 1.66)]); linha('lado', [(-1.15, 1.02), (-1.86, 1.02)], .014)
    recorte('lado', [(.97, .47), (.97, .555), (-.93, .555), (-.93, .47)], 'plastico', None)
    recorte('frente', [(-.01, .10), (1, .10), (1, .535), (-.01, .535)], 'plastico', P_, FN, .02); recorte('lado', [(1.64, .10), (1.64, .535), (2.4, .535), (2.4, .10)], 'plastico', P_, None, .02); recorte('lado', [(-1.64, .10), (-1.64, .56), (-2.4, .56), (-2.4, .10)], 'plastico', P_, None, .02); recorte('tras', [(-.01, .10), (1, .10), (1, .56), (-.01, .56)], 'plastico', P_, TR, .02)
    grelha_(cantos([(-.01, .24), (.42, .24), (.46, .40), (-.01, .40)], .03)); grelha_(cantos([(-.01, .610), (.36, .620), (.40, .700), (-.01, .715)], .02)); farol(suave([(.44, .655), (.50, .605), (.66, .600), (.79, .640), (.815, .74), (.79, .845), (.70, .860), (.56, .790)], 3), [(.585, .690, .062), (.700, .725, .052)], [(.785, .60), (.9, .60), (.9, .9), (.785, .9)])
    for a_, b_ in ((.055, .59),): recorte('tras', cantos([(a_, 1.06), (b_ + .02, 1.06), (b_ - .03, 1.53), (a_, 1.55)], .04), 'borracha', P_, TR); recorte('tras', cantos([(a_ + .025, 1.085), (b_ - .01, 1.085), (b_ - .053, 1.505), (a_ + .025, 1.525)], .03), 'vidro', ('borracha',), TR)
    linha('tras', [(.004, .57), (.004, 1.70)], .008, filtro=TR); costura([(.655, .57), (.665, .9), (.635, 1.3), (.585, 1.66), (.50, 1.71), (-.01, 1.72)], 'tras', TR); farolim(cantos([(.770, .80), (.90, .80), (.90, 1.20), (.757, 1.20)], .03), (('luz_presenca', .79, .90), ('luz_marcha_atras', .90, .945), ('pisca', .945, 1.005), ('luz_travao', 1.005, 1.23)))
    farolim(cantos([(-1.715, .80), (-2.1, .80), (-2.1, 1.20), (-1.700, 1.20)], .03), (('luz_presenca', .79, .90), ('luz_marcha_atras', .90, .945), ('pisca', .945, 1.005), ('luz_travao', 1.005, 1.23)), 'lado', TR); ESP = (.90, 1.13, .19, .11, 'plastico'); PUX = [(-.19, .93), (-.50, .93)]; CH = [[.49, 1, 0], [.72, -1, 0]]; JANTE = 'tampao'
if ID == 'qashqai':
    janela([(.965, 1.060), (.86, 1.150), (.42, 1.395), (.20, 1.470), (-.06, 1.495), (-.195, 1.498), (-.155, 1.080)]); janela([(-.205, 1.083), (-.245, 1.498), (-.60, 1.488), (-.98, 1.445), (-1.00, 1.130)]); janela([(-1.050, 1.136), (-1.035, 1.440), (-1.28, 1.395), (-1.50, 1.300), (-1.57, 1.215), (-1.50, 1.180)], .025); para_brisas(.165, 1.53, .720, .560, 1.055, .84)
    costura([(1.00, 1.04), (.985, .80), (.96, .55), (.90, .345), (.6, .335), (-.10, .335), (-.17, .40), (-.18, .8), (-.175, 1.06)]); costura([(-.17, .40), (-.21, .340), (-.72, .34), (-.83, .48), (-.93, .66), (-1.03, .84), (-1.035, 1.12)])
    recorte('lado', [(EIXO - RP - .05, .10), (EIXO - RP - .05, .325), (-EIXO + RP + .05, .325), (-EIXO + RP + .05, .10)], 'plastico', P_, None, .02)
    for e in (EIXO, -EIXO): recorte('lado', circulo(e, ZR, RP + .045), 'plastico', P_)
    recorte('frente', [(-.01, .10), (1, .10), (1, .30), (-.01, .30)], 'plastico', P_, FN, .02); recorte('tras', [(-.01, .10), (1, .10), (1, .40), (-.01, .40)], 'plastico', P_, TR, .02); recorte('lado', [(1.68, .10), (1.68, .30), (2.4, .30), (2.4, .10)], 'plastico', P_, None, .02); recorte('lado', [(-1.68, .10), (-1.68, .40), (-2.4, .40), (-2.4, .10)], 'plastico', P_, None, .02)
    grelha_(cantos([(-.01, .300), (.47, .300), (.55, .46), (-.01, .50)], .03)); grelha_(cantos([(-.01, .655), (.34, .665), (.44, .800), (-.01, .815)], .02)); recorte('frente', cantos([(.60, .35), (.76, .35), (.76, .45), (.60, .45)], .03), 'junta', P_, FN); recorte('frente', circulo(.68, .40, .035, 16), 'farol_fundo', ('junta',), FN)
    farol(suave([(.475, .700), (.54, .672), (.68, .690), (.80, .735), (.875, .800), (.85, .865), (.74, .880), (.58, .835)], 3), [(.600, .752, .052), (.715, .785, .046)], circulo(.808, .822, .022, 14))
    recorte('tras', cantos([(-.01, 1.085), (.66, 1.085), (.56, 1.420), (.48, 1.445), (-.01, 1.455)], .05), 'borracha', P_, TR, .02); recorte('tras', cantos([(-.01, 1.110), (.625, 1.110), (.535, 1.400), (.46, 1.420), (-.01, 1.430)], .04), 'vidro', ('borracha',), TR, .02)
    costura([(-.01, .60), (.50, .605), (.60, .66), (.645, .80), (.665, .92), (.70, 1.07)], 'tras', TR); farolim(suave([(.50, .905), (.60, .880), (.78, .885), (.95, .92), (.95, 1.06), (.78, 1.065), (.62, 1.040)], 3), (('luz_presenca', .87, .935), ('luz_marcha_atras', .935, .965), ('pisca', .965, 1.0), ('luz_travao', 1.0, 1.08)))
    farolim(suave([(-1.77, .99), (-1.85, .92), (-2.2, .89), (-2.2, 1.06), (-1.9, 1.06)], 3), (('luz_presenca', .87, .965), ('luz_travao', .965, 1.08)), 'lado', TR); recorte('tras', cantos([(-.01, .68), (.30, .68), (.32, .83), (-.01, .83)], .02), 'nicho', P_, TR); ESP = (.72, 1.120, .20, .088, 'pintura'); PUX = [(-.06, .945), (-.88, .965)]; CH = [[.585, 1, 0], [.75, -1, 0]]
if ID == 'megane':
    janela([(1.02, .945), (.90, 1.030), (.46, 1.245), (.22, 1.330), (-.06, 1.362), (-.215, 1.366), (-.170, .965)]); janela([(-.220, .968), (-.265, 1.366), (-.62, 1.362), (-1.02, 1.335), (-1.06, 1.010)]); janela([(-1.110, 1.012), (-1.070, 1.332), (-1.50, 1.300), (-1.80, 1.235), (-1.90, 1.120), (-1.84, 1.050)], .03); para_brisas(.20, 1.37, .735, .540, .975, .80)
    costura([(1.05, .925), (1.03, .70), (1.00, .48), (.94, .290), (.6, .270), (-.12, .270), (-.19, .34), (-.20, .7), (-.19, .945)]); costura([(-.19, .34), (-.23, .275), (-.78, .275), (-.89, .42), (-.97, .58), (-1.09, .76), (-1.095, .99)]); recorte('lado', [(.93, .44), (.93, .475), (-.84, .475), (-.84, .44)], 'plastico', P_)
    grelha_(cantos([(-.01, .225), (.50, .235), (.56, .345), (-.01, .375)], .03)); grelha_(cantos([(.055, .560), (.35, .590), (.40, .665), (.05, .650)], .015)); recorte('frente', circulo(.685, .305, .045, 16), 'junta', P_, FN); recorte('frente', circulo(.685, .305, .034, 16), 'farol_fundo', ('junta',), FN); recorte('frente', [(-.01, .10), (1, .10), (1, .19), (-.01, .19)], 'plastico', P_, FN, .02); recorte('tras', [(-.01, .10), (1, .10), (1, .24), (-.01, .24)], 'plastico', P_, TR, .02)
    farol(suave([(.43, .590), (.50, .560), (.66, .575), (.80, .625), (.885, .70), (.86, .770), (.76, .775), (.58, .715)], 3), [(.565, .630, .050), (.685, .670, .046)], circulo(.780, .715, .024, 14))
    recorte('tras', cantos([(-.01, .985), (.66, .985), (.545, 1.290), (.47, 1.315), (-.01, 1.325)], .04), 'borracha', P_, TR, .02); recorte('tras', cantos([(-.01, 1.008), (.628, 1.008), (.522, 1.272), (.45, 1.293), (-.01, 1.302)], .035), 'vidro', ('borracha',), TR, .02)
    costura([(-.01, .545), (.52, .55), (.62, .60), (.655, .74), (.675, .97)], 'tras', TR); farolim(suave([(.690, .740), (.80, .725), (.95, .74), (.95, 1.13), (.72, 1.16), (.685, 1.05), (.695, .90)], 3), (('luz_presenca', .70, .83), ('luz_marcha_atras', .83, .88), ('pisca', .88, .925), ('luz_travao', .925, 1.2)))
    farolim(suave([(-1.98, .76), (-2.4, .74), (-2.4, 1.16), (-2.02, 1.14), (-1.97, .95)], 3), (('luz_presenca', .70, .83), ('luz_marcha_atras', .83, .88), ('pisca', .88, .925), ('luz_travao', .925, 1.2)), 'lado', TR); recorte('tras', cantos([(-.01, .68), (.30, .68), (.32, .83), (-.01, .83)], .02), 'nicho', P_, TR); ESP = (.75, 1.000, .19, .080, 'pintura'); PUX = [(-.08, .855), (-.94, .880)]; CH = [[.46, 1, 0], [.75, -1, 0]]
if ID == 'transit':
    janela([(1.62, 1.235), (1.52, 1.340), (1.02, 1.800), (.88, 1.855), (.58, 1.860), (.56, 1.200), (1.30, 1.130), (1.58, 1.180)], .05); para_brisas(.935, 2.0, .815, .665, 1.665, 1.46)
    costura([(1.68, 1.20), (1.68, .90), (1.24, .84), (1.18, .60), (1.12, .42), (.9, .40), (.56, .40), (.52, .46), (.52, 1.2), (.52, 1.86), (.60, 1.92), (.95, 1.90)]); costura([(.44, 2.02), (.44, 1.2), (.44, .42), (-.70, .42), (-.72, 1.2), (-.72, 2.02), (.44, 2.02)]); linha('lado', [(-.74, 1.15), (-2.45, 1.15)], .016); recorte('lado', [(1.15, .52), (1.15, .64), (-1.18, .64), (-1.18, .52)], 'plastico', None)
    recorte('frente', [(-.01, .10), (1.1, .10), (1.1, .60), (-.01, .60)], 'plastico', P_, FN, .02); recorte('lado', [(2.00, .10), (2.00, .60), (2.8, .60), (2.8, .10)], 'plastico', P_, None, .02); recorte('tras', [(-.01, .10), (1.1, .10), (1.1, .56), (-.01, .56)], 'plastico', P_, TR, .02); recorte('lado', [(-2.00, .10), (-2.00, .56), (-2.8, .56), (-2.8, .10)], 'plastico', P_, None, .02)
    grelha_(cantos([(-.01, .28), (.55, .28), (.58, .44), (-.01, .44)], .03)); grelha_(cantos([(-.01, .700), (.46, .710), (.52, .880), (-.01, .900)], .03)); farol(suave([(.575, .72), (.66, .66), (.82, .67), (.935, .74), (.94, .95), (.87, 1.10), (.76, 1.07), (.63, .93)], 3), [(.700, .770, .072), (.800, .905, .060)], circulo(.835, 1.005, .030, 14))
    recorte('tras', cantos([(.07, 1.28), (.70, 1.28), (.66, 1.86), (.07, 1.88)], .05), 'borracha', P_, TR); recorte('tras', cantos([(.10, 1.31), (.67, 1.31), (.632, 1.83), (.10, 1.85)], .04), 'vidro', ('borracha',), TR); linha('tras', [(.004, .57), (.004, 2.12)], .010, filtro=TR); costura([(.775, .57), (.79, 1.2), (.765, 1.8), (.73, 2.06), (.64, 2.12), (-.01, 2.13)], 'tras', TR)
    Zt = (('luz_presenca', .88, 1.05), ('luz_marcha_atras', 1.05, 1.12), ('pisca', 1.12, 1.20), ('luz_travao', 1.20, 1.44)); farolim(cantos([(.825, .90), (1.1, .90), (1.1, 1.42), (.815, 1.42)], .03), Zt); farolim(cantos([(-2.50, .90), (-2.8, .90), (-2.8, 1.42), (-2.51, 1.42)], .03), Zt, 'lado', TR); ESP = (1.40, 1.32, .25, .17, 'plastico'); PUX = [(.64, 1.02), (.34, 1.02)]; CH = [[.52, 1, 0], [.70, -1, 0]]; JANTE = 'tampao'
montar(); une('pintura')
K.COR.update(esp_pintura=((.78, .78, .77), 0, .3), esp_plastico=((.03, .03, .032), 0, .55), azul_f=((.01, .04, .22), 0, .2), pintura=((.78, .78, .77), 0, .30), vidro=((.012, .014, .016), 0, .03), borracha=((.006, .006, .007), 0, .1), junta=((.004, .004, .004), 0, .9), plastico=((.030, .030, .032), 0, .55), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.3, .01, .01), 0, .1), luz_travao=((.4, .01, .01), 0, .1), luz_pisca_esq=((.8, .28, .03), 0, .1), luz_pisca_dir=((.8, .28, .03), 0, .1), luz_marcha_atras=((.55, .55, .57), .1, .1), cromado=((.6, .6, .62), .8, .2), jante=((.50, .51, .53), .7, .28), jante_escura=((.05, .05, .053), .5, .4), pneu=((.014, .014, .014), 0, .85), pneu_sulco=((.004, .004, .004), 0, .9), farol_fundo=((.50, .51, .53), .4, .18))
lisas('pintura', 'plastico', 'luz_presenca', 'luz_travao', 'luz_marcha_atras', 'farol_fundo', 'luz_medios', 'cromado'); lisas('vidro', desvio=-.003); relevo('borracha', -.001, 'borracha'); relevo('junta', -.006, 'junta'); piscas('pisca')
for n in ('grelha', 'nicho'):
    if n in Z: relevo(n, -.030 if n == 'grelha' else -.012, 'junta' if n == 'grelha' else 'pintura', 'plastico' if n == 'grelha' else None)
for z0, z1, x1 in dict(berlingo=[(.27, .38, .41), (.63, .70, .36)], qashqai=[(.33, .47, .48), (.685, .79, .34)], megane=[(.25, .35, .50)], transit=[(.31, .42, .55), (.73, .88, .46)])[ID]:
    for z in passos(z0, z1, max(2, round((z1 - z0) / .035))): barra(passos(-x1, x1, 20), z, .006, .03, 'plastico', -.012)
if ID == 'qashqai':      # grelha em V com a argola da marca
    for s in (-1, 1): K.tubo([(s * x, _acha(x, z, 1) + .002, z) for x, z in ((.06, .665), (.14, .70), (.21, .76), (.26, .815))], .014, 'cromado', 8)
    y = _acha(0, .735, 1); K.torno((0, y, .735), [(.006, .046), (-.010, .046), (-.012, .038), (.004, .034)], 'cromado', K.rot(0, 0, 180), 32, frente=True); K.caixa((0, y + .006, .735), (.12, .010, .018), 'cromado', .002)
if ID == 'berlingo':      # duas divisas
    for d in (0, .035): K.tubo([(x, _acha(abs(x), .655 + d - abs(x) * .7, 1) + .006, .665 + d - abs(x) * .7) for x in (-.055, 0, .055)], .007, 'cromado', 6)
if ID == 'megane':      # losango
    for s, z in ((1, .628), (-1, .90)): K.tubo([(x, _acha(0, z + h, s) + s * .006, z + h) for x, h in ((0, .052), (.030, 0), (0, -.052), (-.030, 0))], .008, 'cromado', 6, True)
if ID == 'transit':
    for s, z in ((1, .80), (-1, 1.16)): y = _acha(.0 if s > 0 else .3, z, s) + s * .004; x = 0 if s > 0 else -.3; K.torno((x, y, z), [(.010, .5), (-.004, .5), (-.006, .0005)], 'azul_f', Matrix.Diagonal((.16, 1, .065, 1)) @ K.rot(0, 0, 180 if s > 0 else 0), 32, frente=True)
barras = dict(qashqai=(.50, -1.35, .05), megane=(.50, -1.70, .02)).get(ID)
if barras:      # barras do tejadilho
    for s in (-1, 1): K.tubo([(s * (barras[0] + .03 * math.sin(math.pi * t)), barras[1] + (barras[2] - barras[1]) * t, _cima(barras[0] + .03 * math.sin(math.pi * t), barras[1] + (barras[2] - barras[1]) * t) + .030 * min(1, 8 * t, 8 * (1 - t)) + .004) for t in passos(0, 1, 16)], .012, 'plastico' if ID == 'megane' else 'cromado', 6)
for s in (-1, 1):
    espelho(s, *ESP[:4], 'esp_' + ESP[4], 'esp_plastico')
    for y, z in PUX: puxador(s, y, z, 'plastico' if ID in ('berlingo', 'transit') else 'pintura', .09)
y1 = c['vidro'][1]; escovas(((-.55, y1 - .06, .02, y1 + .01), (.06, y1 + .005, .56, y1 - .10)))
K.NOME = ID.upper(); L = c['comp']; ext = fechar(CH, (1.36, 2 * EIXO + .7))
vazio('roda'); J = R * (.66 if JANTE == 'liga' else .62); pneu(R, J, .100)
if JANTE == 'liga':
    n = 5 if ID == 'qashqai' else 7; K.torno((0, 0, 0), [(.044, .066), (.062, .062), (.070, .050), (.072, .030), (.070, .0005)], 'jante', R_, 40, frente=False); para_fora()
    for i in range(n): raio(i * 2 * math.pi / n, ((.040, .026, .066, 0), (.085, .022, .074, 0), (.140, .021, .080, 0), (J - .010, .030, .088, 0)))
    for i in range(5): a = (i + .5) * math.tau / 5; K.torno((.071, .034 * math.cos(a), .034 * math.sin(a)), [(0, .007), (.004, .006), (.004, .0005)], 'jante_escura', R_, 6, frente=False)
else:      # tampao de plastico com rasgos a volta
    K.torno((0, 0, 0), [(.090, J - .004), (.102, J * .90), (.098, J * .62), (.088, J * .45), (.092, J * .30), (.094, .0005)], 'jante', R_, 48, frente=False); para_fora()
    for i in range(9): a = i * math.tau / 9; d = Vector((0, math.cos(a), math.sin(a))); K.torno((.1015, d.y * J * .76, d.z * J * .76), [(0, .5), (.0015, .5), (.0015, .0005)], 'jante_escura', Matrix.Rotation(a, 4, 'X') @ Matrix.Diagonal((1, J * .20, J * .16, 1)) @ R_, 16, frente=False)
K.grupo('roda_malha', bpy.data.objects['roda'])
for o in list(bpy.data.objects):
    if o.name not in ('exterior', 'roda', 'roda_malha'): print('solto', o.name)
print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.ops.export_scene.gltf(filepath=sys.argv[2], export_format='GLB', export_yup=True)
