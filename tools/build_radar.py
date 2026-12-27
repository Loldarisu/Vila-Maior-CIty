"""Desenha jogo/texturas/radar.png: painel de aviso de radar (esquerda) e limite de 50 (direita). Desenho proprio.  python tools/build_radar.py"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
import letras
S = 4; F = letras.F('LiberationSans-Bold'); AZUL, BRANCO, VERMELHO, PRETO = (14, 62, 140, 255), (240, 240, 236, 255), (184, 16, 24, 255), (14, 14, 14, 255)
im = Image.new('RGBA', (512 * S, 256 * S), (128, 128, 128, 0)); d = ImageDraw.Draw(im)
q = lambda *p: [c * S for c in p]
def tx(x, y, t, s, c): d.text((x * S, y * S), t, font=ImageFont.truetype(F, s * S), fill=c, anchor='mm')
d.rounded_rectangle(q(3, 3, 253, 253), 18 * S, fill=BRANCO); d.rounded_rectangle(q(11, 11, 245, 245), 12 * S, fill=AZUL)
d.rounded_rectangle(q(46, 62, 176, 142), 10 * S, fill=BRANCO); d.rectangle(q(66, 46, 112, 66), fill=BRANCO)      # maquina
d.ellipse(q(82, 72, 142, 132), fill=AZUL); d.ellipse(q(94, 84, 130, 120), fill=BRANCO)
for r in (22, 38, 54): d.arc(q(170 - r, 102 - r, 170 + r, 102 + r), -38, 38, fill=BRANCO, width=8 * S)
tx(128, 196, 'RADAR', 58, BRANCO)
d.ellipse(q(259, 3, 509, 253), fill=VERMELHO); d.ellipse(q(286, 30, 482, 226), fill=BRANCO); tx(384, 130, '50', 112, PRETO)
im.resize((512, 256), Image.LANCZOS).save(pathlib.Path(__file__).resolve().parent.parent / 'jogo/texturas/radar.png')
