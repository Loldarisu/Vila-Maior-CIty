"""Constroi jogo/sons a partir de gravacoes CC0 e de um modelo fisico simples de motor.
uso: python tools/build_sounds.py PASTA_SAIDA PASTA_free-sfx-library PASTA_omarchy-ambient PASTA_SKID
PASTA_SKID: os .wav de SKID/ em archive.org/details/SSE_Library_VEHICLES (USC / Sunset Editorial, CC0)
Depois, para o V8 real: python tools/extrair_motor.py DJI_02_20240428_090953.WAV 8 8400 PASTA_SAIDA v8 (archive.org/details/2008-bmw-m3-e92-s65-exhaust-sound-recordings, Nate Lee, CC BY 4.0)
Origem: github.com/Robj1925/free-sfx-library e github.com/funcoder/omarchy-ambient (tudo CC0). Precisa de numpy e ffmpeg.

Motor: cada explosao e um impulso de pressao no angulo certo da cambota, com variacao entre cilindros e entre ciclos. O escape
(coletor, tubo, panela), a admissao e o bloco sao filtros. Os lacos tem um numero inteiro de ciclos e sao filtrados de forma
circular, por isso repetem sem estalo e as camadas de rotacao ficam em fase umas com as outras.
"""
import json, subprocess, sys, wave
from multiprocessing import Pool
from pathlib import Path
import numpy as np
SR = 44100
SAI, SFX, AMB, SKID = (Path(a) for a in sys.argv[1:5]); SAI.mkdir(parents=True, exist_ok=True)
LAV = SFX / 'sounds/lavender-cc0-sounds'

def rng(s): return np.random.default_rng(s)
def ler(p, canais=1):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', str(canais), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).astype(np.float64); return x.reshape(-1, canais) if canais > 1 else x
def gravar(nome, x, pico=None, rms=None):
    x = x - x.mean(0)
    if rms: x = x * rms / (np.sqrt((x ** 2).mean()) + 1e-12)
    if pico: x = x * pico / (abs(x).max() + 1e-12)
    m = abs(x).max()
    if m > .97: x = np.tanh(x / m * 1.2) / np.tanh(1.2) * .97      # arredonda picos em vez de os cortar
    y = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(str(SAI / (nome + '.wav')), 'wb') as w: w.setnchannels(1 if x.ndim == 1 else x.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
def gravar_ogg(nome, x, rms, q=3):
    x = x - x.mean(0); x *= rms / np.sqrt((x ** 2).mean()); x = np.tanh(x)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(q), str(SAI / (nome + '.ogg'))], input=x.astype('<f4').tobytes(), check=True)
def laco(x, n, cruz):
    """corta n amostras e funde o fim com o inicio, com potencia constante"""
    k = int(cruz * SR); a = x[:n + k].copy(); t = np.linspace(0, np.pi / 2, k); t = t[:, None] if x.ndim > 1 else t
    a[:k] = a[:k] * np.sin(t) + a[n:n + k] * np.cos(t); return a[:n]
def filtro(x, H):
    """filtro circular; H e uma funcao da frequencia (pode ser complexa)"""
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) * H(f), len(x))
def pb(fc, o=2): return lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * o))
def pa(fc, o=2): return lambda f: (f / fc) ** o / np.sqrt(1 + (f / fc) ** (2 * o))
def banda(a, b, o=2): return lambda f: pa(a, o)(f) * pb(b, o)(f)
def ruido(n, H, s): return (lambda y: y / y.std())(filtro(rng(s).standard_normal(n), H))
def formantes(lista): return lambda f: sum(g / (1 + 1j * q * (f / fc - fc / np.maximum(f, 1))) for fc, q, g in lista)

# ------------------------------------------------------------------ motores
# comp: comprimento do escape (m); refl: reflexao na ponta; abafa: corte da panela (Hz); aspereza: ruido dos gases; duro: distorcao em carga
# bate: pancada seca da combustao a gasoleo; seco: pancada mais curta e mais metalica; grupos: diferenca entre os dois coletores de 3 cilindros; max: ultima camada de rotacao
# adm: forca da admissao; atraso: metros a mais no coletor de cada cilindro; coxo: irregularidade ao ralenti; carretos: assobio da caixa de dentes direitos
# vtec: (rotacao, mais admissao, panela mais aberta) a partir da qual o motor muda de voz; seg: duracao dos lacos; corta: tira graves abaixo desta frequencia
MOTORES = dict(
    i4=dict(cil=4, comp=3.6, refl=.52, abafa=950, aspereza=.6, duro=.9, desigual=.07, metal=.17, turbo=1, forma=[(95, 1.6, .7), (210, 2.2, .8), (430, 2.5, .55), (900, 2, .42), (2300, 2, .18)], semente=11),
    i4s=dict(cil=4, comp=2.9, refl=.64, abafa=1500, aspereza=.8, duro=1.9, desigual=.17, metal=.12, turbo=1, forma=[(85, 1.5, .9), (175, 2.4, 1.), (380, 2.6, .8), (780, 2.2, .5), (1700, 1.8, .28), (3100, 2, .12)], semente=23),
    v8=dict(cil=8, comp=2.2, refl=.60, abafa=2400, aspereza=1.15, duro=1.7, desigual=.24, metal=.10, turbo=1, forma=[(110, 1.4, .7), (260, 2.2, 1.), (560, 2.4, .85), (1150, 2., .6), (2400, 1.8, .34), (4200, 2, .14)], semente=37),
    d4=dict(cil=4, comp=4.0, refl=.45, abafa=520, aspereza=.45, duro=.7, desigual=.10, metal=.13, turbo=1, bate=.34, max=5000, forma=[(80, 1.5, .9), (170, 2.2, .9), (360, 2.4, .5), (820, 2, .30), (1700, 2, .12)], semente=43),
    serie1=dict(cil=4, comp=2.8, refl=.58, abafa=700, aspereza=.55, duro=1.3, desigual=.05, metal=.16, turbo=1, bate=.46, seco=1.5, coxo=1.4, corta=50, max=5000, seg=1.9, forma=[(105, 2.2, .7), (240, 3.2, 1.2), (520, 3.4, 1.), (1100, 2.6, .5), (2000, 2.2, .18)], semente=223),      # BMW 118d
    i6=dict(cil=6, comp=3.0, refl=.60, abafa=1700, aspereza=.75, duro=1.6, desigual=.07, metal=.10, turbo=2, grupos=.10, forma=[(100, 1.5, .8), (230, 2.4, 1.), (480, 2.6, .9), (980, 2.2, .55), (2000, 1.9, .28), (3600, 2, .12)], semente=53),
    # um motor por carro: i4 = A 180, i4s = A 45, d4 = Leon, i6 = R34, v8 = Estrela GT; os outros tem o nome do carro
    clio=dict(cil=4, comp=4.3, refl=.40, abafa=1150, aspereza=.40, duro=.5, desigual=.05, metal=.34, turbo=0, adm=1.2, corta=150, max=6500, seg=1.9, forma=[(180, 2.2, .4), (420, 3.4, 1.4), (880, 3.6, 1.3), (1500, 2.4, .5), (2900, 2, .25)], semente=101),
    corsaa=dict(cil=4, comp=4.1, refl=.56, abafa=780, aspereza=1.35, duro=2.6, desigual=.19, metal=.18, turbo=0, adm=1.5, atraso=(0, .16, .22, .05), coxo=2.2, carretos=1.9, corta=70, max=6000, seg=1.9, forma=[(120, 2.0, .7), (215, 3.2, 1.3), (365, 3.4, 1.1), (560, 3.0, .7), (1150, 2.2, .22), (2500, 2, .10)], semente=211),      # Opel Corsa A
    canidio=dict(cil=4, comp=4.8, refl=.62, abafa=1300, aspereza=.22, duro=.6, desigual=.02, metal=.10, turbo=0, adm=.9, carretos=1.4, corta=150, max=7500, seg=1.9, forma=[(290, 3.4, 1.6), (520, 4.5, 1.6), (1150, 3.2, .6), (1900, 2.4, .12)], semente=241),      # Honda Civic 1.4 de 1996
    punto=dict(cil=4, comp=3.2, refl=.66, abafa=1500, aspereza=.65, duro=1.5, desigual=.20, metal=.14, turbo=0, adm=2.6, atraso=(0, .34, .30, .04), max=7000, seg=1.9, forma=[(105, 2.0, .8), (245, 3.4, 1.2), (520, 3.4, 1.1), (1050, 2.6, .5), (2100, 2, .2)], semente=113),
    golf=dict(cil=4, comp=4.6, refl=.50, abafa=620, aspereza=.95, duro=1.1, desigual=.06, metal=.10, turbo=1, adm=.6, max=6500, seg=1.9, forma=[(70, 1.8, 1.2), (150, 2.6, 1.1), (290, 2.6, .6), (640, 2.2, .25), (1500, 2, .10)], semente=127),
    turbo=dict(cil=4, comp=3.1, refl=.58, abafa=900, aspereza=.8, duro=1.5, desigual=.10, metal=.10, turbo=1, atraso=(0, .62, .08, .70), coxo=1.6, max=7000, seg=1.9, forma=[(62, 1.5, 1.2), (125, 2.0, 1.2), (270, 2.4, .8), (600, 2.2, .4), (1400, 1.9, .16)], semente=139),
    deriva=dict(cil=5, comp=2.3, refl=.68, abafa=1900, aspereza=1.0, duro=2.2, desigual=.12, metal=.10, turbo=1, atraso=(0, .12, .20, .12, 0), max=7500, seg=1.9, forma=[(120, 1.8, .7), (265, 2.8, 1.2), (590, 3.0, 1.2), (1240, 2.4, .7), (2500, 1.9, .28)], semente=149),
    s2000=dict(cil=4, comp=2.7, refl=.62, abafa=1350, aspereza=.30, duro=1.0, desigual=.015, metal=.20, turbo=0, adm=1.7, vtec=(5500, 1.9, 2.1), carretos=3.2, corta=60, max=9000, seg=1.9, forma=[(135, 2.4, .5), (300, 3.0, .7), (700, 4.0, 1.5), (1450, 3.6, 1.6), (2900, 2.4, .7)], semente=163),
    m2=dict(cil=6, comp=3.9, refl=.55, abafa=620, aspereza=.55, duro=1.2, desigual=.04, metal=.07, turbo=1, atraso=(0, .05, .10, .10, .05, 0), adm=.7, max=7500, seg=1.9, forma=[(68, 1.6, 1.6), (140, 2.4, 1.5), (290, 2.6, .7), (640, 2.2, .22), (1500, 1.9, .08)], semente=173),
    lancia=dict(cil=4, comp=1.7, refl=.74, abafa=2600, aspereza=1.5, duro=2.8, desigual=.24, metal=.16, turbo=1, coxo=2.6, carretos=4.5, max=7500, seg=1.9, forma=[(100, 1.5, .8), (215, 2.2, 1.1), (450, 2.4, 1.1), (1000, 2.0, .9), (2200, 1.7, .5), (3800, 2, .2)], semente=181))
# Estrela Corsa: a gravacao real do V8 misturada com um V8 de cambota plana, de explosoes iguais, escape curto e caixa de corrida
PLANO = dict(cil=8, comp=1.5, refl=.70, abafa=3000, aspereza=1.0, duro=2.4, desigual=.05, plano=True, metal=.10, turbo=1, carretos=2.6, forma=[(150, 1.8, .5), (340, 2.6, 1.), (760, 2.8, 1.2), (1600, 2.4, .8), (3100, 1.9, .35)], semente=197)
CAMADAS = [800, 1250, 1800, 2500, 3400, 4500, 5800, 7300, 8800]      # so o S2000 chega a ultima
def motor(m, rpm, carga, seg=2.6):
    c = m['cil']; ciclos = max(4, round(m.get('seg', seg) * rpm / 120)); vt = m.get('vtec'); vt = vt[1:] if vt and rpm > vt[0] else (1, 1); n = round(ciclos * 120 / rpm * SR); g = rng(m['semente'] + int(rpm)); tot = ciclos * 720.0      # tudo em graus de cambota
    des = rng(m['semente']).uniform(-1, 1, c) * m['desigual']; des_t = rng(m['semente'] + 1).uniform(-1, 1, c) * 1.6
    if c == 8 and not m.get('plano'): des += np.where(np.isin(np.arange(8), (0, 3, 5, 6)), .16, -.16); des_t += np.where(np.isin(np.arange(8), (0, 3, 5, 6)), 5., -5.)      # duas bancadas com coletores de comprimento diferente
    if m.get('grupos'): lado = np.where(np.arange(c) % 2, -1, 1); des += lado * m['grupos']; des_t += lado * 2.2      # 1-5-3-6-2-4: os dois turbos recebem cilindros alternados
    if m.get('atraso'): des_t += (np.array(m['atraso']) - np.mean(m['atraso'])) / 520 * rpm * 6      # caminho maior, explosao chega mais tarde
    esc = np.zeros(n); env = np.zeros(n); adm = np.zeros(n); val = np.zeros(n); passo = 720.0 / c
    nerv = lerp(.10, .035, np.clip((rpm - 800) / 2500, 0, 1)) * (1 + (m.get('coxo', 1) - 1) * np.clip((2600 - rpm) / 1800, 0, 1))                # ao ralenti cada explosao sai um pouco diferente
    forca = .30 + .70 * carga; larg = 34 + rpm * .0042
    grau = tot / n
    def troco(a0, larg_):                                                    # indices e graus desde a0, a volta do laco
        i0 = int(np.ceil(a0 / grau)); q = np.arange(i0, i0 + int(larg_ / grau)); return q % n, q * grau - a0
    for k in range(ciclos * c):
        ci = k % c; a0 = k * passo + des_t[ci] + g.normal(0, .5 + 60 * nerv * .03); amp = forca * (1 + des[ci] + g.normal(0, nerv))
        j, x = troco(a0, 330); p = amp * ((1 - np.exp(-x / 7)) * np.exp(-x / larg) * 1.5 + .33 * np.exp(-((x - 120) / 52) ** 2) - .30 * np.exp(-((x - 225) / 48) ** 2)); esc[j] += p; env[j] += np.maximum(p, 0)
        j, x = troco(a0 + 200, 240); adm[j] -= np.sin(np.pi * x / 240) ** 1.6 * (.35 + .65 * carga) * (1 + .6 * des[ci])
        for v_ in (37, 215, 260): j, x = troco(a0 + v_, 80); val[j] += np.exp(-x / 9) * (1 + .5 * des[ci]) * g.uniform(.7, 1.1)      # valvulas a assentar e injetores
    esc -= esc.mean(); fr = rpm / 60
    gases = ruido(n, banda(180, 3800 + rpm * .35, 1), m['semente'] + 5) * env ** 1.3 * m['aspereza'] * (.28 + .5 * carga)
    x = np.tanh((esc * 1.25 + gases * .5) * (1 + m['duro'] * carga * .8)) / (1 + .35 * m['duro'] * carga)
    T = 2 * m['comp'] / 520.0; r = lambda f: m['refl'] * np.exp(-f / 900.0)                    # tubo: som nos gases quentes a ~520 m/s, ponta aberta inverte
    tubo = lambda f: 1 / (1 + r(f) * np.exp(-2j * np.pi * f * T)); T2 = T * .31; panela = lambda f: 1 / (1 + .45 * r(f) * np.exp(-2j * np.pi * f * T2))
    corte = m['abafa'] * vt[1] * (1 + 1.3 * carga); y = filtro(x, lambda f: tubo(f) * panela(f) * (pb(corte, 1)(f) * .8 + formantes(m['forma'])(f)) * pa(m.get('corta', 28), 2)(f) * pb(9000, 2)(f))
    y /= np.sqrt((y ** 2).mean()) + 1e-9
    a = filtro(adm - adm.mean() + ruido(n, banda(300, 2600, 1), m['semente'] + 6) * -adm * .22, lambda f: formantes([(140, 2.5, 1.), (330, 3, .8), (720, 3, .5), (1500, 2.5, .2)])(f) * pa(45)(f)); a /= a.std()
    v = filtro(ruido(n, banda(1500, 9000, 1), m['semente'] + 7) * val, lambda f: formantes([(1900, 5, .8), (3400, 6, 1.), (5200, 5, .8), (7600, 4, .4)])(f)); v /= v.std()
    # correias, corrente e carretos: riscas finas ligadas a rotacao
    w = sum(g_ * np.sin(2 * np.pi * round(q * ciclos * 2) * np.arange(n) / n + i) for i, (q, g_) in enumerate([(9.5, .6), (19, 1.), (23.5, .5), (38, .35)])); w /= w.std()
    z = y * (.62 + .38 * carga) + a * (.12 + .30 * carga) * m.get('adm', 1) * vt[0] + v * m['metal'] * (1.15 - .55 * carga) * (.6 + rpm / 9000) + w * .022 * m.get('carretos', 1) * (rpm / 4000)
    if m.get('bate'):                                                         # gasoleo: o combustivel injetado arde de repente e o bloco responde com uma pancada. Nota-se mais ao ralenti e em baixa
        b = np.zeros(n)
        for k in range(ciclos * c): j, x = troco(k * passo + des_t[k % c] + g.normal(0, 1.2), 110); b[j] += np.exp(-x / (6 + rpm * .003) * m.get('seco', 1)) * (1 + 2 * des[k % c]) * g.uniform(.65, 1.2)
        b = filtro(ruido(n, banda(400, 2800, 1), m['semente'] + 10) * b, lambda f: formantes([(q * m.get('seco', 1), a, g_) for q, a, g_ in ((620, 3, 1.), (1150, 4, .8), (1900, 4, .4), (2900, 4, .15))])(f)); z = z + b / b.std() * m['bate'] * lerp(1.0, .55, np.clip((rpm - 800) / 3000, 0, 1)) * (.62 + .38 * carga)
    if carga < .5:                                                            # sem gas: o escape borbulha, mais grave e irregular
        lento = ruido(n, pb(9, 2), m['semente'] + 9); z = z * (1 + .10 * lento) + filtro(ruido(n, banda(60, 420, 1), m['semente'] + 8) * np.maximum(env - env.mean(), 0), pb(600)) * .35 * min(rpm / 3500, 1)
    return z * lerp(.62, 1.0, np.clip((rpm - 800) / 5000, 0, 1)) * (.62 + .38 * carga)
def lerp(a, b, t): return a + (b - a) * t

def motores(so=None):
    for nome, m in MOTORES.items():
        if so and nome not in so: continue
        cam = [r for r in CAMADAS if r < m.get('max', 7000 if nome == 'i4' else 8000)]; par = [(r, c) for r in cam for c in (0, 1)]
        with Pool() as pool: pares = [(r, c, z) for (r, c), z in zip(par, pool.starmap(motor, [(m, r, c) for r, c in par]))]
        k = .15 / np.sqrt((pares[-1][2] ** 2).mean())
        for r, c, z in pares: gravar(f'motor_{nome}_{r}_{"ac" if c else "sol"}', z * k)
    if so: return
    # carros do transito: um laco por tipo, ouvido de fora
    gravar('civil_gasolina', filtro(motor(dict(MOTORES['i4'], semente=51), 2000, .45, 3), pb(2600, 1)), rms=.12)
    die = dict(MOTORES['i4'], semente=61, metal=.42, aspereza=.35, comp=4.2, abafa=420, desigual=.12); z = motor(die, 1700, .5, 3); n = len(z); a = np.arange(n) / n * round(3 * 1700 / 120) * 720
    bat = ruido(n, banda(900, 4200, 1), 62) * np.exp(-(a % 180) / 16); gravar('civil_gasoleo', filtro(z + bat * .55, pb(3400, 1)), rms=.12)
    # arranque: motor eletrico a fazer rodar os cilindros e a pegar
    n = int(1.25 * SR); t = np.arange(n) / SR; comp = .55 + .45 * np.sin(2 * np.pi * 8.5 * t); z = (sum(np.sin(2 * np.pi * 172 * h * t + h) / h for h in range(1, 9)) * .35 + ruido(n, banda(700, 4000, 1), 71) * .35) * comp * np.clip(t / .03, 0, 1) * np.clip((.78 - t) / .06, 0, 1)
    pega = np.resize(motor(MOTORES['i4'], 1250, 1), n) * np.clip((t - .68) / .12, 0, 1) * np.clip((1.24 - t) / .4, 0, 1); gravar('arranque', filtro(z, formantes([(420, 2, 1), (1100, 2, .8), (2600, 2, .5)])) + pega * 1.3, pico=.7)

def corsa():
    """depois de extrair_motor.py: le os lacos reais motor_v8_* de SAI e escreve motor_corsa_*"""
    for r in CAMADAS[:8]:
        for c, modo in ((1, 'ac'), (0, 'sol')):
            x = ler(SAI / f'motor_v8_{r}_{modo}.wav'); e = np.sqrt((x ** 2).mean()); ciclos = round(len(x) / SR * r / 120); y = motor(PLANO, r, c, ciclos * 120 / r); y = np.interp(np.linspace(0, len(y), len(x), False), np.arange(len(y) + 1), np.r_[y, y[0]])
            x = filtro(np.tanh(x / e * .9), lambda f: pa(70, 1)(f) * (1 + 1.1 * np.exp(-((f - 900) / 600) ** 2))); z = x / x.std() * .6 + y / y.std() * .8; gravar(f'motor_corsa_{r}_{modo}', z, rms=e * 1.02)

def sopros():
    n = SR * 3; t = np.arange(n) / n
    gravar('turbo', .5 * sum(a * np.sin(2 * np.pi * round(f * 3) * t + .5 * i + b * np.sin(2 * np.pi * 7 * t + i)) for i, (f, a, b) in enumerate([(3000, 1, .5), (3031, .45, .7), (6010, .18, .6)])) + ruido(n, banda(2300, 5200, 2), 81) * .5, rms=.1)
    n = int(.42 * SR); t = np.arange(n) / SR; x = np.zeros(n); a = ruido(n, banda(900, 7500, 1), 82); treme = 1 + .75 * np.sin(2 * np.pi * (34 * t - 16 * t * t)); gravar('valvula', a * np.clip(t / .008, 0, 1) * np.exp(-t / .10) * np.maximum(treme, .1), pico=.55)
    for i in range(3):                                                        # estouros no escape ao largar o acelerador
        n = int(.22 * SR); t = np.arange(n) / SR; x = np.zeros(n); g = rng(90 + i)
        for k in range(g.integers(1, 4)): o = int((k * .045 + g.uniform(0, .012)) * SR); q = t[:n - o]; x[o:] += g.uniform(.5, 1) * (np.sin(2 * np.pi * g.uniform(95, 140) * q) * np.exp(-q / .022) + g.standard_normal(n - o) * np.exp(-q / .007))
        gravar(f'estouro_{i}', filtro(x, lambda f: pb(2600, 1)(f) + .5 * formantes([(240, 2, 1), (900, 2, .8)])(f)) * np.clip((.22 - t) / .05, 0, 1), pico=.8)
    n = int(.16 * SR); t = np.arange(n) / SR; gravar('caixa', (np.sin(2 * np.pi * 88 * t) * np.exp(-t / .03) + filtro(rng(96).standard_normal(n), banda(400, 2200, 1)) * np.exp(-t / .012) * .7), pico=.6)
    n = SR * 2; t = np.arange(n) / n; gravar('marcha_atras', sum(a * np.sin(2 * np.pi * round(f * 2) * t + a * 3) for f, a in [(700, 1), (1400, .5), (2100, .25), (721, .3)]) + ruido(n, banda(500, 2500), 97) * .12, rms=.1)

def pneus():
    # derrapagens de carros reais. O volume e nivelado para poder repetir, mas o tom fica a oscilar como na gravacao
    def real(nome, ini, fim, H, cruz=.45, forca=.8):
        x = filtro(ler(SKID / f'VEHSkid_{nome}_CS_USC.wav')[int(ini * SR):int(fim * SR)], H); k = int(.12 * SR); e = np.sqrt(np.convolve(np.pad(x ** 2, k, 'reflect'), np.hanning(2 * k + 1) / k, 'same'))[k:-k]
        x = x * (np.median(e) / np.maximum(e, np.median(e) * .15)) ** forca; return laco(x, len(x) - int((cruz + .01) * SR), cruz)
    gravar('chiar_frente', real('Car skids around corner; multiple takes', 6.7, 10.1, lambda f: pa(200)(f) * pb(750, 1)(f) * pb(1900)(f)), rms=.15)
    gravar('chiar_tras', real('Ford fast in & skid in parking garage', 11.4, 15.8, lambda f: pa(200)(f) * pb(750, 1)(f) * pb(1900)(f)), rms=.15)
    y = real('Choice heavy car skids; medium distance;', 22.2, 27.8, lambda f: pa(110)(f) * pb(480, 1)(f) * pb(1700)(f)); m = len(y); gravar('derrapar_asfalto', y / y.std() + ruido(m, banda(75, 380, 2), 118) * (1 + .3 * ruido(m, pb(9), 119)) * .9, rms=.15)      # borracha a arrastar: grave e sem nota
    gravar('derrapar_terra', real('Car skid on dirt; no engine', 2.6, 5.4, banda(70, 5000, 1)), rms=.15)
    n = SR * 5
    def grao(s, dens, fc, dec):                                               # pedrinhas: muitos estalidos pequenos, de tamanhos diferentes
        g = rng(s); x = np.zeros(n); q = int(dens * 5); np.add.at(x, g.integers(0, n, q), g.standard_normal(q) * g.pareto(2.2, q).clip(0, 3)); return filtro(x, lambda f: banda(fc * .35, fc * 2.4, 1)(f) / (1 + 1j * f / dec))
    N = lambda x: x / x.std()
    gravar('rolar_asfalto', ruido(n, lambda f: banda(55, 900, 2)(f) * (1 + 1.6 * np.exp(-((f - 780) / 330) ** 2)) + .06 * banda(1500, 5000, 2)(f), 101) + N(grao(102, 900, 2600, 9000)) * .10, rms=.13)
    t = np.arange(n) / SR; bat = np.maximum(np.sin(2 * np.pi * 26 * t), 0) ** 3; gravar('rolar_paralelo', ruido(n, banda(50, 700, 1), 103) * (.35 + 1.5 * bat) + ruido(n, banda(300, 1800, 1), 104) * bat * .5, rms=.14)
    gravar('rolar_terra', N(grao(105, 5200, 1900, 6000)) * .8 + ruido(n, banda(45, 380, 1), 106) * .7 + N(grao(107, 160, 700, 1500)) * .35, rms=.13)
    gravar('rolar_erva', ruido(n, banda(1200, 7000, 1), 108) * (1 + .3 * ruido(n, pb(6), 109)) * .45 + ruido(n, banda(40, 300, 1), 110) * .9, rms=.11)
    gravar('travar', ruido(n, lambda f: banda(250, 1500, 2)(f) + .25 * banda(2500, 6500, 2)(f), 113) * (1 + .22 * np.sin(2 * np.pi * 11 * t)) + .10 * np.sin(2 * np.pi * 1180 * t + 2 * np.sin(2 * np.pi * 3 * t)), rms=.11)
    gravar('vento_carro', ruido(n, lambda f: banda(90, 650, 2)(f) + .22 * banda(900, 4500, 2)(f), 114) * (1 + .16 * ruido(n, pb(2.5), 115)), rms=.13)
    n2 = int(.055 * SR); t = np.arange(n2) / SR; gravar('abs', np.sin(2 * np.pi * 72 * t) * np.exp(-t / .014) + filtro(rng(116).standard_normal(n2), banda(500, 2500, 1)) * np.exp(-t / .006), pico=.6)
    x = np.zeros(int(.5 * SR))
    for k in range(7): o = int((k * .038 + .003 * (k % 2)) * SR); m = int(.03 * SR); q = np.arange(m) / SR; x[o:o + m] += filtro(rng(120 + k).standard_normal(m), formantes([(1700, 5, 1), (3600, 5, .8)])) * np.exp(-q / .005) * (.6 + .06 * k)
    gravar('travao_mao', x, pico=.45)

def pancadas():
    k = LAV / 'kenney_impactsounds/Audio'; b = LAV / '25-CC0-bang-sfx'; v = LAV / '75-cc0-breaking-falling-hit-sfx'
    def soma(*p):
        x = [ler(f) * g for f, g in p]; y = np.zeros(max(map(len, x)))
        for q in x: y[:len(q)] += q
        return filtro(np.pad(y, (0, 4000)), pa(32))[:len(y)] * np.minimum(1, np.arange(len(y), 0, -1) / 800)
    for i in range(3):
        gravar(f'suspensao_{i}', filtro(soma((k / f'impactSoft_heavy_00{i}.ogg', 1.), (k / f'impactMetal_heavy_00{i}.ogg', .10)), pb(1500, 1)), pico=.8)
        gravar(f'embate_leve_{i}', soma((k / f'impactMetal_heavy_00{i + 1}.ogg', .7), (k / f'impactSoft_heavy_00{i}.ogg', .5), (LAV / f'100-CC0-wood-metal-SFX/metal_hit_0{i + 1}.ogg', .25)), pico=.8)
        gravar(f'embate_forte_{i}', soma((b / f'bang_0{[1, 7, 9][i]}.ogg', .8), (k / f'impactMetal_heavy_00{i}.ogg', .7), (LAV / '100-CC0-wood-metal-SFX/metal_slam_01.ogg', .5), (v / f'bfh1_glass_breaking_0{[1, 3, 6][i]}.ogg', .4)), pico=.95)

def ambiente():
    for nome, f, ini, seg, rms, H in [('amb_passaros', 'birds', 20, 75, .05, 180), ('amb_grilos', 'crickets', 10, 60, .05, 250), ('amb_vento', 'wind', 30, 70, .08, 40)]:
        x = ler(AMB / f'sounds/{f}.ogg', 2)[ini * SR:(ini + seg + 5) * SR]; x = np.stack([filtro(x[:, i], pa(H)) for i in range(2)], 1); gravar_ogg(nome, laco(x, seg * SR, 4), rms)
    n = SR * 30; x = np.stack([ruido(n, lambda f: banda(45, 340, 1)(f) + .05 * banda(400, 1400, 1)(f), 130 + i) * (1 + .22 * ruido(n, pb(.25), 133 + i)) for i in range(2)], 1); gravar_ogg('amb_longe', x, .07, 2)      # rumor distante de estrada
    # sino: parciais de um sino de bronze (hum, prima, terca menor, quinta, nominal...), nota mi
    n = SR * 6; t = np.arange(n) / SR; f0 = 330; x = sum(a * np.exp(-t / d) * (np.sin(2 * np.pi * f0 * r * t) + .7 * np.sin(2 * np.pi * (f0 * r + b) * t + 1)) for r, a, d, b in [(.5, .55, 3.2, .4), (1, .7, 1.9, .7), (1.19, .75, 1.5, .9), (1.5, .35, 1.0, 1.1), (2, 1, 1.2, 1.3), (2.52, .35, .6, 1.6), (2.67, .3, .5, 2), (3.01, .4, .45, 2.2), (4.16, .25, .25, 3), (5.4, .15, .15, 4)])
    gravar('sino', (x + filtro(rng(140).standard_normal(n), banda(900, 5000, 1)) * np.exp(-t / .012) * 1.2) * np.clip((6 - t) / 1.5, 0, 1), pico=.75)

if __name__ == '__main__':
    motores(); sopros(); pneus(); pancadas(); ambiente()
    json.dump(dict(camadas=CAMADAS), open(SAI / 'motores.json', 'w'))
