"""gpt3_kurallari.md: python analiz/gpt3_test.py sahte|gercek"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import video_test as V
from gercek_maliyet import cost, stat
from video_kontrol import fake
from saat_test import uk_offset
from srtk.bars import ny_offset
from srtk.blind import SYMBOLS
from srtk.mt5_data import load
TP = (1., 1.5, 2., 3.)


def orb(b, b2, D, at, sp, ses, op, out):
    z = at(16); nz = at(14)
    for X in (5, 15, 30, 60):
        a, e = at(op), at(op + X / 60)
        for i0, i1, last, end in zip(a, e, nz, z):
            if i1 - i0 < .6 * X or end - i1 < 200: continue
            hi, lo = float(b.h[i0:i1].max()), float(b.l[i0:i1].min()); k = np.flatnonzero(np.diff(b.t[i1 - 1:last + 1] // 300)) + i1 - 1; k = k[k >= i1]; w = (b.c[k] > hi).astype(int) - (b.c[k] < lo)
            for cf in (1, 2):
                q = np.flatnonzero(w if cf == 1 else (w[1:] * (w[1:] == w[:-1])))
                if not len(q): continue
                j = q[0] + cf - 1; i = int(k[j]) + 1; d = w[j]; m = b if d > 0 else b2; en = float(m.o[i]); st = lo if d > 0 else -hi
                if en - st <= 3 * sp: continue
                mc = m.cut(end)
                for r in TP: out.append((("ORB", ses, X, cf, r), None, b.t[i], *V.run_trade(mc, i, en, st, en + r * (en - st), 1, sp, 0)))


def sr(b, s, ny, D, at, sp, step, rng, out):
    d0 = ny.searchsorted((D * 86400 - 7 * 3600)); d1 = at(17); H1 = np.flatnonzero(np.diff(ny // 3600)) + 1; hs = np.r_[0, H1]; hl = np.minimum.reduceat(b.l, hs); hp = -hl
    piv = V.pivots(hp); pe = np.r_[hs[1:], len(b.t)][np.minimum(piv + 3, len(hs) - 1)]   # pivotun onaylandigi dakika
    days = [(float(b.h[x:y].max()), float(b.l[x:y].min()), float(b.c[y - 1])) if y - x > 600 else None for x, y in zip(d0, d1)]; wk = (D + 3) // 7
    lows = {}
    for w, d in zip(wk, days):
        if d: lows[w] = min(lows.get(w, 1e18), d[1])
    for n in range(1, len(D)):
        x, y = int(d0[n]), int(d1[n]); p = days[n - 1]
        if y - x < 600 or p is None: continue
        L = {"ONCEKI GUN": p[1], "PIVOT": sum(p) / 3, "YUVARLAK": np.floor(b.o[x] / step) * step, "RASTGELE": p[1] + rng.choice([-1, 1]) * rng.uniform(.15, .5) * (p[0] - p[1])}
        if wk[n] - 1 in lows: L["ONCEKI HAFTA"] = lows[wk[n] - 1]
        q = pe.searchsorted(x, "right") - 1
        if q >= 0: L["1S DIP"] = float(hl[piv[q]])
        cs = np.r_[x, np.flatnonzero(np.diff(b.t[x:y] // 900)) + x + 1]; lo = np.minimum.reduceat(b.l[:y], cs); hi = np.maximum.reduceat(b.h[:y], cs); ce = np.r_[cs[1:], y]; c = b.c[ce - 1]; mc = b.cut(y)
        for nm, v in L.items():
            pc = np.r_[b.o[x], c[:-1]]; st = np.flatnonzero((pc > v) & (lo < v)); done = -1
            for a in st:
                if a <= done: continue
                g = np.flatnonzero(c[a:a + 4] > v); done = a + 3
                if not len(g): continue
                g = a + g[0]; done = g
                if g + 1 >= len(cs) - 4: break
                k = V.first(b.h[cs[g + 1]:ce[g + 1]] > hi[g])
                if k is None: continue
                i = int(cs[g + 1]) + k; en = max(float(hi[g]), float(b.o[i])); sl = float(lo[a:g + 1].min())
                if k: sl0 = float(b.l[cs[g + 1]:i].min()); 
                if k and sl0 <= sl: continue   # girmeden dibi kirdi
                if en - sl <= 3 * sp: continue
                for r in (1., 2., 3.): out.append((("SR", nm, r), None, b.t[i], *V.run_trade(mc, i, en, sl, en + r * (en - sl), 1, sp, 0)))
                break


def im(b, at, sp, ses, op, out):
    A = [at(h) for h in (op, op + .5, 15.5, 16)]; ok = (A[1] - A[0] > 20) & (A[3] - A[2] > 20) & (A[3] < len(b.t)); A = [x[ok] for x in A]
    f = b.c[A[1] - 1] - b.o[A[0]]; g = b.c[A[3] - 1] - b.o[A[2]]
    for i in range(60, len(f)):
        R = np.abs(g[i - 20:i]).mean()
        if f[i] == 0 or R == 0: continue
        r = np.sign(f[i]) * g[i] / R; v = (r - sp / R, r); out.append((("IM", ses, "hepsi"), None, b.t[A[2][i]], *v))
        if abs(f[i]) > np.median(np.abs(f[i - 60:i])): out.append((("IM", ses, "hareketli"), None, b.t[A[2][i]], *v))


def job(a):
    s, mode = a; b = load(s, "M1"); sp = cost(s)[0]; b = b.cut(int(b.t.searchsorted(V.CUT))); out = []
    if mode == "sahte": b = fake(b, 77 + sum(map(ord, s)))
    b2 = b.mirrored(); step = 50. if s == "XAUUSD" else 1. if "JPY" in s or s == "XAGUSD" else .01
    for ses, off, op in (("LONDRA", uk_offset, 8), ("NEWYORK", ny_offset, 9.5)):
        lt = b.t + off(b.t); D = np.unique(lt // 86400); D = D[(D + 3) % 7 < 5]; at = lambda h, lt=lt, D=D: lt.searchsorted(D * 86400 + int(round(h * 3600)))
        orb(b, b2, D, at, sp, ses, op, out); im(b, at, sp, ses, op, out)
    for k, m in enumerate((b, b2)): sr(m, s, lt, D, at, sp, step, np.random.default_rng(k + sum(map(ord, s))), out)
    return [(x[0], s, *x[2:]) for x in out]


if __name__ == "__main__":
    mode = sys.argv[1]; from collections import defaultdict
    with ProcessPoolExecutor(4) as ex: R = [x for r in ex.map(job, [(s, mode) for s in SYMBOLS]) for x in r]
    G = defaultdict(list)
    for x in R: G[x[0]].append(x)
    def show(n, x): a = stat(x); print(f"  {n:<34}{a[0]:>6} islem net {a[1]:>6.3f} t={a[3]:>6.2f} | maliyetsiz {a[4]:>6.3f} +-{a[2]:.3f} | artida %{100 * np.mean([v[3] > 0 for v in x]):.0f}")
    main = [("ORB", "LONDRA", 30, 1, 2.), ("ORB", "NEWYORK", 30, 1, 2.), ("SR", "ONCEKI GUN", 2.), ("IM", "LONDRA", "hepsi"), ("IM", "NEWYORK", "hepsi")]
    print(mode, "ASIL")
    for k in main:
        show(" ".join(map(str, k)), G[k])
        if mode != "sahte": show("   yalniz XAUUSD", [x for x in G[k] if x[1] == "XAUUSD"])
    print("YAN"); [show(" ".join(map(str, k)), G[k]) for k in sorted((k for k in G if k[0] == "IM" and k[2] != "hepsi" or k[0] == "SR"), key=str)]
    for ses in ("LONDRA", "NEWYORK"):
        K = [k for k in G if k[0] == "ORB" and k[1] == ses]; A = [(stat(G[k]), k) for k in K]; best = max(A, key=lambda a: a[0][1]); print("ORB izgara", ses, "net artida", sum(a[0][1] > 0 for a in A), "/", len(A), "brut artida", sum(a[0][4] > 0 for a in A), "en iyi", best[1][2:], round(best[0][1], 3), "t", round(best[0][3], 2))
        X = [(stat([x for x in G[k] if x[1] == "XAUUSD"]), k) for k in K]; best = max(X, key=lambda a: a[0][1]); print("   XAUUSD net artida", sum(a[0][1] > 0 for a in X), "/", len(X), "en iyi", best[1][2:], round(best[0][1], 3), "t", round(best[0][3], 2))
