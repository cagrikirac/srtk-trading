"""cot_kurallari.md: python analiz/cot_test.py sahte|gercek|son"""
import sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from cot_oku import read
from srtk.bars import Minutes
from srtk.blind import SYMBOLS
S = lambda x: int(np.datetime64(x, "s").astype("int64")); DAY = 86400; CUT = S("2023-01-01")
PAIR = {"EUR": "EURUSD", "GBP": "GBPUSD", "JPY": "USDJPY", "AUD": "AUDUSD", "CAD": "USDCAD", "CHF": "USDCHF", "NZD": "NZDUSD", "XAU": "XAUUSD", "XAG": "XAGUSD"}
LATE = ((S("2018-12-18"), S("2019-03-05")), (S("2025-09-30"), S("2025-12-31")))


def flip(m, seed):
    s = np.random.default_rng(seed).choice([-1., 1.], len(m.t)); pc = np.r_[m.o[0], m.c[:-1]]
    r = lambda x: np.log(x / pc) * s; p = np.log(m.c[0]) + np.cumsum(r(m.c)); q = np.r_[np.log(m.c[0]), p[:-1]]
    a, b = q + r(m.h), q + r(m.l); return Minutes(m.t, np.exp(q + r(m.o)), np.exp(np.maximum(a, b)), np.exp(np.minimum(a, b)), np.exp(p))


def place(x, n):
    w = np.lib.stride_tricks.sliding_window_view(x, n); lo, hi = w.min(1), w.max(1)
    return np.r_[np.full(n - 1, 50.), 100 * (x[n - 1:] - lo) / np.maximum(hi - lo, 1e-9)]


def trade(m, i, atr, side, sp):
    """i gunu acilisinda giris; ayni gunde stop once"""
    o, h, l, c = (m.o, m.h, m.l, m.c) if side > 0 else (-m.o, -m.l, -m.h, -m.c)
    en, R = o[i], 3 * atr; st, tg = en - R, en + 2 * R; end = min(i + 40, len(c)); r, x = None, end - 1
    for q in range(i, end):
        if l[q] <= st: r, x = (min(st, o[q]) - en) / R, q; break
        if h[q] >= tg: r, x = (max(tg, o[q]) - en) / R if q > i else 2., q; break
    if r is None: r = (c[end - 1] - en) / R
    return x, r - (sp + abs(en) * .02 * (m.t[x] - m.t[i]) / 31536000) / R, r


def run(mode, seed=0):
    C, out = read(), []
    for k, a in C.items():
        z = np.load(Path(__file__).parent.parent / "data" / f"{PAIR[k]}_D1.npz"); m = Minutes(*(z[f] for f in "tohlc"))
        if mode != "son":
            m = m.cut(int(m.t.searchsorted(CUT))); a = a[a[:, 0] + 7 * DAY < m.t[-1]]
        if mode == "sahte": m = flip(m, seed * 100 + len(k) + sum(map(ord, k)))
        inv = -1 if PAIR[k].startswith("USD") else 1; sp = SYMBOLS[PAIR[k]].spread
        pc = np.r_[m.c[0], m.c[:-1]]; tr = np.maximum(m.h, pc) - np.minimum(m.l, pc); atr = np.r_[np.full(14, np.nan), np.lib.stride_tricks.sliding_window_view(tr, 14).mean(1)[:-1]]   # yalniz onceki gunler
        ent = m.t.searchsorted(a[:, 0] + 7 * DAY); ok = np.array([not any(x <= t <= y for x, y in LATE) for t in a[:, 0]]) & (ent < len(m.t))
        sig = {}
        for g, col, s in (("TICARI", 1, 1), ("KUCUK", 3, -1)):
            for n in (26, 52, 104, 156):
                p = place(a[:, col], n); sig[g, n] = np.where(ok, s * ((p >= 90).astype(int) - (p <= 10)), 0)
        done = {}   # gecmis ornekler: (sonuclandigi gun, 8 haftalik getiri)
        for key, d in sig.items():
            for dr in (1, -1):
                L, last = [], -99
                for w in np.flatnonzero(d == dr):
                    e = ent[w]
                    if w - last >= 8 and e + 40 < len(m.t): L.append((e + 40, dr * inv * np.log(m.c[e + 40] / m.o[e]))); last = w
                done[key, dr] = np.array(L).reshape(-1, 2)
        for name in ("TICARI 52", "TICARI 156", "KUCUK 52", "KUCUK 156", "TAM"):
            free = -1
            for w in range(len(a)):
                i = ent[w]
                if not ok[w] or i <= free or i < 20: continue
                if name == "TAM":
                    best = (0, 0)
                    for key, d in sig.items():
                        if d[w]:
                            L = done[key, d[w]]; v = L[L[:, 0] < i, 1]
                            if len(v) >= 6 and (v > 0).mean() >= .6 and v.mean() > 0: best = max(best, ((v > 0).mean(), int(d[w])))
                    s = best[1]
                else: g, n = name.split(); s = sig[g, int(n)][w]
                if not s: continue
                free, net, raw = trade(m, i, atr[i], s * inv, sp)
                if mode != "son" or m.t[i] >= CUT: out.append((name, k, s, m.t[i], net, raw))
    return out


def stat(x):
    r, g = np.array([v[4] for v in x]), np.array([v[5] for v in x]); k = np.array([v[3] for v in x]) // (91 * DAY); k = (k - k.min()).astype(int)
    se = (np.bincount(k, r - r.mean()) ** 2).sum() ** .5 / len(r); return len(r), r.mean(), se, r.mean() / se, g.mean(), 100 * (r > 0).mean()


def line(n, x):
    if len(x) < 10: print(f"{n:<22}{len(x)} islem"); return
    a = stat(x); print(f"{n:<22}{a[0]:>5} islem net {a[1]:>6.3f} +-{a[2]:.3f} t={a[3]:>5.2f} | maliyetsiz {a[4]:>6.3f} | kazanan %{a[5]:.0f}")


if __name__ == "__main__":
    mode = sys.argv[1]; names = ("TICARI 52", "TICARI 156", "KUCUK 52", "KUCUK 156", "TAM")
    if mode == "sahte":
        R = [x for s in range(20) for x in run(mode, s)]
        for n in names: x = [v for v in R if v[0] == n]; print(f"sahte {n:<12}{len(x):>6} islem maliyetsiz {np.mean([v[5] for v in x]):.3f} +-{np.std([v[5] for v in x]) / len(x) ** .5:.3f}")
    else:
        R = run(mode)
        for n in sys.argv[2:] or names:
            x = [v for v in R if v[0] == n]; line(f"{mode} {n}", x)
            for t, f in (("metal", lambda v: v[1][0] == "X"), ("doviz", lambda v: v[1][0] != "X"), ("long", lambda v: v[2] > 0), ("short", lambda v: v[2] < 0)): line("    " + t, [v for v in x if f(v)])
