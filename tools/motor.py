"""Gera os sons de um so motor, sem gravacoes nem ffmpeg:  python tools/motor.py NOME [PASTA_SAIDA]
NOME e uma chave de MOTORES em build_sounds.py. Sem pasta, escreve em jogo/sons. Depois: linha em TIPOS (jogo/codigo/som.gd), "som" em dados.json e godot --import."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    nome = sys.argv[1]; sai = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, '..', 'jogo', 'sons')
    sys.argv = ['build_sounds.py', sai, '.', '.', '.']; sys.path.insert(0, AQUI); import build_sounds as b
    if nome not in b.MOTORES: sys.exit('Motores que existem: ' + ', '.join(b.MOTORES))
    b.motores([nome]); print('feito', nome, 'em', os.path.normpath(sai))
