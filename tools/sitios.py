"""Lista de sitios para o teletransporte de teste ('Sitios para visitar' no mapa do jogo), pela ordem em que o dono do projeto os pediu. So moradas e nomes de estabelecimentos.
Cada ponto e passado para a estrada mais perto. Escreve mapas/<mapa>/sitios.json. Chamado no fim de build_map.py."""
import json, os
import numpy as np
from shapely.geometry import Point
from referencias import X
LISTA = (('Talho da Rua do Padrão', -1749, 92), ('Parque da igreja', -1720, 30), ('Alameda Central', -1547, 23), ('Centro social', -1503, -3), ('Pré da Rua do Parque Desportivo', -1364, -57), ('Café Palheira', -879, -1360), ('Café Papillon', -1608, -107), ('Café Dias', -1703, 322), ('Rua da Zona Industrial', -825, -155), ('Esplanada Bar 75 e cruzamento', -905, 565), ('Escola de Vila Maior', -1589, 256),
    ('Quinta da Rua da Quintã', -2030, 262), ('Casa André e seguros', -1684, 200), ('Mercado Inês Reis', -1956, 425), ('Capelas de Vila Maior', -1951, -489), ('Rua da Retorta', -2104, -1289), ('Campo de futebol, parque e lago', -1435, -135), ('Rua de Cedofeita 411', -1378, -640), ('Capela de Santa Luzia', -502, -1305), ('Rua da Corredoura 93', -1838, -1424), ('Rua de Gassamar 651', -2184, -362),
    ('Jardim Bar, Canedo', 221, 88), ('Rua Principal de Canedo', -120, 315), ('Piscina e escolas de Canedo', 15, -385), ('BP de Gião', -1239, 1225), ('Inha, zona ribeirinha', 2990, -1650), ('Entrada da estrada nova (Rua de Valcova)', 2269, -1552), ('Praça da igreja de Lobão', -1946, 2632), ('Prédios de Lobão', -2205, 2755), ('Reta de Gião', -620, 1120),
    ('Oficina, Rua do Larvão', -1003, 302), ('Oficina, Rua do Serrão', -2036, -276), ('Oficina, Rua Alto da Fonte', 1261, -388), ('Oficina, Rua de Fornos', -1400, 3440), ('Stand, Rua da Boavista', -895, 552), ('Stand, Rua Principal de Canedo', 54, 289))
def escreve(m, snap, at):
    L = []
    for n, x, z in LISTA:
        s = snap(Point(X((x, z))[0]), 70)
        if s is None: continue
        p = at(s[1], min(max(s[2], 1), s[1].L - 1))
        L.append(dict(n=n, x=round(float(p[0]), 1), z=round(float(p[1]), 1)))
    json.dump(L, open(os.path.join(m.OUT, 'sitios.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0); return L
