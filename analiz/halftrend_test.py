"""halftrend_kurallari.md: python analiz/halftrend_test.py sahte|gercek|son"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import video_test as V
from video_kontrol import fake
from srtk.bars import atr, resample
from srtk.blind import SYMBOLS
from srtk.mt5_data import load


def halftrend(f, n=5):
    """everget'in HalfTrend'i: (yukari mi, cizgi)"""
    w = np.lib.stride_tricks.sliding_window_view; N = len(f.c); pad = lambda x: np.r_[np.full(n - 1, x[0]), x]
    H, L = pad(w(f.h, n).max(1)), pad(w(f.l, n).min(1)); hm, lm = pad(w(f.h, n).mean(1)), pad(w(f.l, n).mean(1))
    tr, nx, mxl, mnh = 0, 0, f.l[0], f.h[0]; up, dn = f.l[0], f.h[0]; T, X = np.zeros(N, bool), np.zeros(N)
    for i in range(1, N):
        old = tr
        if nx == 1:
            mxl = max(mxl, L[i])
            if hm[i] < mxl and f.c[i] < f.l[i - 1]: tr, nx, mnh = 1, 0, H[i]
        else:
            mnh = min(mnh, H[i])
            if lm[i] > mnh and f.c[i] > f.h[i - 1]: tr, nx, mxl = 0, 1, L[i]
        if tr == 0: up = dn if old == 1 else max(mxl, up)
        else: dn = up if old == 0 else min(mnh, dn)
        T[i], X[i] = tr == 0, up if tr == 0 else dn
    return T, X


def lrsi(c, g):
    a = b = d = e = c[0]; out = np.zeros(len(c))
    for i, p in enumerate(c.tolist()):
        a1, b1, d1 = a, b, d
        a = (1 - g) * p + g * a; b = -g * a + a1 + g * b; d_ = -g * b + b1 + g * d; e = -g * d_ + d1 + g * e; d = d_
        u = max(a - b, 0) + max(b - d, 0) + max(d - e, 0); v = max(b - a, 0) + max(d - b, 0) + max(e - d, 0)
        out[i] = 100 * u / (u + v) if u + v > 0 else 50
    return out


def job(arg):
    s, mode = arg; base, sp, out = load(s, "M1"), SYMBOLS[s].spread, []
    if mode != "son": base = base.cut(int(base.t.searchsorted(V.CUT)))
    if mode == "sahte": base = fake(base, 7 + sum(map(ord, s)))
    for side, m in (("L", base), ("S", base.mirrored())):
        f, g = resample(m, 3600), resample(m, 300); A = atr(f); T, X = halftrend(f)
        s1 = np.append(f.idx.searchsorted(np.arange(len(f.c))), len(m.t)); s5 = np.append(g.idx.searchsorted(np.arange(len(g.c))), len(m.t))
        for gam in (.5, .8):
            x = lrsi(f.c, gam)
            for q in np.flatnonzero((x[1:] > 20) & (x[:-1] <= 20) & T[1:] & (f.c[1:] > X[1:])) + 1:
                if q < 100 or q + 30 >= len(f.c) or (mode == "son" and m.t[s1[q]] < V.CUT): continue
                a = q - 1
                while a > 0 and x[a - 1] <= 20: a -= 1
                lo, now = int(g.idx[s1[a]]), int(g.idx[s1[q + 1]]); p = lo + int(g.l[lo:now].argmin()); low = float(g.l[p])
                end = min(now + 288, len(g.c) - 1); top = np.maximum.accumulate(g.h[p:end])[now - p - 1:-1]; lim = top - .5 * (top - low)
                l, c = g.l[now:end], g.c[now:end]; dead = V.first(l <= low); k = V.first((l <= lim) & (c > lim) & (top - low >= A[q]))
                if k is None or (dead is not None and dead <= k): continue
                i = int(s5[now + k + 1]); en = float(m.o[i])
                if en - low <= 3 * sp: continue
                for ext in (1.272, 1.618):
                    tg = low + ext * (float(top[k]) - low)
                    if tg > en: out.append((gam, ext, s, m.t[i], *V.run_trade(m, i, en, low, tg, 45, sp), (tg - en) / (en - low)))
    return out


if __name__ == "__main__":
    mode = sys.argv[1]
    with ProcessPoolExecutor(4) as ex: R = [x for r in ex.map(job, [(s, mode) for s in SYMBOLS]) for x in r]
    y22 = int(np.datetime64("2022-01-01", "s").astype("int64"))
    for gam in (.5, .8):
        for ext in (1.272, 1.618):
            B = [x for x in R if x[0] == gam and x[1] == ext]
            for n, x in (("24 parite", B), ("GBPJPY", [v for v in B if v[2] == "GBPJPY"]), ("GBPJPY 2022", [v for v in B if v[2] == "GBPJPY" and v[3] >= y22])):
                if len(x) < 10 or (mode == "sahte" and n != "24 parite"): continue
                a = V.stat(x); print(f"{mode} gamma {gam} hedef {ext} {n:<12}{a[0]:>6} islem net {a[1]:>6.3f} +-{a[2]:.3f} t={a[3]:>5.2f} | maliyetsiz {a[4]:>6.3f} | kazanan %{a[5]:.0f} | hedef ort {np.mean([v[6] for v in x]):.2f}R")
