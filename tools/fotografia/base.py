"""Base comum dos guioes de fotografia: localidade, ruas originais, moradas e o mosaico das ortofotos (memoria partilhada entre processos).
Uso: LOCAL=mapas/vila_maior.json TRAB=/pasta/de/trabalho python GUIAO.py"""
import os, sys, json
import numpy as np, shapely
from PIL import Image
FERR = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(os.path.dirname(FERR)); TRAB = os.environ.get('TRAB', '/tmp/fotografia'); LOCAL = os.path.join(PROJ, os.environ.get('LOCAL', 'mapas/vila_maior.json'))
_src = open(PROJ + '/tools/build_map.py', encoding='utf-8').read(); _ini, _resto = _src.split('# ---------------------------------------------------------------- relevo base')
_estr = _resto.split('# ---------------------------------------------------------------- estradas')[1].split("if CFG.get('larguras_estimadas'")[0]
_argv = sys.argv; sys.argv = ['x', LOCAL]; sys.path.insert(0, PROJ + '/tools'); exec(_ini.replace('os.path.abspath(__file__)', repr(PROJ + '/tools/build_map.py')) + '\nimport collections as C'); sys.argv = _argv
MED = os.path.join(os.path.dirname(LOCAL), CFG.get('medidas', '../dados/medidas')) + '/'; PX = 4 * SIZE       # 25 cm por ponto
def ruas():
    g = globals(); exec(_estr, g); return g['roads']
def moradas(): return np.array(sorted({(round(g.x, 1), round(g.y, 1)) for g, _ in load('address') if g.geom_type == 'Point' and AREA.contains(g)})).reshape(-1, 2)
def _mosaico(pasta, camada, lado):
    """Descarrega o que faltar (quadrados de 512 m com lado x lado pontos) e devolve o mosaico RGB como memmap."""
    import urllib.request, time; from concurrent.futures import ThreadPoolExecutor
    n = SIZE // 512; os.makedirs(f'{TRAB}/{pasta}', exist_ok=True); nome = lambda i, j: f'{TRAB}/{pasta}/m_{i - (HALF - 2048) // 512}_{j - (HALF - 2048) // 512}.jpg'; J = [(i, j) for i in range(n) for j in range(n)]; p = f'{TRAB}/mosaico_{SIZE}{camada[-4:] if lado != 2048 else ""}.u8'
    if os.path.exists(p): return np.load(p, mmap_mode='r')
    def baixa(q):
        i, j = q; o = nome(i, j); x, z = i * 512 - HALF, j * 512 - HALF
        if os.path.exists(o): return
        u = f'https://cartografia.dgterritorio.gov.pt/wms/ortos2021?service=WMS&version=1.1.1&request=GetMap&layers={camada}&styles=&srs=EPSG:3763&bbox={E0 + x},{N0 - z - 512},{E0 + x + 512},{N0 - z}&width={lado}&height={lado}&format=image/jpeg'
        for k in range(4):
            b = urllib.request.urlopen(u, timeout=60).read()
            if b[:2] == b'\xff\xd8': open(o, 'wb').write(b); return
            time.sleep(2 ** k)
        raise RuntimeError(b[:200])
    with ThreadPoolExecutor(4) as e: list(e.map(baixa, J))
    M = np.lib.format.open_memmap(p + '.tmp', 'w+', np.uint8, (n * lado, n * lado, 3))
    for i, j in J: M[j * lado:(j + 1) * lado, i * lado:(i + 1) * lado] = np.asarray(Image.open(nome(i, j)).convert('RGB'))
    M.flush(); del M; os.rename(p + '.tmp', p); return np.load(p, mmap_mode='r')
def fotos(): return _mosaico('orto', 'Ortos2021-RGB', 2048)            # cores, 25 cm por ponto
def infra(): return _mosaico('orto/irg', 'Ortos2021-IRG', 1024)       # infravermelho, vermelho e verde, 50 cm por ponto
def pol(g): return [g] if g.geom_type == 'Polygon' else [q for h in getattr(g, 'geoms', []) for q in pol(h)]
chave = lambda q: '%.0f|%.0f' % (q.centroid.x, q.centroid.y)
def edificios():
    """Edificios da fonte ja corrigidos pelo desvio medido, como no build_map.py."""
    d = json.load(open(MED + 'desvios.json')); return [(shapely.affinity.translate(shapely.Polygon(q.exterior), *d.get(chave(q), (0, 0))), chave(q)) for g, p in load('building') for q in pol(g) if q.area >= 9 and AREA.contains(q.centroid)]
