#!/usr/bin/env python3
"""Desenha a decoracao de rali do Lancia (rali_lancia.jpg), sem marcas reais. Uso: pintura_lancia.py saida.jpg
Atlas de 2048 x 3072 a 495 pixeis por metro, com as zonas descritas em pecas_carro.pintura_rali."""
import sys
from PIL import Image, ImageDraw, ImageFont
import letras
Q = 495; W, H = 2048, 3072; BR = (236, 236, 232); VD = (0, 84, 48); VM = (196, 22, 28); AM = (246, 190, 20); PR = (18, 18, 20)
im = Image.new('RGB', (W, H), BR); d = ImageDraw.Draw(im); F = lambda t: ImageFont.truetype(letras.F('LiberationSans-BoldItalic') if t > 0 else letras.F('LiberationSans-Bold'), abs(t))
def texto(x, y, t, tam, cor): d.text((x, y), t, font=F(tam), fill=cor, anchor='mm')
def lado(base, s):      # s = 1: lado direito, com a frente do carro para a direita da imagem
    X = lambda y: 1024 + s * y * Q; Y = lambda z: base - z * Q
    def faixa(z0, z1, a, cor):      # sobe da frente para tras, com a quina atras da porta
        d.polygon([(X(2.06), Y(z0 - .02)), (X(.55), Y(z0)), (X(-.55), Y(z0 + a)), (X(-2.06), Y(z0 + a + .06)), (X(-2.06), Y(z1 + a + .06)), (X(-.55), Y(z1 + a)), (X(.55), Y(z1)), (X(2.06), Y(z1 - .02))], fill=cor)
    faixa(.16, .42, .14, VD); faixa(.44, .485, .16, AM); faixa(.505, .58, .18, VM)
    x, y = X(.25), Y(.66); d.rounded_rectangle((x - 118, y - 118, x + 118, y + 118), 16, fill=(250, 250, 250), outline=PR, width=9); texto(x, y + 22, '7', -178, PR); texto(x, y - 92, 'RALI', -30, VM)
    texto(X(-.42), Y(.455), 'VILA MAIOR', 62, BR)
lado(722, 1); lado(1445, -1)
cy = 1895; X = lambda y: 1024 + y * Q      # topo: capo, tejadilho e asa
for a, b, c in ((-.30, -.06, VD), (-.045, -.005, AM), (.01, .08, VM)):
    d.polygon([(X(2.06), cy + a * Q), (X(.80), cy + (a - .12) * Q), (X(.80), cy + (b - .12) * Q), (X(2.06), cy + b * Q)], fill=c); d.rectangle((X(-1.30), cy + (a - .12) * Q, X(.45), cy + (b - .12) * Q), fill=c)
def rodado(t, tam, cor, x, y, ang):
    a = Image.new('L', (900, 200)); ImageDraw.Draw(a).text((450, 100), t, font=F(tam), fill=255, anchor='mm'); a = a.rotate(ang, expand=True); im.paste(cor, (int(x - a.width / 2), int(y - a.height / 2)), a)
rodado('7', -190, PR, X(-.35), cy + .30 * Q, 90); rodado('VILA MAIOR', 70, VD, X(-1.42), cy, 90)
for cx in (470, 1410): d.rectangle((cx - 455, 3060 - .42 * Q, cx + 455, 3060), fill=VD); d.rectangle((cx - 455, 3060 - .47 * Q, cx + 455, 3060 - .44 * Q), fill=AM)
texto(1410, 3060 - 1.36 * Q, 'VILA MAIOR', 62, VD); im.save(sys.argv[1], quality=90)
