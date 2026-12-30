"""tarama_kurallari.md: python analiz/tarama.py [son]  (son: yalnizca gecenlerin 2023+ sonucu)"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from srtk.bars import ema
from trend_test import SP, YEARLY, atr14, bars12

u = lambda s: int(np.datetime64(s, "s").astype("int64"))
C1, C2 = u("2019-01-01"), u("2023-01-01")


def roll(x, n, fn):  # onceki n mum (bugun haric)
    out = np.full(len(x), np.nan)
    out[n:] = fn(np.lib.stride_tricks.sliding_window_view(x, n)[:-1], axis=1)
    return out


def shift(x, n):
    return np.r_[np.full(n, np.nan), x[:-n]]


def features(s):
    t, o, h, l, c = bars12(s)
    a, e20, e100 = atr14(h, l, c), ema(c, 20), ema(c, 100)
    z = (c - e20) / a
    F = [z, (e20 - e100) / a] + [(c - shift(c, n)) / (a * n ** .5) for n in (1, 3, 10, 20, 60, 120)] + [atr14(h, l, c) / ema(a, 100) - 1]
    return t, o, h, l, c, a, e20, e100, z, np.nan_to_num(np.array(F).T)


def signals(s, w):
    t, o, h, l, c, a, e20, e100, z, F = features(s)
    tr = np.sign(c - e100); S = {}
    for k in (1, 2, 3):
        d = np.where(z > k, -1, np.where(z < -k, 1, 0))
        for n, g in (("", d), (" trendle", np.where(d == tr, d, 0)), (" trende ters", np.where(d == -tr, d, 0))):
            for H in (2, 6, 14): S[f"donus {k}ATR{n} {H}m"] = (g, H)
    dc = np.r_[0, np.sign(np.diff(c))]
    for n in (3, 5):
        run = np.array([dc[max(i - n + 1, 0):i + 1].sum() for i in range(len(c))])
        for H in (2, 6, 14): S[f"trendde {n} ters kapanis {H}m"] = (np.where((run == -n) & (tr > 0), 1, np.where((run == n) & (tr < 0), -1, 0)), H)
    for n in (20, 55, 120):
        b = np.where(c > roll(h, n, np.max), 1, np.where(c < roll(l, n, np.min), -1, 0))
        for H in (6, 14, 40): S[f"kirilim {n} {H}m"] = (b, H); S[f"kirilim tersi {n} {H}m"] = (-b, H)
        if n == 20:
            q = (roll(h, 20, np.max) - roll(l, 20, np.min)) / a
            for lim in (4, 5):
                for H in (6, 14, 40): S[f"sikisma <{lim}ATR {H}m"] = (np.where(q < lim, b, 0), H)
    for n in (20, 60, 120, 250):
        m = np.nan_to_num(np.sign(c - shift(c, n)))
        for H in (14, 40): S[f"momentum {n} {H}m"] = (m, H); S[f"momentum tersi {n} {H}m"] = (-m, H)
    if w is not None:
        p = (F - w[0]) / w[1] @ w[2]
        S["ridge modeli 6m"] = (np.where(p > w[3], 1, np.where(p < -w[3], -1, 0)), 6)
    return t, o, h, l, c, a, S


def job(arg):
    s, w = arg
    t, o, h, l, c, a, S = signals(s, w); out = {}
    for name, (g, H) in S.items():
        rows, i = [], 250
        idx = np.flatnonzero(g != 0)
        for i0 in idx:
            if i0 < i or i0 + 1 + H > len(c): continue
            d, j = g[i0], i0 + 1; en, R = o[j], 2 * a[i0]; st = en - d * R
            adv = l[j:j + H] if d > 0 else -h[j:j + H]
            k = np.flatnonzero(adv <= d * st)
            if len(k): x = j + k[0]; ex = min(st, o[x]) if d > 0 else max(st, o[x])
            else: x = j + H - 1; ex = c[x]
            rows.append((t[j], (d * (ex - en) - SP[s] - en * YEARLY * (t[x] - t[j] + 43200) / 31536000) / R)); i = x
        out[name] = np.array(rows).reshape(-1, 2)
    d = np.load(f"data/{s}_H4.npz"); tt, oo, cc = d["t"], d["o"], d["c"]
    A = np.interp(tt, t, a); slot = (tt % 86400) // 14400; gun = {}
    for q in range(6):
        k = np.flatnonzero(slot == q); k = k[k > 600]
        for sd in (1, -1): gun[f"{s} dilim {q * 4:02d}-{q * 4 + 4:02d} {'long' if sd > 0 else 'short'}"] = np.c_[tt[k], (sd * (cc[k] - oo[k]) - SP[s]) / (2 * A[k])]
    return s, out, gun


def stat(x, a, b):
    x = x[(x[:, 0] >= a) & (x[:, 0] < b)]
    if len(x) < 30: return len(x), 0., 0.
    m = x[:, 1].mean(); k = (x[:, 0] // (30.4 * 86400)).astype(int); k -= k.min()
    e = np.bincount(k, x[:, 1] - m); return len(x), m, m / ((e ** 2).sum() ** .5 / len(x))


def train():
    X, Y = [], []
    for s in SP:
        t, o, h, l, c, a, *_, F = features(s); i = np.arange(250, len(c) - 7); i = i[t[i + 7] < C1]
        X.append(F[i]); Y.append((c[i + 6] - o[i + 1]) / a[i])
    X, Y = np.concatenate(X), np.concatenate(Y); mu, sd = X.mean(0), X.std(0); Z = (X - mu) / sd
    b = np.linalg.solve(Z.T @ Z + .01 * len(Z) * np.eye(Z.shape[1]), Z.T @ np.clip(Y, -5, 5))
    return mu, sd, b, np.quantile(np.abs(Z @ b), .8)


if __name__ == "__main__":
    w = train()
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(job, [(s, w) for s in SP]))
    T = {}
    for name in R[0][1]:
        for g, q in (("hepsi", lambda s: True), ("doviz", lambda s: s[0] != "X"), ("metal", lambda s: s[0] == "X")):
            T[f"{name} | {g}"] = (np.concatenate([o[name] for s, o, _ in R if q(s)]), 2.5)
    for _, _, g in R: T.update({k: (v, 3.5) for k, v in g.items()})
    r = [(k, stat(v, 0, C1), stat(v, C1, C2), lim) for k, (v, lim) in T.items()]
    p1 = [x for x in r if x[1][2] > x[3]]; p2 = [x for x in p1 if x[2][2] > 2]
    f = lambda v: f"{v[0]:>5} islem {v[1]:>6.3f}R t={v[2]:>5.2f}"
    print(f"aday {len(r)}, bulmayi gecen {len(p1)}, dogrulamayi da gecen {len(p2)}")
    if sys.argv[1:] == ["son"]:
        for x in p2: print(f"{x[0]:<42} SON SINAV {f(stat(T[x[0]][0], C2, 1e12))}")
    else:
        for x in sorted(p1, key=lambda x: -x[1][2])[:25]: print(f"{x[0]:<42} {f(x[1])} | {f(x[2])} {'GECTI' if x in p2 else ''}")
        print("--- bulmada en iyi 12")
        for x in sorted(r, key=lambda x: -x[1][2])[:12]: print(f"{x[0]:<42} {f(x[1])} | {f(x[2])}")
        print("model:", *[f"{k} {f(a)} | {f(b)}" for k, a, b, _ in r if "ridge" in k], sep="\n  ")
