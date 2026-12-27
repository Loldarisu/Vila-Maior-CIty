"""Tira de uma gravacao real em andamento os lacos por rotacao que som.gd usa.
uso: python tools/extrair_motor.py gravacao.wav CILINDROS RPM_MAX PASTA_SAIDA NOME [camadas...]
1) segue a rotacao pelas riscas do espectro (Viterbi); 2) acerta a fase pela ordem de explosao; 3) reamostra para rotacao constante;
4) escolhe, para cada camada, o melhor troco a acelerar e o melhor a largar o gas; 5) fecha o laco num numero inteiro de ciclos.
"""
import subprocess, sys, wave
import numpy as np
SR = 44100
def ler(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def seguir(x, cil, rmax, rmin=600, passo=.03):
    d = 8; n = 2048; f = np.fft.rfft(x); m = len(x) // d; y = np.fft.irfft(f[:m // 2 + 1], m); sr = SR / d; h = int(passo * sr); cand = np.geomspace(rmin, rmax, 420); T = []
    lev = []
    for i in range(0, m - n, h):
        q = y[i:i + n]; lev.append(q.std()); S = np.log(np.abs(np.fft.rfft(q * np.hanning(n), 8 * n)) + 1e-6); k = sr / (8 * n); L = lambda o: S[np.minimum((cand / 60 * o / k).round().astype(int), len(S) - 1)]
        e = cil / 2; fundo = np.median(S[:int(1800 / k)]); v = sum(w * (L(e * j) - .5 * (L(e * j - .25 * e) + L(e * j + .25 * e))) for j, w in [(1, 1.3), (2, 1.), (3, .7), (4, .4)]) + .12 * sum(L(o) - L(o + .25) for o in range(1, 13)); T.append(v + .25 * (L(e) - fundo))
    T = np.array(T); T -= T.mean(1, keepdims=True); N, C = T.shape; salto = 9; D = T[0].copy(); B = np.zeros((N, C), np.int16); w = np.arange(-salto, salto + 1)
    for t in range(1, N):
        Q = np.full((len(w), C), -1e9)
        for a, s in enumerate(w): Q[a, max(0, s):C + min(0, s)] = D[max(0, -s):C - max(0, s)] - .7 * abs(s)
        b = Q.argmax(0); B[t] = np.arange(C) - w[b]; D = Q[b, np.arange(C)] + T[t]
    p = np.zeros(N, int); p[-1] = D.argmax()
    for t in range(N - 1, 0, -1): p[t - 1] = B[t, p[t]]
    return (np.arange(N) * h + n / 2) / sr, cand[p], np.array(lev), T[np.arange(N), p]
def acertar(x, i0, i1, tt, rpm, cil):
    """volta o troco i0:i1 com fase (em voltas da cambota) por amostra"""
    r = np.interp(np.arange(i0, i1) / SR, tt, rpm); fase = np.cumsum(r / 60 / SR); e = cil / 2; z = x[i0:i1] * np.exp(-2j * np.pi * fase * e); k = int(SR * .09); jan = np.hanning(k); z = np.convolve(z, jan / jan.sum(), 'same'); return fase + np.unwrap(np.angle(z)) / (2 * np.pi * e)
def laco(x, i0, i1, tt, rpm, cil, alvo, cruz=.22):
    fase = acertar(x, i0, i1, tt, rpm, cil); fase = np.maximum.accumulate(fase); porv = SR * 60 / alvo; a = np.ceil(fase[0] / 2) * 2; total = int((fase[-1] - a) // 2); k = int(np.ceil(cruz * alvo / 120)); ciclos = total - k
    if ciclos < 3: return None
    g = a + np.arange(int((ciclos + k) * 2 * porv)) / porv; pos = np.interp(g, fase, np.arange(i0, i1)); y = np.interp(pos, np.arange(len(x)), x); n = round(ciclos * 2 * porv); c = len(y) - n; t = np.linspace(0, np.pi / 2, c); o = y[:n].copy(); o[:c] = y[:c] * np.sin(t) + y[n:n + c] * np.cos(t)
    env = np.sqrt(np.convolve(np.r_[o[-4096:], o, o[:4096]] ** 2, np.ones(8192) / 8192, 'same'))[4096:-4096]; return o * (np.median(env) / np.maximum(env, 1e-6)) ** .8      # volume constante ao longo do laco
def guardar(sai, nome, alvo, modo, y):
    t = min(max((alvo - 800) / 5000, 0), 1); y = np.tanh(y / y.std() * .12); y *= (.095 + .055 * t if modo == 'ac' else .036 + .020 * t) / y.std()      # mesmos niveis dos motores gerados
    with wave.open(f'{sai}/motor_{nome}_{alvo}_{modo}.wav', 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
if __name__ == '__main__':
    f, cil, rmax, sai, nome = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]; camadas = [int(a) for a in sys.argv[6:]] or [800, 1250, 1800, 2500, 3400, 4500, 5800, 7300]
    x = ler(f); X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); x = np.fft.irfft(X * (fr / 38) ** 3 / np.sqrt(1 + (fr / 38) ** 6), len(x)); tt, rpm, lev, conf = seguir(x, cil, rmax); dt = tt[1] - tt[0]; dr = np.gradient(np.log(rpm), dt); dr = np.convolve(dr, np.ones(15) / 15, 'same')
    quebra = np.abs(np.gradient(np.log(rpm))) > .035; quebra = np.convolve(quebra, np.ones(17), 'same') > 0; forte = np.percentile(lev, 80)
    ult = {}
    for alvo in camadas:
        for modo in ('ac', 'sol'):
            m = []
            for dur in (2.4, 1.6, 1.0):
                w = int(dur / dt)
                for i in range(5, len(tt) - w - 5, 4):
                    r = rpm[i:i + w]; q = dr[i:i + w]
                    if r.min() < alvo * .62 or r.max() > alvo * 1.4 or r.max() / r.min() > 1.3 or quebra[i:i + w].any(): continue
                    s = q.mean(); L = lev[i:i + w]
                    if modo == 'ac' and (s < .02 or L.std() / L.mean() > .35) and alvo > 1000: continue
                    if modo == 'sol' and (s > -.01 or L.mean() > forte * .5) and alvo > 1000: continue
                    lv = np.log(L.mean() / np.median(lev)); m.append((conf[i:i + w].mean() * .5 + (1. if modo == 'ac' else -.7) * lv + dur * .5 - abs(np.log(np.median(r) / alvo)) * 5 - L.std() / L.mean() * (3 if modo == 'ac' else 9), i, i + w))
            if not m and modo in ult:      # sem troco bom: usa a camada anterior, acelerada
                r0, y0 = ult[modo]; n = round(len(y0) * r0 / alvo); y = np.interp(np.arange(n) * len(y0) / n, np.arange(len(y0) + 1), np.r_[y0, y0[0]]); print(alvo, modo, 'feito a partir da camada', r0); guardar(sai, nome, alvo, modo, y); continue
            if not m: print(alvo, modo, 'sem troco'); continue
            p, i, j = max(m); y = laco(x, int(tt[i] * SR), int(tt[j] * SR), tt, rpm, cil, alvo)
            if y is None: print(alvo, modo, 'curto'); continue
            print(f'{alvo:5d} {modo:3s} aos {tt[i]:6.1f} s, {len(y) / SR:.2f} s, rpm {rpm[i:j].min():.0f}-{rpm[i:j].max():.0f}, nivel {lev[i:j].mean():.3f}, confianca {conf[i:j].mean():.1f}')
            ult[modo] = (alvo, y); guardar(sai, nome, alvo, modo, y)
