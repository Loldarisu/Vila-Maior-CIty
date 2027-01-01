"""Quem serve nos outros dois cafes: a Graca, no Ritual (magra, gotica, toda de preto), e o Fernando Chivinha, no Docinho (camisa branca, avental, pera e bigode). Nomes e descricao do dono do projeto; as caras sao inventadas e nao imitam ninguem.
Usa as ferramentas de build_senhora.py.   python tools/build_empregados.py [graca|fernando]   escreve jogo/pessoas/NOME.glb      (depois: --import)
Metros, pes em y = 0, virados para -z. Cada peca e um no com a origem na articulacao; as medidas de cada um repetem-se em GENTE, em jogo/codigo/senhora.gd"""
import math, sys
from concurrent.futures import ProcessPoolExecutor
import build_senhora as S
from build_senhora import elip, osso, corta, malha, junta, bola, cano, toro
mist = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

# ---------------------------------------------------------------- Graca: cintura 1,02  pescoco 1,505  ancas 0,90
G_PELE, G_FACE, G_LABIO, G_SOMBRA = (.90, .79, .76), (.89, .755, .73), (.30, .03, .08), (.36, .25, .33)
PRETO, CARVAO, VINHO, ROXO, PRATA, CAB = (.045, .042, .052), (.085, .08, .095), (.27, .035, .085), (.20, .05, .24), (.74, .74, .78), (.032, .030, .042)
def g_saia(x, y, z):
    """saia comprida, justa na anca, com pregas que abrem para baixo e a bainha aos bicos"""
    t = min(1, max(0, (.95 - y) / .70)); a = math.atan2(z, x); anca = .060 * math.exp(-((y - .90) / .10) ** 2)
    r = .112 + anca + .165 * t ** .85 + (.004 + .014 * t) * math.sin(13 * a); bico = .235 + .035 * abs((a * 13 / math.tau * 2) % 2 - 1); d = (math.hypot(x, z / .84) - r) * .8; return max(d, y - 1.04, bico - y)
def graca(nome):
    if nome == 'saia':
        def t(p, n, c):
            y = p[1]; return ROXO if y < .315 else CARVAO if .315 < y < .345 or .50 < y < .512 else PRATA if .992 < y < 1.012 and abs(p[0]) < .024 and p[2] < 0 else CARVAO if .985 < y < 1.02 else c
        return malha([(g_saia, .01, PRETO)], (-.34, .21, -.30), (.34, 1.06, .30), .0105, t)
    if nome == 'tronco':
        c = lambda y: y - 1.02
        ps = [(elip((0, c(1.045), 0), (.116, .090, .088)), .02, PRETO), (elip((0, c(1.225), .002), (.134, .175, .094)), .06, PRETO), (elip((-.054, c(1.262), -.066), (.056, .054, .048)), .03, PRETO), (elip((.054, c(1.262), -.066), (.056, .054, .048)), .02, PRETO), (osso((-.136, c(1.392), .008), (.136, c(1.392), .008), .045), .055, PRETO), (elip((0, c(1.405), .018), (.085, .045, .050)), .04, PRETO), (osso((0, c(1.40), .006), (0, c(1.560), -.010), .046, .041), .022, G_PELE)]
        def t(p, n, cor):
            x, y, z = p; y += 1.02; a = abs(x)
            if 1.470 < y < 1.492 and a < .07: return PRETO      # gargantilha
            if y > 1.425 and a < .062: return G_PELE
            if z < 0 and y > 1.300 and a < .018 + (y - 1.300) * .62 and a < .085: return G_PELE      # decote
            if z < -.02 and y < 1.300:      # corpete: painel cor de vinho com atacadores cruzados e varas
                if a < .030: k = (y - 1.03) / .034; f = k - math.floor(k); return PRATA if abs(a - .026 * abs(2 * f - 1)) < .0042 else VINHO
                if abs(a - .038) < .004 or abs(a - .078) < .003: return CARVAO
            return CARVAO if abs(y - 1.303) < .006 and z < 0 and a < .12 else cor
        M = malha(ps, (-.20, -.08, -.14), (.20, .56, .12), .0058, t)
        junta(M, cano((0, c(1.398), -.056), (0, c(1.352), -.083), .0030, PRATA)); junta(M, cano((-.013, c(1.383), -.066), (.013, c(1.383), -.066), .0030, PRATA)); junta(M, bola((0, c(1.478), -.047), (.0070, .0090, .0050), VINHO)); return M      # cruz e pedra da gargantilha
    if nome == 'cabeca':
        ps = [(elip((0, .139, .004), (.073, .104, .090)), .01, G_PELE), (elip((-.036, .100, -.046), (.033, .030, .036)), .03, G_FACE), (elip((.036, .100, -.046), (.033, .030, .036)), .03, G_FACE), (elip((0, .047, -.050), (.030, .024, .034)), .035, G_PELE),
              (elip((-.030, .143, -.098), (.018, .012, .015)), -.012, None), (elip((.030, .143, -.098), (.018, .012, .015)), -.012, None), (osso((0, .146, -.084), (0, .114, -.103), .0070, .0092), .012, G_PELE), (elip((-.008, .109, -.094), (.006, .006, .008)), .006, G_PELE), (elip((.008, .109, -.094), (.006, .006, .008)), .006, G_PELE)]
        for s in (-1, 1): ps += [(osso((s * .017, .1520, -.0865), (s * .046, .1512, -.0735), .0062), .006, G_SOMBRA), (osso((s * .020, .1325, -.0855), (s * .043, .1335, -.0755), .0038), .006, G_PELE), (osso((s * .015, .1665, -.0875), (s * .032, .1705, -.0825), .0019), .003, CAB), (osso((s * .032, .1705, -.0825), (s * .047, .1675, -.0735), .0019), .003, CAB), (osso((s * .014, .1462, -.0925), (s * .030, .1502, -.0915), .0016), .002, CAB), (osso((s * .030, .1502, -.0915), (s * .046, .1462, -.0785), .0018), .002, CAB)]
        # cabelo liso e comprido: capacete com franja direita, madeixas ao lado da cara e a cortina das costas
        ps += [(corta(elip((0, .150, .014), (.0865, .110, .098)), (0, .176, -.060), (0, -.60, -.80)), .004, CAB), (corta(elip((0, .185, -.030), (.077, .062, .070)), (0, .1725, 0), (0, -1, 0)), .006, CAB), (elip((0, .030, .078), (.094, .200, .040)), .030, CAB), (elip((0, -.110, .100), (.086, .130, .026)), .030, CAB)]
        for s in (-1, 1): ps += [(elip((s * .078, .110, .012), (.018, .120, .046)), .030, CAB), (elip((s * .088, .000, .022), (.022, .130, .050)), .040, CAB), (elip((s * .094, -.110, .012), (.020, .120, .040)), .040, CAB), (elip((s * .080, .060, -.022), (.012, .120, .018)), .022, CAB), (elip((s * .092, -.080, -.018), (.013, .120, .017)), .026, CAB)]
        def t(p, n, c_):
            if c_ != CAB: return c_
            x, y, z = p; v = .8 + .7 * max(0, math.sin(math.atan2(x, z + .02) * 30 + 1.6 * math.sin(y * 9))) ** 4; return tuple(u * v for u in (ROXO if x > .060 and z < -.008 and y < .16 else CAB))      # uma madeixa roxa
        M = malha(ps, (-.135, -.27, -.135), (.135, .270, .145), .0040, t)
        for s in (-1, 1): [junta(M, o) for o in (cano((0, .0770, -.0905), (s * .011, .0785, -.0885), .0052, G_LABIO), cano((s * .011, .0782, -.0880), (s * .0190, .0790, -.0810), .0034, G_LABIO), bola((s * .011, .0782, -.0880), (.0037,) * 3, G_LABIO), bola((s * .0200, .0790, -.0805), (.0025,) * 3, G_LABIO), bola((s * .030, .1415, -.0775), (.0130, .0082, .0112), (.90, .89, .88)), bola((s * .0295, .1412, -.0868), (.0052, .0052, .0030), (.16, .28, .24)), bola((s * .0295, .1412, -.0890), (.0025, .0025, .0015), (.01, .01, .01)), cano((s * .042, .1470, -.0800), (s * .054, .1530, -.0680), .0019, CAB))]
        junta(M, bola((.0085, .1110, -.1015), (.0022,) * 3, PRATA)); return M      # brinco no nariz
    if nome == 'braco': return malha([(osso((0, 0, 0), (0, -.27, 0), .042, .034), .01, PRETO)], (-.06, -.32, -.06), (.06, .06, .06), .0066, lambda p, n, c: CARVAO if int((p[1] + 2) / .030) % 2 and math.sin(math.atan2(p[2], p[0]) * 6) > 0 else c)
    if nome == 'antebraco':      # manga de renda que abre no punho, mao palida, unhas pretas e um anel
        sino = lambda x, y, z: max(abs(math.hypot(x, z) - (.030 + .22 * max(0, -.13 - y))) - .0035, y + .13, -.222 - .008 * math.sin(math.atan2(z, x) * 9) - y)
        ps = [(osso((0, 0, 0), (0, -.17, 0), .034, .026), .01, PRETO), (sino, .004, PRETO), (osso((0, -.16, 0), (0, -.24, 0), .022, .020), .004, G_PELE), (elip((0, -.272, 0), (.031, .040, .0145)), .018, G_PELE)] + [(osso((x, -.298, 0), (x * 1.08, -.298 - L, .011), .0078, .0058), .007, G_PELE) for x, L in ((-.022, .048), (-.0075, .058), (.0075, .056), (.021, .043))] + [(osso((-.024, -.252, .004), (-.040, -.298, .018), .0090, .0068), .010, G_PELE)]
        pontas = [(x * 1.08, -.298 - L - .003, .009) for x, L in ((-.022, .048), (-.0075, .058), (.0075, .056), (.021, .043))] + [(-.040, -.300, .018)]
        return malha(ps, (-.075, -.375, -.075), (.075, .05, .075), .0046, lambda p, n, c: (PRETO if min(math.dist(p, q) for q in pontas) < .0090 else PRATA if abs(p[1] + .312) < .0032 and .002 < p[0] < .016 else c) if c == G_PELE else CARVAO if p[1] < -.205 else c)
    if nome == 'perna':      # collants e bota de plataforma, com fivelas; origem na anca
        ps = [(osso((0, -.30, .008), (0, -.50, .014), .052, .046), .01, CARVAO), (osso((0, -.50, .014), (0, -.790, .010), .053, .044), .012, PRETO), (osso((0, -.825, .012), (0, -.835, -.095), .038, .036), .03, PRETO), (corta(corta(elip((0, -.872, -.040), (.050, .060, .130)), (0, -.898, 0), (0, -1, 0)), (0, -.852, 0), (0, 1, 0)), .004, CARVAO)]
        return malha(ps, (-.075, -.915, -.19), (.075, -.23, .11), .0078, lambda p, n, c: CARVAO if p[1] < -.853 else PRATA if p[2] < .02 and min(abs(p[1] + q) for q in (.575, .650, .725)) < .0062 and abs(p[0]) < .026 else c)

# ---------------------------------------------------------------- Fernando Chivinha: cintura 1,00  pescoco 1,55  ancas 0,92
F_PELE, F_FACE, F_PELO, CAMISA, GOLA, AVENTAL, FITA, CALCA, SAPATO, PANO = (.79, .58, .46), (.82, .53, .43), (.13, .10, .085), (.88, .87, .84), (.95, .94, .92), (.40, .055, .065), (.90, .80, .62), (.10, .105, .125), (.035, .03, .03), (.90, .90, .88)
def fernando(nome):
    if nome == 'tronco':
        c = lambda y: y - 1.0
        ps = [(elip((0, c(1.105), -.026), (.184, .160, .148)), .02, CAMISA), (elip((0, c(1.000), 0), (.174, .100, .134)), .06, CAMISA), (elip((0, c(1.330), .004), (.190, .185, .120)), .08, CAMISA), (osso((-.158, c(1.458), .010), (.158, c(1.458), .010), .063), .07, CAMISA), (osso((0, c(1.500), .006), (0, c(1.530), .002), .068, .064), .012, GOLA), (osso((0, c(1.48), .008), (0, c(1.585), -.010), .060, .056), .006, F_PELE)]
        ps += [(elip((-.135 - .012 * math.sin(w) ** 2, c(1.452) + .078 * math.cos(w), .008 + .082 * math.sin(w)), (.036, .016, .040)), .030, PANO) for w in (-1.2, -.6, 0., .6, 1.2)] + [(elip((-.136, c(1.43 - q * .05), -.086 - q * .010), (.036, .044, .010)), .030, PANO) for q in range(4)]      # pano da loica no ombro
        def t(p, n, cor):
            x, y, z = p; y += 1.0; a = abs(x)
            if cor == PANO: return mist(PANO, (.55, .10, .12), .8) if .006 < (y - 1.24) % .05 < .014 and y < 1.44 and z < -.05 else PANO
            if z < -.02 and y > 1.44 and a < (y - 1.44) * .42: return F_PELE
            if cor == F_PELE or y > 1.545: return F_PELE
            if z < 0 and y < 1.345 and a < .128: return FITA if y > 1.332 or a > .119 else FITA if abs(y - 1.155) < .004 and a < .075 else AVENTAL      # peitilho e bolso
            if y > 1.33 and abs(a - .100 + .05 * max(0, y - 1.42) / .08) < .010 and z < .06: return AVENTAL      # alcas
            if y < 1.045 and y > 1.018: return AVENTAL
            return CAMISA
        return malha(ps, (-.26, -.12, -.21), (.26, .62, .17), .0060, t)
    if nome == 'saia':      # anca das calcas e a frente do avental, ate ao joelho; origem no chao
        pano = lambda x, y, z: max(abs(math.hypot(x, z + .02) - (.168 + .030 * max(0, 1.0 - y) / .5 + .004 * math.sin(math.atan2(z, x) * 16) * min(1, max(0, (1 - y) / .3)))) - .0105, z + .035, y - 1.0, .54 - y)
        return malha([(elip((0, .935, .004), (.172, .118, .138)), .02, CALCA), (pano, .004, AVENTAL)], (-.24, .52, -.24), (.24, 1.06, .17), .0085, lambda p, n, c: FITA if c == AVENTAL and p[1] < .555 else AVENTAL if p[1] > .985 else c)
    if nome == 'cabeca':
        ps = [(elip((0, .137, .005), (.077, .106, .094)), .01, F_PELE), (elip((-.035, .090, -.040), (.040, .038, .042)), .03, F_FACE), (elip((.035, .090, -.040), (.040, .038, .042)), .03, F_FACE), (elip((0, .048, -.056), (.036, .026, .032)), .03, F_PELE), (elip((-.032, .143, -.101), (.019, .012, .016)), -.012, None), (elip((.032, .143, -.101), (.019, .012, .016)), -.012, None), (osso((0, .145, -.086), (0, .113, -.110), .0088, .0135), .012, F_PELE), (elip((-.012, .107, -.099), (.0085, .0075, .0095)), .006, F_FACE), (elip((.012, .107, -.099), (.0085, .0075, .0095)), .006, F_FACE)]
        for s in (-1, 1): ps += [(osso((s * .017, .1505, -.0890), (s * .047, .1480, -.0770), .0062), .006, F_PELE), (osso((s * .020, .1320, -.0885), (s * .044, .1315, -.0790), .0046), .006, F_PELE), (elip((s * .080, .128, .008), (.011, .027, .017)), .006, F_FACE), (osso((s * .004, .0925, -.1010), (s * .030, .0850, -.0905), .0068, .0036), .004, F_PELO), (osso((s * .030, .0850, -.0905), (s * .027, .0560, -.0860), .0036, .0050), .004, F_PELO), (osso((s * .014, .1660, -.0920), (s * .048, .1660, -.0790), .0050), .003, F_PELO)]
        ps += [(osso((0, .0580, -.0870), (0, .0300, -.0930), .0150, .0085), .008, F_PELO), (osso((0, .0300, -.0930), (0, .0120, -.0930), .0085, .0035), .006, F_PELO)]      # a pera em bico
        ps += [(corta(elip((0, .148, .016), (.0850, .106, .094)), (0, .188, -.052), (0, -.22, -.97)), .003, F_PELO), (elip((0, .226, -.022), (.060, .026, .064)), .018, F_PELO)]      # cabelo curto, penteado para tras
        M = malha(ps, (-.10, -.012, -.135), (.10, .265, .125), .0042, lambda p, n, c: tuple(u * (.85 + .5 * max(0, math.sin(p[0] * 260)) ** 2) for u in c) if c == F_PELO and p[1] > .17 else mist(F_PELO, (.55, .53, .50), .55) if c == F_PELO and p[1] > .10 and abs(p[0]) > .068 else c)      # grisalho nas patilhas
        for s in (-1, 1): [junta(M, o) for o in (cano((0, .0745, -.0955), (s * .018, .0775, -.0885), .0032, (.66, .34, .30)), bola((s * .032, .1405, -.0800), (.0130, .0085, .0115), (.87, .85, .81)), bola((s * .031, .1402, -.0893), (.0050, .0050, .0032), (.19, .12, .07)), bola((s * .031, .1402, -.0915), (.0024, .0024, .0016), (.02, .02, .02)))]
        return M
    if nome == 'braco': return malha([(osso((0, 0, 0), (0, -.285, 0), .061, .050), .01, CAMISA)], (-.09, -.35, -.09), (.09, .09, .09), .0080)
    if nome == 'antebraco': return malha([(osso((0, .01, 0), (0, -.055, 0), .052, .051), .01, CAMISA), (osso((0, -.05, 0), (0, -.225, 0), .041, .029), .004, F_PELE), (elip((0, -.262, 0), (.042, .047, .020)), .02, F_PELE), *[(osso((x, -.292, 0), (x * 1.05, -.292 - L, .010), .0102, .0085), .008, F_PELE) for x, L in ((-.030, .046), (-.010, .056), (.010, .053), (.029, .040))], (osso((-.032, -.245, .004), (-.052, -.292, .020), .0120, .0098), .012, F_PELE)], (-.08, -.38, -.07), (.08, .07, .07), .0056, lambda p, n, c: GOLA if c == CAMISA and p[1] < -.030 else c)
    if nome == 'coxa': return malha([(osso((0, 0, 0), (0, -.42, 0), .084, .062), .01, CALCA)], (-.10, -.50, -.10), (.10, .10, .10), .010)
    if nome == 'canela': return malha([(osso((0, 0, 0), (0, -.405, .006), .062, .052), .01, CALCA), (elip((0, -.452, -.048), (.046, .040, .125)), .012, SAPATO), (elip((0, -.440, .040), (.041, .048, .050)), .012, SAPATO)], (-.09, -.52, -.20), (.09, .08, .12), .0080, lambda p, n, c: SAPATO if p[1] < -.432 else CALCA)
GENTE = {'graca': (graca, ['saia', 'tronco', 'cabeca', 'braco', 'antebraco', 'perna']), 'fernando': (fernando, ['saia', 'tronco', 'cabeca', 'braco', 'antebraco', 'coxa', 'canela'])}
def _faz(q): return GENTE[q[0]][0](q[1])
if __name__ == '__main__':
    quem = sys.argv[1:] or list(GENTE); T = [(g, k) for g in quem for k in GENTE[g][1]]
    with ProcessPoolExecutor(4) as ex: R = dict(zip(T, ex.map(_faz, T)))
    for g in quem: print(g); S.SAI = S.SAI.with_name(g + '.glb'); S.escreve([(k, R[g, k]) for k in GENTE[g][1]])
