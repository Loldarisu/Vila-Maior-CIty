"""Corre testes do jogo sem ecra e diz quais falharam. Precisa do Godot 4.8 (no PATH como `godot`, ou na variavel GODOT).
  python tools/testar.py                    os rapidos
  python tools/testar.py completo           todos menos as missoes, com o A 180
  python tools/testar.py "rota 60 3" fisica so estes
Opcoes: --carro N (indice em Garagem.CARROS), --paralelo N, --limite SEGUNDOS. Registos em dist/testes/.
JA ERA: falha antiga e conhecida, nao conta como nova.
Um teste conta como falhado se tiver FALHA ou SCRIPT ERROR, se sair com erro ou se nao chegar ao fim."""
import argparse, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAPIDOS = ['fisica', 'jogo', 'fluxo', 'garagem', 'ficha', 'ecras', 'guia', 'gravacao_antiga', 'esplanada', 'teclas', 'parque', 'rota 60 1']
COMPLETO = RAPIDOS + ['arranque', 'balanco', 'solta', 'viragem', 'resposta', 'tracao', 'nitro', 'terra', 'choques', 'visual', 'camara', 'canidio', 'jantes', 'pecas', 'locais', 'operacao', 'saltar', 'visitar 0 3 1', 'visitar 1 3 1', 'visitar 2 3 1', 'policia', 'portagens lista verde', 'portagens paga', 'portagens fura isento', 'portagens transito', 'semaforos', 'ilhas', 'transito 60',
    'pontes', 'tabuleiros', 'obstaculos', 'montagem', 'zonas', 'sitios 0', 'sitios 1', 'sitios 8', 'acessos 0', 'acessos 2', 'acessos 4', 'faixas 0 4', 'faixas 1 4', 'faixas 2 4', 'faixas 3 4', 'eventos', 'provas contra', 'provas circuito', 'provas elimina arranque', 'provas velocidade drift estaciona'] + ['rota 60 %d' % s for s in range(2, 9)]
CONHECIDAS = {}      # nome do teste: texto da falha antiga que se aceita. Ver Erros conhecidos em docs/CONTINUAR.md
COMPLETO += [*('emendas %d %d %d' % (n, s_, v) for n in (*range(6), 7) for s_ in range(2) for v in {5: (15, 35), 7: (25, 50)}.get(n, (25, 90))), 'porto', 'ribeirinha', 'ribeirinha moto', 'canedo', 'estadio', *('autoestradas %d 4' % k for k in range(4)), 'autoestrada_a_fundo']
TEMPO_REAL = {'pausa', 'som', 'radio'}      # sem --fixed-fps e sozinhos
sys.stdout.reconfigure(errors='replace')
COMPLETO += ['toques', 'cruzamentos 60', 'larvao', 'lombas', 'capota', 'condutor', 'fumo', 'gravacao_036']
RAPIDOS += ['turnos textos horarios civic', 'turnos antigo gravar']; COMPLETO += ['turnos textos horarios civic', 'turnos antigo gravar', 'turnos oficinas', 'turnos trabalhos telemovel', 'turnos variedade', 'turnos contas']
RAPIDOS += ['pessoas', 'frota', 'noite']; COMPLETO += ['pessoas', 'frota', 'noite']
RAPIDOS.append('volta'); RAPIDOS.append('mota modelo jogo'); COMPLETO += ['volta', 'mota modelo jogo', 'mota modelo pista jogo xf17', 'mota mundo xf17', 'mota achado', 'mota pista', 'mota mundo', 'ligacao', *('ligacao %d %d' % (k, v) for k in (0, 1) for v in (20, 70))]
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('testes', nargs='*'); p.add_argument('--carro', default='0'); p.add_argument('--paralelo', type=int, default=max(1, (os.cpu_count() or 2) // 2)); p.add_argument('--limite', type=int, default=1200); a = p.parse_args()
godot = os.environ.get('GODOT') or shutil.which('godot') or sys.exit('Falta o Godot 4.8: poe-no no PATH ou na variavel GODOT.')
if not os.path.exists(os.path.join(RAIZ, 'jogo/mapas/vila_maior/mapa.json')): sys.exit('Falta o mapa em jogo/mapas/vila_maior/. Ver docs/CONTINUAR.md.')
if not os.path.isdir(os.path.join(RAIZ, 'jogo/.godot/imported')): sys.exit('Corre primeiro: godot --headless --path jogo --import')
lista = [t for x in (a.testes or ['rapidos']) for t in {'rapidos': RAPIDOS, 'completo': COMPLETO + ['pausa', 'som', 'radio']}.get(x, [x])]
DIR = os.path.join(RAIZ, 'dist/testes'); os.makedirs(DIR, exist_ok=True)
def corre(t):
    nome, *op = t.split(); real = nome in TEMPO_REAL
    if nome == 'som' and not op: op = [os.path.join(DIR, 'som')]; os.makedirs(op[0], exist_ok=True)
    f = os.path.join(DIR, re.sub(r'\W+', '_', t) + '_c' + a.carro + '.log'); ini = time.time()
    cmd = [godot, '--headless', '--path', os.path.join(RAIZ, 'jogo'), *([] if real else ['--fixed-fps', '120']), '--', '--teste=' + nome, *op]
    with open(f, 'w', encoding='utf-8') as s:
        try: cod = subprocess.run(cmd, stdout=s, stderr=subprocess.STDOUT, timeout=a.limite, env={**os.environ, 'CARRO': a.carro}).returncode
        except subprocess.TimeoutExpired: cod = 'nao acabou em %d s' % a.limite
    r = open(f, encoding='utf-8', errors='replace').read(); mau = [l.strip()[:200] for l in r.splitlines() if 'FALHA' in l or 'SCRIPT ERROR' in l]
    bom = cod == 0 and not mau; velha = not bom and cod == 1 and len(mau) == 1 and CONHECIDAS.get(nome, '\0') in mau[0]
    print(('OK     ' if bom else 'JA ERA ' if velha else 'FALHOU '), t, '| %d verificacoes, %.0f s' % (r.count('  OK    '), time.time() - ini), '' if cod in (0, 1) else '| ' + str(cod), flush=True)
    for l in mau[:5]: print('         ', l, flush=True)
    return bom or velha
with ThreadPoolExecutor(a.paralelo) as ex: res = list(ex.map(corre, [t for t in lista if t.split()[0] not in TEMPO_REAL]))
res += [corre(t) for t in lista if t.split()[0] in TEMPO_REAL]
print('%d de %d sem falhas novas. Registos em dist/testes/' % (sum(res), len(res))); sys.exit(int(not all(res)))
