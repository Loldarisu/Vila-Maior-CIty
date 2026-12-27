"""Cor do piso dos campos de jogos da fonte de dados -> campos.json (chave: centro do campo)."""
from base import *
import cv2
M = fotos(); o = {}
for g, p in load('land_use'):
    if p.get('class') != 'pitch' or g.geom_type != 'Polygon' or not AREA.contains(g): continue
    x0, z0, x1, z1 = (int((v + HALF) * 4) for v in g.bounds); m = np.zeros((z1 - z0 + 1, x1 - x0 + 1), np.uint8); cv2.fillPoly(m, [((np.array(g.buffer(-1).exterior.coords) + HALF) * 4 - [x0, z0]).astype(np.int32)], 1) if not g.buffer(-1).is_empty else None
    S = np.asarray(M[z0:z1 + 1, x0:x1 + 1])[m > 0]
    if len(S): o[chave(g)] = [int(v) for v in np.median(S, 0)]
json.dump(o, open(MED + 'campos.json', 'w'), separators=(',', ':')); print(o)
