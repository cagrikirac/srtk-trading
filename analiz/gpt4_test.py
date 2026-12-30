"""gpt4_kurallari.md: python analiz/gpt4_test.py kontrol | D1 | H4"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from gercek_maliyet import cost
ROOT = Path(__file__).parent.parent
SYMS = ("EURUSD", "GBPUSD", "USDJPY", "AUDUSD")
ts = lambda d: int(np.datetime64(d, "s").astype("int64"))
VAL, OOS = ts("2019-04-15"), ts("2023-02-20")
GRID = [("A", n) for n in (100, 120, 150, 180, 200)] + [("B", n, d, f) for f in (0, 1) for n in (15, 20, 25, 30) for d in (1.5, 2., 2.5)] \
    + [("C", n, k) for n in (10, 20, 30, 55) for k in (1.5, 2., 2.5, 3.)] + [("D", x) for x in (.25, .5, .75, 1., 1.5, 2.)]
MAIN = [("A", 150), ("B", 20, 2., 0), ("B", 20, 2., 1), ("C", 20, 2.), ("D", 1.)]


def bars(s, tf):
    z = np.load(ROOT / "data" / f"{s}_{tf}.npz"); q = z["t"] < OOS
    return [z[k][q] for k in "tohlc"]


def win(x, n): return np.lib.stride_tricks.sliding_window_view(x, n)
def lag(n, v): return np.r_[np.full(n - 1, np.nan), v]
def sma(x, n): return lag(n, win(x, n).mean(1))


def signals(p, o, h, l, c):
    """want: A/D icin istenen yon; B/C icin giris yonu. Yalniz i ve oncesi."""
    n = len(c); g = p[0]; s = np.zeros(n, int); tp = np.full(n, np.nan)
    if g == "A": m = sma(c, p[1]); s = np.where(c > m, 1, np.where(c < m, -1, 0))
    if g == "B":
        m = sma(c, p[1]); sd = lag(p[1], win(c, p[1]).std(1)); up, lo = m + p[2] * sd, m - p[2] * sd; tp = m
        s[1:] = np.where((c[:-1] < lo[:-1]) & (c[1:] > lo[1:]), 1, np.where((c[:-1] > up[:-1]) & (c[1:] < up[1:]), -1, 0))
        if p[3]: f = sma(c, 200); s = np.where(((s > 0) & (c > f)) | ((s < 0) & (c < f)), s, 0)
    if g == "C":
        N = p[1]; H = np.r_[np.full(N, np.nan), win(h, N).max(1)[:-1]]; L = np.r_[np.full(N, np.nan), win(l, N).min(1)[:-1]]
        s = np.where(c > H, 1, np.where(c < L, -1, 0))
    if g == "D":
        d, lo, hi, x = 0, c[0], c[0], p[1] / 100
        for i, v in enumerate(c.tolist()):
            lo, hi = min(lo, v), max(hi, v)
            if d <= 0 and v >= lo * (1 + x): d, hi = 1, v
            elif d >= 0 and v <= hi * (1 - x): d, lo = -1, v
            s[i] = d
    return s, tp


def run(p, b, sp, carry):
    """islemler [giris i, cikis i, yon, net R, brut R], mum basina net R"""
    t, o, h, l, c = b; pc = np.r_[c[0], c[:-1]]; atr = sma(np.maximum(h, pc) - np.minimum(l, pc), 20)
    s, tp = signals(p, o, h, l, c); s[:200] = 0; n = len(c); S = s.tolist(); T, O, H, L, C, A = (x.tolist() for x in (t, o, h, l, c, atr)); G = p[0]
    out, pnl, d = [], np.zeros(n), 0
    def close(i, x):
        nonlocal d
        g = d * (x - en) / R; hold = carry * en * (T[i] - T[e]) / 31557600 / R; out.append((e, i, d, g - sp / R - hold, g)); pnl[i] += d * (x - last) / R - hold; d = 0
    for i in range(201, n):
        w = S[i - 1]
        if G in "AD" and d and w and w != d: close(i, O[i])
        if not d and w:
            a = A[i - 1]; en = O[i]
            if G in "AD": R, st, tg = 2 * a, None, None
            elif G == "C": R = p[2] * a; st, tg, best = en - w * R, None, en
            else: st = (L[i - 1] if w > 0 else H[i - 1]) - w * .1 * a; R = w * (en - st); tg = tp[i - 1]
            if R > 0 and (tg is None or w * (tg - en) > 0): d, e, last = w, i, en; pnl[i] -= sp / R
        if not d: continue
        if st is not None:
            if d * (O[i] - st) <= 0: close(i, O[i]); continue
            if (L[i] <= st) if d > 0 else (H[i] >= st): close(i, st); continue
            if tg is not None and ((H[i] >= tg) if d > 0 else (L[i] <= tg)): close(i, tg if d * (O[i] - tg) <= 0 else O[i]); continue
            if G == "C": best = max(best, H[i]) if d > 0 else min(best, L[i]); st = max(st, best - p[2] * A[i]) if d > 0 else min(st, best + p[2] * A[i])
        pnl[i] += d * (C[i] - last) / R; last = C[i]
    if d: close(n - 1, C[-1])
    return out, pnl


def fake(b, seed, trend=0.):
    t, o, h, l, c = b; rng = np.random.default_rng(seed); pc = np.r_[o[0], c[:-1]]; f = rng.choice([-1., 1.], len(c)); O, H, L, K = (np.log(x / pc) * f for x in (o, h, l, c))
    H, L = np.maximum(H, L), np.minimum(H, L)
    if trend: k = np.repeat(rng.choice([-1., 1.], len(c) // 120 + 1), 120)[:len(c)] * trend * K.std(); H, L, K = H + np.maximum(k, 0), L + np.minimum(k, 0), K + k
    base = np.r_[0, np.cumsum(K)[:-1]] + np.log(o[0]); return [t] + [np.exp(base + x) for x in (O, H, L, K)]


def costs(s):
    sp, ca = cost(s); return sp + (.003 if "JPY" in s else .00003), ca


def job(a):
    s, tf, seed, trend = a; b = bars(s, tf); sp, ca = (0, 0) if seed else costs(s)
    if seed: b = fake(b, seed, trend)
    return a, b[0], {p: run(p, b, sp, ca) for p in GRID}


def merge(res, p, lo=0, hi=1 << 60):
    tr, M = [], {}
    for (s, *_), t, r in res:
        o, pn = r[p]; tr += [(s, t[x[0]], t[x[1]], *x[2:]) for x in o if lo <= t[x[0]] < hi]
        q = (t >= lo) & (t < hi); mo = t[q].astype("datetime64[s]").astype("datetime64[M]").astype(int)
        q2 = np.arange(len(t))[q] >= 201
        for k, v in zip(mo[q2], pn[q][q2]): M[k] = M.get(k, 0) + v
    m = np.array([M[k] for k in sorted(M)]); return tr, m, sorted(M)


def met(res, p, lo=0, hi=1 << 60):
    tr, m, _ = merge(res, p, lo, hi); r = np.array([x[4] for x in tr]); g = np.array([x[5] for x in tr]); w, z = r[r > 0], r[r <= 0]; m = m * .5
    e = np.cumsum(m); dd = (np.maximum.accumulate(np.r_[0, e])[1:] - e).max(); neg = (np.minimum(m, 0) ** 2).mean() ** .5
    return dict(n=len(r), net=r.mean(), brut=g.mean(), t=m.mean() / m.std(ddof=1) * len(m) ** .5, tot=e[-1], pf=w.sum() / -z.sum(), sh=m.mean() / m.std(ddof=1) * 12 ** .5, so=m.mean() / neg * 12 ** .5, dd=dd, win=100 * len(w) / len(r), wl=w.mean() / -z.mean(), gun=np.mean([(x[2] - x[1]) / 86400 for x in tr]), rec=e[-1] / dd)


if __name__ == "__main__":
    k = sys.argv[1]
    with ProcessPoolExecutor(6) as ex:
        if k == "kontrol":
            for tr in (0., .15):
                R = list(ex.map(job, [(s, "D1", j + 1, tr) for j in range(12 if not tr else 3) for s in SYMS])); print("sahte, maliyetsiz" if not tr else "yapay trend, maliyetsiz")
                for p in MAIN: x = np.array([y[4] for _, _, r in R for y in r[p][0]]); print(f"  {str(p):<20}{len(x):>6} islem {x.mean():+.3f}R +-{x.std() / len(x) ** .5:.3f}")
                if not tr: best = [max(met(R[4 * j:4 * j + 4], p)["t"] for p in GRID) for j in range(12)]; print("  sahtede 51 ayarin en iyi t'si:", np.round(sorted(best), 1))
            bad = 0
            for s in SYMS:
                b = bars(s, "D1")
                for p in GRID:
                    full = signals(p, *b[1:])[0]
                    for n in (900, 2100, 3300): bad += (signals(p, *[x[:n] for x in b[1:]])[0] != full[:n]).any()
            print("kesme testi: farkli cikan", bad, "/", len(GRID) * 12)
        else:
            R = list(ex.map(job, [(s, k, 0, 0.) for s in SYMS])); P = [("gelistirme", 0, VAL), ("dogrulama", VAL, OOS), ("ikisi", 0, OOS)] if k == "D1" else [("tum", 0, OOS)]
            for p in MAIN:
                print(p)
                for nm, lo, hi in P: m = met(R, p, lo, hi); print(f"  {nm:<11}" + " ".join(f"{a}={v:.3f}" if a in ("net", "brut") else f"{a}={v:.2f}" if a != "n" else f"n={v}" for a, v in m.items()))
                print("   parite net R:", " ".join(f"{r[0][0]} {met([r], p)['net']:+.3f}" for r in R))
            print("IZGARA (net R / t)")
            for g in "ABCD":
                G = [p for p in GRID if p[0] == g]; M = [met(R, p) for p in G]; print(g, "artida", sum(m["net"] > 0 for m in M), "/", len(M), "| brut artida", sum(m["brut"] > 0 for m in M)); print("   " + "  ".join(f"{p[1:]}:{m['net']:+.3f}/{m['t']:+.1f}" for p, m in zip(G, M)))
