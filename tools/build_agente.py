"""O agente da operacao stop: camisa da farda, bone, oculos escuros, bigode... e cuecas as bolinhas, porque se esqueceu das calcas. Inventado, nao imita ninguem.
Usa as ferramentas de build_senhora.py.   python tools/build_agente.py  escreve jogo/pessoas/agente.glb      (depois: --import)
Metros, pes em y = 0, virado para -z. Cada peca e um no com a origem na articulacao: ver jogo/codigo/agente.gd"""
import math
from concurrent.futures import ProcessPoolExecutor
import build_senhora as S
from build_senhora import elip, osso, corta, malha, junta, bola, cano
PELE, FACE, PELO = (.78, .57, .45), (.80, .52, .42), (.10, .07, .05)
CAMISA, ESCURO, GRAVATA, CUECA, BOLA, OURO, SAPATO = (.30, .40, .50), (.055, .075, .12), (.03, .035, .05), (.90, .89, .86), (.72, .07, .09), (.85, .62, .16), (.025, .025, .03)

def pintas(p):
    """bolinhas desencontradas a volta do corpo"""
    x, y, z = p; r = math.hypot(x, z) + 1e-6; q = math.atan2(z, x) * .17; l = round(y / .046); u = q / .052 + (l % 2) * .5; return BOLA if math.hypot((u - round(u)) * .052, y - l * .046) < .0125 else CUECA
def peca(nome):
    if nome == 'tronco':      # origem na cintura, y = 1.00
        c = lambda y: y - 1.0
        ps = [(elip((0, c(1.115), -.030), (.186, .165, .152)), .02, CAMISA), (elip((0, c(1.010), 0), (.180, .110, .138)), .06, CAMISA), (elip((0, c(1.335), .004), (.196, .190, .124)), .08, CAMISA), (osso((-.160, c(1.462), .010), (.160, c(1.462), .010), .066), .07, CAMISA), (osso((0, c(1.48), .008), (0, c(1.585), -.010), .062, .058), .02, PELE)]
        def t(p, n, cor):
            x, y, z = p; y += 1.0; a = abs(x)
            if cor == PELE and y > 1.522 + .10 * (z > 0) * 0: return PELE
            if z < 0 and a < .010 + .020 * min(1, max(0, (1.49 - y) / .30)) and 1.09 < y < 1.50: return GRAVATA
            if z < 0 and .055 < a < .125 and abs(y - 1.372) < .006: return ESCURO      # bolsos
            if y > 1.475 and .100 < a < .185 and abs(z - .008) < .028: return ESCURO      # passadeiras dos ombros
            return CAMISA
        return malha(ps, (-.26, -.12, -.21), (.26, .62, .17), .0075, t)
    if nome == 'cuecas':      # origem na cintura
        c = lambda y: y - 1.0
        ps = [(elip((0, c(.925), .006), (.176, .115, .140)), .02, CUECA), (corta(osso((-.088, c(.90), .004), (-.098, c(.64), .004), .094, .104), (0, c(.688), 0), (0, -1, 0)), .035, CUECA), (corta(osso((.088, c(.90), .004), (.098, c(.64), .004), .094, .104), (0, c(.688), 0), (0, -1, 0)), .035, CUECA)]
        return malha(ps, (-.24, -.34, -.18), (.24, .07, .19), .0062, lambda p, n, cor: ESCURO if p[1] > -.030 else CUECA if p[1] < -.300 else pintas(p))
    if nome == 'cabeca':      # origem na base do pescoco, y = 1.55
        ps = [(elip((0, .137, .005), (.077, .106, .094)), .01, PELE), (elip((-.034, .082, -.036), (.040, .040, .044)), .03, FACE), (elip((.034, .082, -.036), (.040, .040, .044)), .03, FACE), (elip((0, .048, -.056), (.036, .026, .032)), .03, PELE), (osso((0, .143, -.088), (0, .112, -.114), .0095, .0150), .012, PELE), (elip((-.013, .106, -.101), (.009, .008, .010)), .006, FACE), (elip((.013, .106, -.101), (.009, .008, .010)), .006, FACE)]
        for s in (-1, 1): ps += [(elip((s * .080, .128, .008), (.011, .027, .017)), .006, FACE), (osso((s * .006, .0905, -.1030), (s * .036, .0800, -.0900), .0098, .0050), .004, PELO), (osso((s * .014, .1660, -.0920), (s * .048, .1650, -.0790), .0052), .003, PELO)]
        ps += [(corta(elip((0, .140, .018), (.0845, .104, .092)), (0, .165, -.030), (0, .25, -.97)), .003, PELO), (elip((0, .183, .004), (.0905, .030, .103)), .006, ESCURO), (elip((0, .216, .010), (.112, .034, .122)), .014, ESCURO), (elip((0, .170, -.108), (.066, .0065, .046)), .006, SAPATO)]
        M = malha(ps, (-.13, -.012, -.165), (.13, .262, .145), .0044, lambda p, n, cor: OURO if cor == ESCURO and abs(p[1] - .186) < .0035 else cor)
        for s in (-1, 1): [junta(M, o) for o in (bola((s * .031, .1395, -.0975), (.0265, .0195, .0085), (.02, .02, .025)), cano((s * .054, .144, -.092), (s * .084, .146, -.010), .0016, OURO), cano((0, .0745, -.0975), (s * .017, .0760, -.0900), .0030, (.62, .32, .28)))]
        junta(M, cano((-.012, .146, -.104), (.012, .146, -.104), .0018, OURO)); junta(M, bola((0, .214, -.110), (.015, .018, .006), OURO)); return M
    if nome == 'braco': return malha([(osso((0, 0, 0), (0, -.15, 0), .064, .066), .01, CAMISA), (osso((0, -.13, 0), (0, -.285, 0), .049, .043), .004, PELE)], (-.09, -.36, -.09), (.09, .09, .09), .0075, lambda p, n, cor: ESCURO if cor == CAMISA and p[1] < -.196 else cor)
    dedos = lambda xs: [(osso((x, -.292, 0), (x * 1.05, -.292 - L, .010), .0105, .0088), .008, PELE) for x, L in xs]
    if nome == 'antebraco': return malha([(osso((0, 0, 0), (0, -.225, 0), .044, .030), .01, PELE), (elip((0, -.262, 0), (.043, .048, .021)), .02, PELE), *dedos(((-.030, .046), (-.010, .056), (.010, .053), (.029, .040))), (osso((-.032, -.245, .004), (-.052, -.292, .020), .0122, .0100), .012, PELE)], (-.08, -.38, -.07), (.08, .06, .07), .0056)
    if nome == 'dedo':      # antebraco com o punho fechado e o dedo do meio esticado; as costas da mao olham para -z
        ps = [(osso((0, 0, 0), (0, -.225, 0), .044, .030), .01, PELE), (elip((0, -.268, .002), (.043, .044, .026)), .02, PELE), (osso((-.006, -.300, -.004), (-.006, -.345, -.002), .0115, .0108), .006, PELE), (osso((-.006, -.345, -.002), (-.006, -.392, 0), .0108, .0088), .002, PELE), (osso((-.044, -.262, .020), (.012, -.284, .038), .0125, .0105), .008, PELE)]
        for x in (-.029, .015, .033): ps += [(osso((x, -.300, -.004), (x, -.318, .014), .0112, .0108), .005, PELE), (osso((x, -.318, .014), (x, -.290, .030), .0108, .0095), .003, PELE)]
        return malha(ps, (-.08, -.41, -.07), (.08, .06, .08), .0050)
    if nome == 'coxa': return malha([(osso((0, 0, 0), (0, -.42, 0), .080, .055), .01, PELE)], (-.10, -.50, -.10), (.10, .10, .10), .010)
    if nome == 'canela':      # do joelho ao chao: meia preta puxada para cima e sapato engraxado
        ps = [(osso((0, 0, 0), (0, -.13, .012), .054, .056), .01, PELE), (osso((0, -.13, .012), (0, -.40, .006), .056, .036), .03, PELE), (elip((0, -.452, -.048), (.046, .040, .125)), .012, SAPATO), (elip((0, -.440, .040), (.041, .048, .050)), .02, SAPATO)]
        return malha(ps, (-.09, -.52, -.20), (.09, .08, .12), .0078, lambda p, n, cor: SAPATO if p[1] < -.415 or cor == SAPATO else ESCURO if p[1] < -.150 else CUECA if p[1] < -.140 else cor)
if __name__ == '__main__':
    PS = ['tronco', 'cuecas', 'cabeca', 'braco', 'antebraco', 'dedo', 'coxa', 'canela']; S.SAI = S.SAI.with_name('agente.glb')
    with ProcessPoolExecutor(4) as ex: S.escreve(list(zip(PS, ex.map(peca, PS))))
