"""Sons da pausa no Jardim Bar: passos, chavena, fino, goles, isqueiro e fumo. Tudo sintetizado, so com a biblioteca normal do Python.
  python tools/build_cafe.py        escreve jogo/sons/cafe_*.wav"""
import math, random, struct, wave
from pathlib import Path
SR = 44100; SAI = Path(__file__).resolve().parent.parent / 'jogo/sons'

def gravar(nome, x, pico):
    m = max(map(abs, x)); fim = min(400, len(x)); x = [v * pico / m * min(1, (len(x) - i) / fim) for i, v in enumerate(x)]
    with wave.open(str(SAI / f'{nome}.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b''.join(struct.pack('<h', round(v * 32767)) for v in x))
def banda(x, a, b):
    """passa-alto em a e passa-baixo em b (Hz), dois polos cada"""
    for _ in range(2):
        k = 1 - math.exp(-2 * math.pi * b / SR); y = 0.; r = []
        for v in x: y += k * (v - y); r.append(y)
        k = 1 - math.exp(-2 * math.pi * a / SR); y = 0.; x = []
        for v in r: y += k * (v - y); x.append(v - y)
    return x
def ruido(seg, s): g = random.Random(s); return [g.gauss(0, 1) for _ in range(int(seg * SR))]
def soma(n, *p):
    y = [0.] * int(n * SR)
    for ini, g, x in p:
        o = int(ini * SR); m = max(map(abs, x))
        for i, v in enumerate(x):
            if o + i < len(y): y[o + i] += v * g / m
    return y
def louca(f, dec, s):
    """toque de porcelana: parciais que nao sao multiplos certos uns dos outros"""
    g = random.Random(s); ps = [(f * r * g.uniform(.99, 1.01), a, dec / r ** .8) for r, a in ((1, 1), (1.58, .7), (2.24, .55), (2.92, .4), (4.1, .25))]
    return [sum(a * math.exp(-i / SR / d) * math.sin(2 * math.pi * q * i / SR) for q, a, d in ps) for i in range(int(.45 * SR))]
def envolve(x, sobe, desce): n = len(x); return [v * min(1, i / (sobe * SR)) * min(1, (n - i) / (desce * SR)) for i, v in enumerate(x)]

for k in range(4):
    a = banda(ruido(.16, 10 + k), 90, 700 + 90 * k); b = banda(ruido(.12, 20 + k), 1500, 5200)
    gravar(f'cafe_passo_{k}', soma(.2, (0, 1, [v * math.exp(-i / SR / .022) for i, v in enumerate(a)]), (.035, .22, [v * math.exp(-i / SR / .03) for i, v in enumerate(b)])), .5)
gravar('cafe_pousa', soma(.6, (0, 1, louca(2350, .06, 1)), (.055, .45, louca(2710, .05, 2)), (.09, .2, louca(2480, .05, 3))), .45)
gravar('cafe_pega', soma(.5, (0, 1, louca(2900, .045, 4)), (.07, .3, louca(3300, .04, 5))), .28)
g = banda(ruido(.5, 30), 900, 4200); g = [v * (.55 + .45 * math.sin(2 * math.pi * 23 * i / SR)) for i, v in enumerate(g)]
gravar('cafe_gole', soma(.95, (0, 1, envolve(g, .12, .15)), (.62, .5, [math.exp(-i / SR / .05) * math.sin(2 * math.pi * (170 - 60 * i / SR / .2) * i / SR) for i in range(int(.2 * SR))])), .32)
raspa = [v * math.exp(-i / SR / .03) for i, v in enumerate(banda(ruido(.12, 40), 2500, 9000))]; chama = envolve(banda(ruido(.75, 41), 120, 900), .05, .4)
gravar('cafe_isqueiro', soma(1., (0, 1, raspa), (.13, .8, raspa), (.17, .3, chama)), .5)
gravar('cafe_puxa', envolve(banda(ruido(.9, 50), 1800, 6500), .35, .25), .16)
gravar('cafe_sopra', envolve(banda(ruido(1.3, 51), 350, 2600), .12, .9), .26)
gravar('cafe_senta', soma(.5, (0, 1, [v * math.exp(-i / SR / .05) for i, v in enumerate(banda(ruido(.3, 60), 80, 500))]), (.02, .35, envolve(banda(ruido(.25, 61), 700, 2600), .04, .15))), .45)
# fino: copo pousado no cartao (baque abafado e um resto de vidro) e tres goladas seguidas
baque = banda(ruido(.12, 70), 90, 620); gravar('cafe_copo', soma(.4, (0, 1, [v * math.exp(-i / SR / .016) for i, v in enumerate(baque)]), (.004, .30, louca(1780, .035, 6)), (.050, .10, louca(1830, .03, 7))), .42)
def golada(s, f): g = banda(ruido(.17, s), 180, 1500); return [v * math.sin(math.pi * i / len(g)) ** 2 * .35 + math.sin(math.pi * i / len(g)) ** 3 * math.sin(2 * math.pi * (f + 90 * i / len(g)) * i / SR) * .6 for i, v in enumerate(g)]
gravar('cafe_golada', soma(1.0, (0, .7, golada(80, 150)), (.27, 1, golada(81, 135)), (.55, .8, golada(82, 160))), .30)
