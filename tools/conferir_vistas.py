"""Confere dados/medidas/vistas.json antes de gerar o mapa (15 minutos):  python tools/conferir_vistas.py
Diz que linhas tem uma cor, um material ou um tipo de muro que tools/vistas.py nao conhece. Nao altera nada."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.argv = ['x', R + '/mapas/vila_maior.json']; sys.path.insert(0, R + '/tools'); import vistas as v
d = json.load(open(R + '/dados/medidas/vistas.json', encoding='utf-8')); mau = []; num = lambda n: isinstance(n, (int, float))
for c in d['casas']:
    q = c[2]
    if not (num(c[0]) and num(c[1])) or any(k in q and q[k] not in t for k, t in (('cor', v.CORES), ('mat', v.MAT), ('ferro', v.FERRO))) or ('varanda' in q and not (len(q['varanda']) == 2 and all(isinstance(n, int) for n in q['varanda']))): mau.append(c)
for m in d['muros']:
    q = m[2]
    if q['tipo'] not in ('muro', 'reboco', 'pedra', 'nada', 'portao') or q.get('cor', 'cimento') not in v.RGB or q.get('ferro', 'preto') not in v.FERRO or not num(q.get('h', 1)) or not num(q.get('ht', 1)): mau.append(m)
for m in mau: print('MAU', json.dumps(m, ensure_ascii=False))
print(len(d['casas']), 'casas,', len(d['muros']), 'muros,', len(mau), 'linhas com erro'); sys.exit(int(bool(mau)))
