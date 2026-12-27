"""Exporta o jogo para Windows e faz o ZIP para jogar:  python tools/fazer_versao.py
A versao vem de config/version em jogo/project.godot. Precisa do Godot 4.8 (PATH ou variavel GODOT), dos modelos de exportacao 4.8 e do mapa em jogo/mapas/vila_maior/. Sai em dist/VilaMaior-X-Windows.zip."""
import hashlib, os, re, shutil, subprocess, sys, zipfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(RAIZ)
godot = os.environ.get('GODOT') or shutil.which('godot') or sys.exit('Falta o Godot 4.8: poe-no no PATH ou na variavel GODOT.')
if not os.path.exists('jogo/mapas/vila_maior/mapa.json'): sys.exit('Falta o mapa em jogo/mapas/vila_maior/. Ver docs/CONTINUAR.md.')
V = re.search(r'config/version="([^"]+)"', open('jogo/project.godot', encoding='utf-8').read()).group(1)
for f in ('LEIA-ME.txt', 'docs/TESTES_E_LIMITACOES.md'):
    if V not in ''.join(open(f, encoding='utf-8').readlines()[:3]): sys.exit(f'{f} nao fala da versao {V} nas primeiras linhas: atualiza-o.')
S = 'dist/VilaMaior'; shutil.rmtree(S, ignore_errors=True); os.makedirs(S + '/licencas')
subprocess.run([godot, '--headless', '--path', 'jogo', '--import'], check=True)
subprocess.run([godot, '--headless', '--path', 'jogo', '--export-release', 'Windows', os.path.abspath(S + '/VilaMaior.exe')], check=True)
for f in ('VilaMaior.exe', 'VilaMaior.pck'):
    if not os.path.exists(f'{S}/{f}'): sys.exit(f'A exportacao nao criou {f}: faltam os modelos de exportacao 4.8?')
if os.path.getsize(S + '/VilaMaior.pck') < 400e6: sys.exit('VilaMaior.pck pequeno de mais: o mapa ou as texturas nao entraram.')
def crlf(o, d): open(d, 'w', encoding='utf-8', newline='\r\n').write(open(o, encoding='utf-8').read())
crlf('LEIA-ME.txt', S + '/LEIA-ME.txt'); shutil.copy('docs/TESTES_E_LIMITACOES.md', S)
for f in ('docs/LICENCAS.md', 'docs/LICENCA_GODOT.txt', 'jogo/tipos/OFL-Barlow.txt'): shutil.copy(f, S + '/licencas')
for n, m in (('DirectX 12', 'd3d12'), ('Vulkan', 'vulkan')): open(f'{S}/Abrir com {n}.bat', 'w', newline='').write(f'@echo off\r\nstart "" "%~dp0VilaMaior.exe" --rendering-driver {m}\r\n')
fs = sorted(os.path.relpath(os.path.join(r, f), S).replace(os.sep, '/') for r, _, ff in os.walk(S) for f in ff)
def sha(f):
    h = hashlib.sha256()
    with open(f, 'rb') as x:
        for b in iter(lambda: x.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
with open(S + '/verificacao.sha256', 'w', newline='\n') as x: x.writelines(f'{sha(S + "/" + f)}  ./{f}\n' for f in fs)
Z = f'dist/VilaMaior-{V}-Windows.zip'
with zipfile.ZipFile(Z, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for f in fs + ['verificacao.sha256']: z.write(f'{S}/{f}', 'VilaMaior/' + f)
print('Feito:', Z, '%.0f MB' % (os.path.getsize(Z) / 1e6))
