#!/usr/bin/env python3
"""Gera as texturas PBR, sinais e sons procedurais; as plantas sao feitas por build_nature.py e build_vegetation.py.
As texturas de solo/rocha fotograficas (Ground037, Rock023) sao da ambientCG, CC0.  Uso: build_textures.py PASTA_JOGO PASTA_AMBIENTCG"""
import sys, os, math, struct, json, gzip, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import letras
OUT, ACG = sys.argv[1:3]; TX = OUT + '/texturas'; os.makedirs(TX, exist_ok=True); R = np.random.default_rng(3)
def save(n, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{TX}/{n}.png')
def fbm(n, lo, oct_=5, sd=0, gain=.55):
    r = np.random.default_rng(sd); o = np.zeros((n, n)); a = 1
    for k in range(oct_):
        f = min(lo * 2 ** k, n); g = r.random((f, f)); z = nd.zoom(np.pad(g, 3, 'wrap'), n / f, order=3, grid_mode=True, mode='nearest'); p = round(3 * n / f); o += a * z[p:p + n, p:p + n]; a *= gain
    return (o - o.min()) / np.ptp(o)
def normal(h, s): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s; n = np.dstack([-gx, gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def cellular(n, k, sd, jitter=.9):
    r = np.random.default_rng(sd); c = n / k; g = np.arange(k); a, b = np.meshgrid(g, g); p = np.c_[(b.ravel() + .5 + (r.random(k * k) - .5) * jitter) * c, (a.ravel() + .5 + (r.random(k * k) - .5) * jitter) * c]
    from scipy.spatial import cKDTree; P = np.concatenate([p + [i * n, j * n] for i in (-1, 0, 1) for j in (-1, 0, 1)]); yy, xx = np.mgrid[0:n, 0:n]; d, i = cKDTree(P).query(np.c_[yy.ravel(), xx.ravel()], 2, workers=-1); return d[:, 0].reshape(n, n) / c, d[:, 1].reshape(n, n) / c, (i[:, 0] % (k * k)).reshape(n, n)
N = 1024
# ---- alcatrao (repete a cada 3 m): agregado + ligante
d1, d2, ci = cellular(N, 150, 1); tone = np.random.default_rng(4).random(150 * 150)[ci]; stone = np.clip((d2 - d1) * 3.2, 0, 1); f = fbm(N, 4, 6, 5)
h = stone * (.55 + .45 * tone); alb = (.115 + .05 * f + stone * (tone - .35) * .13)[..., None] * [1.0, .985, .96]
save('asfalto_a', np.sqrt(alb) if False else alb ** (1 / 2.2)); save('asfalto_n', normal(h, 1.5)); 
# mapa auxiliar de 1024 p/ fissuras (24 m): R=fissuras G=manchas B=remendos
c1, c2, _ = cellular(N, 7, 9, 1.0); w = fbm(N, 6, 6, 12); xx = np.clip(1 - np.abs((c2 - c1) + (fbm(N, 24, 5, 8) - .5) * .16) * 42, 0, 1) * (w > .56); sm, sm2, _ = cellular(N, 34, 19); net = np.clip(1 - (sm2 - sm) * 14, 0, 1) * np.clip((fbm(N, 5, 4, 33) - .74) * 7, 0, 1)
save('asfalto_aux', np.dstack([np.maximum(xx, net), fbm(N, 5, 6, 21), fbm(N, 3, 3, 40)]))
# ---- alvenaria de granito (muros): 2 m x 2 m
im = Image.new('L', (N, N), 0); idm = Image.new('I', (N, N), 0); dr, di = ImageDraw.Draw(im), ImageDraw.Draw(idm); y = 0; k = 1; tones = [0]
rows = [120, 96, 140, 104, 132, 92, 124, 112, 104]; rows = [r * N // sum(rows) for r in rows]; rows[-1] += N - sum(rows)
for ri, rh in enumerate(rows):
    x = int(R.integers(0, 90)); x0 = x
    while x < x0 + N - 60:
        wd = int(R.integers(110, 240)); wd = min(wd, x0 + N - x); wd = wd if x0 + N - x - wd > 80 else x0 + N - x; j = lambda: R.integers(-7, 8); P = [(x + 7 + j(), y + 6 + j()), (x + wd / 2, y + 5 + j()), (x + wd - 7 + j(), y + 6 + j()), (x + wd - 7 + j(), y + rh - 6 + j()), (x + wd / 2, y + rh - 5 + j()), (x + 7 + j(), y + rh - 6 + j())]
        for s in (-N, 0): q = [(a + s, b) for a, b in P]; dr.polygon(q, fill=255); di.polygon(q, fill=k)
        tones.append(R.random()); k += 1; x += wd
    y += rh
m = np.asarray(im) / 255.; ids = np.asarray(idm); ed = np.clip(nd.gaussian_filter(m, 7) * 1.6 - .45, 0, 1); t = np.array(tones)[ids]; g = fbm(N, 64, 4, 2); sp = R.random((N, N)); sp = nd.gaussian_filter(sp, 1.0); sp = (sp - sp.mean()) / sp.std()
base = (.30 + .17 * t + .16 * (g - .5) + .035 * sp); st = base[..., None] * (np.array([1.02, .98, .90]) + (t[..., None] - .5) * [.10, .0, -.12]); lic = np.clip((fbm(N, 6, 6, 77) - .60) * 5, 0, 1)[..., None]; st = st * (1 - lic * .45) + lic * .45 * np.array([.20, .21, .14]); jt = np.array([.16, .15, .13]) * (.7 + .6 * g[..., None]); al = st * ed[..., None] + jt * (1 - ed[..., None])
save('granito_a', al ** (1 / 2.2)); save('granito_n', normal(nd.gaussian_filter(ed, 2) * 12 + g * 5 + sp * .25, 1.0))
# ---- telha lusa / marselha: 8 colunas x 6 fiadas = 1.8 m x 2.1 m
cx, cy = 8, 6; u = np.linspace(0, cx, N, endpoint=False); v = np.linspace(0, cy, N, endpoint=False); U, V = np.meshgrid(u, v); fu, fv = U % 1, V % 1; prof = np.where(fu < .62, np.abs(np.sin(fu / .62 * math.pi)) ** .8, -.35 * np.sin((fu - .62) / .38 * math.pi)); hh = prof * .75 + (fv) * .55; idt = (np.floor(U) + np.floor(V) * cx).astype(int); tt = R.random(cx * cy)[idt]; g = fbm(N, 8, 6, 3); sh = np.clip(.45 + .55 * np.clip(prof + .4, 0, 1), 0, 1) * np.clip(.35 + (1 - fv) * 8, .35, 1) ** .5 * np.where(fv > .97, .5, 1)
save('telha_a', np.dstack([sh * (.62 + .38 * tt) * (.8 + .4 * g)] * 3) ** (1 / 1.6)); save('telha_n', normal(nd.gaussian_filter(hh, 1.2) * 26, 1.0))
# ---- paralelo granitico: 2 m
c = N // 18; im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im); tn = np.zeros((N, N))
for r_ in range(18):
    for q in range(18):
        o = (r_ % 2) * N / 36; j = lambda: R.uniform(-3, 3); x, y = q * N / 18 + o, r_ * N / 18
        for s in (-N, 0): dr.rounded_rectangle((x + 4 + j() + s, y + 4 + j(), x + N / 18 - 4 + j() + s, y + N / 18 - 4 + j()), 10, fill=int(R.integers(150, 256)))
m = np.asarray(im) / 255.; b = nd.gaussian_filter(m, 4); g = fbm(N, 48, 4, 9); al = (np.where(m > 0, .16 + .24 * m * (.75 + .5 * g), .10 + .05 * g))[..., None] * [1, .98, .94]; save('paralelo_a', al ** (1 / 2.2)); save('paralelo_n', normal(b * 14 + g * 3, 1))
# ---- casca
g = nd.zoom(fbm(256, 16, 4, 14), (4, 4), order=1); vv = nd.gaussian_filter1d(fbm(N, 64, 4, 15), 24, axis=0, mode='wrap'); vv = (vv - vv.min()) / np.ptp(vv); save('casca_a', ((.10 + .32 * vv * (.6 + .6 * g))[..., None] * [1, .86, .70]) ** (1 / 2.2)); save('casca_n', normal(vv * 30, 1))
# ---- solo/rocha fotograficos (ambientCG, CC0)
for s, d in (('ground037', 'solo'), ('rock023', 'rocha')):
    a = Image.open(f'{ACG}/{s}_alb_ht.png').convert('RGB').resize((1024, 1024), Image.LANCZOS); a.save(f'{TX}/{d}_a.png'); Image.open(f'{ACG}/{s}_nrm_rgh.png').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(f'{TX}/{d}_n.png')
save('ruido', np.dstack([fbm(512, 4, 7, 1), fbm(512, 8, 6, 2), fbm(512, 32, 4, 3), R.random((512, 512))]))
# ---- sinais (atlas 4x2, 256 px)
A = Image.new('RGBA', (2048, 1024), (0, 0, 0, 0)); FB = letras.F('DejaVuSans-Bold'); ft = lambda s: ImageFont.truetype(FB, s); d = ImageDraw.Draw(A); red, W_ = (190, 18, 24, 255), (245, 245, 242, 255)
oc = lambda cx, cy, r: [(cx + r * math.cos(math.pi / 8 + i * math.pi / 4), cy + r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
d.polygon(oc(256, 256, 250), fill=W_); d.polygon(oc(256, 256, 236), fill=red); d.text((256, 256), 'STOP', font=ft(158), fill=W_, anchor='mm'); d.polygon([(518, 30), (1018, 30), (768, 470)], fill=red); d.polygon([(606, 82), (930, 82), (768, 368)], fill=W_)
d.ellipse((1030, 6, 1530, 506), fill=red); d.ellipse((1082, 58, 1478, 454), fill=W_); d.text((1280, 256), '50', font=ft(230), fill=(15, 15, 15, 255), anchor='mm')
d.rounded_rectangle((1600, 6, 1984, 506), 24, fill=(20, 70, 150, 255)); d.rounded_rectangle((1640, 60, 1944, 400), 20, fill=W_); d.rounded_rectangle((1680, 120, 1904, 300), 26, fill=(15, 15, 15, 255)); d.rectangle((1698, 140, 1886, 215), fill=W_); [d.ellipse((x, 280, x + 44, 324), fill=(15, 15, 15, 255)) for x in (1698, 1842)]; d.text((1792, 450), 'PARAGEM', font=ft(58), fill=W_, anchor='mm')
A.save(TX + '/sinais.png')
import wave   # ---- sons
SR = 44100; AU = OUT + '/sons'; os.makedirs(AU, exist_ok=True)
def wav(n, x, lvl=.8): x = x / np.abs(x).max() * lvl; f = wave.open(f'{AU}/{n}.wav', 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype('<i2').tobytes()); f.close()
def loopnoise(T, lo, hi, sd, tilt=0): n = int(T * SR); F = np.fft.rfftfreq(n, 1 / SR); r = np.random.default_rng(sd); m = np.where((F > lo) & (F < hi), 1., 0) * np.maximum(F, 20) ** tilt; return np.fft.irfft(m * np.exp(2j * math.pi * r.random(len(F))), n)
def engine(rpm, load, sd):
    cyc = 60; f0 = rpm / 120; n = int(round(SR * cyc / f0)); t = np.arange(n) / n * cyc; r = np.random.default_rng(sd); x = np.zeros(n)
    for h_ in range(1, 90):
        f = h_ * f0; a = (1.0 if h_ % 4 == 0 else .26 if h_ % 2 == 0 else .07) / (1 + (f / (340 if not load else 620)) ** 1.35) * (1 + 1.1 * math.exp(-((f - 145) / 70) ** 2) + .7 * load * math.exp(-((f - 420) / 160) ** 2)); x += a * np.sin(2 * math.pi * h_ * t + r.uniform(0, 6.28) + .10 * np.sin(2 * math.pi * t / cyc * 7))
    ph = (t * 4) % 1; puff = np.exp(-ph * 5); F = np.fft.rfftfreq(n, 1 / SR); ns = np.fft.irfft(np.where((F > 250) & (F < 5200), 1 / np.maximum(F, 50) ** .6, 0) * np.exp(2j * math.pi * r.random(len(F))), n); ns /= ns.std(); return np.tanh((x / x.std() + ns * puff * (.30 + .30 * load)) * (.55 + .4 * load))
wav('motor_leve', engine(2000, 0, 1)); wav('motor_carga', engine(3000, 1, 2)); wav('rolamento', loopnoise(4, 60, 1800, 3, -.7)); wav('vento', loopnoise(5, 80, 5000, 4, -.8)); sq = loopnoise(3, 700, 2600, 5, -.3); T = np.arange(len(sq)) / SR; F3 = np.round(np.array([870, 1130, 1740]) * 3) / 3; wav('chiar', sq / sq.std() * .5 + sum(np.sin(2 * math.pi * f * T + 1.5 * np.sin(2 * math.pi * 7 * T)) for f in F3) * .55)
n = int(.5 * SR); e = np.arange(n) / SR; wav('embate', loopnoise(.5, 40, 3000, 6, -.6) / .001 * np.exp(-e * 11)); n = int(.03 * SR); wav('pisca', np.sin(np.arange(n) / SR * 2 * math.pi * 2100) * np.exp(-np.arange(n) / SR * 220)); bd = loopnoise(6, 2500, 7000, 8, -.5); ch = np.zeros(len(bd)); r = np.random.default_rng(9)
for _ in range(38): s = int(r.integers(0, len(bd) - 9000)); L = int(r.integers(1500, 6000)); f = r.uniform(2600, 5200); tt = np.arange(L) / SR; ch[s:s + L] += np.sin(2 * math.pi * (f * tt + r.uniform(-9e3, 9e3) * tt ** 2)) * np.hanning(L) * r.uniform(.1, 1)
def sino(fs, T, q): t = np.arange(int(T * SR)) / SR; return sum(np.where(t >= d, np.sin(2 * math.pi * f * (t - d)) * np.exp(-np.maximum(t - d, 0) * q) + .3 * np.sin(4.02 * math.pi * f * (t - d)) * np.exp(-np.maximum(t - d, 0) * q * 1.8), 0) for f, d in fs)
wav('passagem', sino([(988, 0), (1319, .06)], .45, 11), .7); wav('premio', sino([(784, 0), (988, .08), (1175, .16), (1568, .24)], .9, 6.5), .7)
wav('campo', ch + bd / bd.std() * .035, .5); t = np.arange(int(1.0 * SR)) / SR; F = np.round(np.array([410, 512])); wav('buzina', sum(np.sign(np.sin(2 * math.pi * f * t)) * .4 + np.sin(2 * math.pi * f * t) for f in F), .6)
