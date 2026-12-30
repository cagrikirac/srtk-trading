"""reddit_kurallari.md: python analiz/reddit_test.py kontrol|sahte|gercek"""
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import video_test as V
from gercek_maliyet import cost, stat
from video_kontrol import fake
from srtk.bars import ema, ny_offset, resample
from srtk.blind import SYMBOLS
from srtk.mt5_data import load
FED = """2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13 2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11 2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15 2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14""".split()
FED = np.array(FED, "datetime64[D]").astype("int64")


def side(m, sp, out):
    mn = (m.t + ny_offset(m.t)) % 86400 // 60; N = len(m.t)
    def add(key, i, st, days, tps=(1., 2., 3.), tg=None):
        if i >= N or 1005 <= mn[i] < 1095: return
        en = float(m.o[i])
        if en - st <= 3 * sp: return
        for r in tps: out.append(((*key, r), m.t[i], *V.run_trade(m, i, en, st, en + r * (en - st) if tg is None else tg, days, sp, 0)))
    ends = lambda f: np.append(f.idx.searchsorted(np.arange(1, len(f.c))), N)   # sonraki mumun ilk dakikasi
    # EMA100
    H, f = resample(m, 3600), resample(m, 300); up = H.c > ema(H.c, 100); up[:100] = False
    e = ends(f); b = f.c < ema(f.c, 20); x = np.flatnonzero(b[:-1] & ~b[1:]) + 1; nb = np.flatnonzero(~b)
    for k in x:
        if e[k] >= N: continue
        h = H.idx[e[k]] - 1; q = nb.searchsorted(k)
        if h < 0 or not up[h] or q == 0: continue
        add(("EMA100",), int(e[k]), float(f.l[nb[q - 1] + 1:k + 1].min()), 1)
    # PARABOL, long aynasi: 5+ kirmizi, sonra yutan yesil
    red = m.c < m.o; run = np.zeros(N, int); z = np.flatnonzero(~red); last = np.full(N, -1); last[z] = z; last = np.maximum.accumulate(last); run = np.arange(N) - last
    cs = np.r_[0, np.cumsum(m.h - m.l)]; j = np.flatnonzero((run[:-1] >= 5) & ~red[1:] & (m.o[1:] <= m.c[:-1]) & (m.c[1:] >= m.o[:-1])) + 1
    for i in j[j > 100]:
        a = i - run[i - 1]
        if a > 60 and m.o[a] - m.c[i - 1] >= 5 * (cs[a] - cs[a - 60]) / 60: add(("PARABOL",), int(i) + 1, float(m.l[a:i + 1].min()), .25)
    # RSI
    g = resample(m, 120); x = V.rsi(g.c); e = ends(g); gr = np.flatnonzero(g.c > g.o)
    for th in (10, 15):
        done = -1
        for k in np.flatnonzero(x <= th):
            if k <= done or k < 50: continue
            q = gr.searchsorted(k + 1)
            if q == len(gr): break
            done = gr[q]; add(("RSI", th), int(e[done]), float(g.l[k:done + 1].min()), .25)
    # COKUS
    w = np.lib.stride_tricks.sliding_window_view; hi = np.r_[f.h[:23], w(f.h, 24).max(1)]; lo = np.r_[f.l[:23], w(f.l, 24).min(1)]
    e = ends(f); two = (hi - lo)[::24]; med = np.full(len(f.c), np.inf)
    for q in range(240, len(two)): med[q * 24 + 1:q * 24 + 25] = np.median(two[q - 239:q + 1])
    gr = np.flatnonzero(f.c > f.o)
    for K in (3, 4, 5):
        done = -1
        for k in np.flatnonzero(hi - f.l >= K * med):
            if k <= done: continue
            q = gr.searchsorted(k + 1)
            if q == len(gr): break
            s = gr[q]
            if e[s] >= N: break
            done = s + 288; L = float(f.l[max(k - 23, 0):s + 1].min()); tg = (float(hi[k]) + L) / 2; en = float(m.o[e[s]])
            if tg > en: add(("COKUS", K), int(e[s]), 2 * en - tg, 1, ("yari",), tg)


def fomc(b, sp, out):
    lt = b.t + ny_offset(b.t)
    for nm, D in (("FAIZ", FED), ("TUTANAK", FED + 21)):
        for d in D:
            a, i, z = lt.searchsorted(d * 86400 + np.array([840, 870, 960]) * 60)
            if i - a < 25 or z - i < 80: continue
            mv = b.o[i] - b.o[a]
            if abs(mv) <= 3 * sp: continue
            r = -np.sign(mv) * (b.c[z - 1] - b.o[i]) / abs(mv); out.append((("FOMC", nm), b.t[i], r - sp / abs(mv), r))


def job(a):
    s, mode = a; b = load(s, "M1"); sp = cost(s)[0]; n = int(b.t.searchsorted(V.CUT)); b = b.cut(n - int(mode[1:]) if mode[0] == "k" else n); out = []
    if mode == "sahte": b = fake(b, 91 + sum(map(ord, s)))
    for m in (b, b.mirrored()): side(m, sp, out)
    fomc(b, sp, out); return [(k, s, t, r, g) for k, t, r, g in out]


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "kontrol":
        with ProcessPoolExecutor(4) as ex: A = list(ex.map(job, [(s, k) for s in ("EURUSD", "XAUUSD") for k in ("k0", "k200123")]))
        for n in (0, 2):
            T = load(A[n][0][1], "M1").t; z = T[T.searchsorted(V.CUT) - 200123 - 4000]; p, q = ({x for x in A[n + d] if x[2] < z} for d in (0, 1)); print(A[n][0][1], len(p), "islem, fark", len(p ^ q))
        b = load("EURUSD", "M1"); lt = b.t + ny_offset(b.t); at = lambda d: lt.searchsorted(d * 86400 + 840 * 60)
        for nm, D in (("FAIZ", FED), ("TUTANAK", FED + 21)):
            y = [(b.h[at(d):at(d) + 5].max() - b.l[at(d):at(d) + 5].min()) / np.median([b.h[at(d + k):at(d + k) + 5].max() - b.l[at(d + k):at(d + k) + 5].min() for k in (-9, -8, -6, 5, 6, 8)]) for d in D if d * 86400 > b.t[0] + 1e6]
            print(nm, len(y), "gun, 14:00 oynakligi normalin kati:", np.round(y, 1))
        sys.exit()
    with ProcessPoolExecutor(6) as ex: R = [x for r in ex.map(job, [(s, mode) for s in SYMBOLS]) for x in r]
    G = defaultdict(list)
    for x in R: G[x[0]].append(x)
    main = {("EMA100", 2.), ("PARABOL", 2.), ("RSI", 10, 2.), ("COKUS", 4, "yari"), ("FOMC", "FAIZ"), ("FOMC", "TUTANAK")}; print(mode)
    for k in sorted(G, key=lambda k: (k not in main, str(k))):
        a = stat(G[k]); print(f"{'ASIL' if k in main else 'yan ':<5}{' '.join(map(str, k)):<18}{a[0]:>7} islem net {a[1]:>6.3f} t={a[3]:>6.2f} | maliyetsiz {a[4]:>6.3f} +-{a[2]:.3f}{'  GECTI' if k in main and a[1] > 0 and a[3] > 2 else ''}")
