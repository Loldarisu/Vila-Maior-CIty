"""Junta as partes feitas por `--teste=pessoas lojas N DE FICHEIRO` em jogo/pessoas/entradas.json:  python tools/juntar_entradas.py parte0.json parte1.json ..."""
import json, os, sys
d = {}; [d.update(json.load(open(f, encoding='utf-8'))) for f in sys.argv[1:]]
json.dump(dict(sorted(d.items())), open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'jogo/pessoas/entradas.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(len(d), 'entradas')
