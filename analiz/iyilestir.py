"""iyilestir_kurallari.md: python iyilestir.py ayar|sinav"""
import itertools, sys
import numpy as np
from faiz_test import day
from trend20 import ETF, S, data
YL = dict(TLT=.027, IEF=.022); sinav = sys.argv[1] == "sinav"
D, dt, R, *_ = data(day("2026-12-01") if sinav else day("2023-01-01")); mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int); fb = np.r_[False, np.diff(mo) > 0]
X = {s: R[:, S.index(s)].copy() for s in ("IWM", "EFA", "EEM", "EWJ", "EWG", "EWU", "TLT", "IEF")}
for s in YL: X[s] = X[s] - ETF[s] * dt + fb * YL[s] / 12
M = np.unique(mo)[1:]; IX = [np.flatnonzero(mo == m) for m in M]; Y = M // 12 + 1970; pr = lambda x: np.prod(1 + x) - 1


def vol(x):
    """her ayin giris gununde bilinen kucultme katsayisi, pencere uzunluguna gore"""
    v = np.array([x[max(0, i - 19):i + 1].std() if i >= 19 else np.nan for i in range(len(x))]); return v


V = {s: vol(X[s]) for s in X}


def scale(s, i):
    p = V[s][:i + 1]; p = p[np.isfinite(p)]; return min(1., np.median(p) / p[-1]) if len(p) > 60 else 1.


def leg(s, i, n, sc): e = i[-n - 1]; k = scale(s, e) if sc else 1.; return k * pr(X[s][i[-n:]]), k
def gap(h, b, i, n): return pr(X[h][i[:-n]]) - pr(X[b][i[:-n]])


def tlt(n, f, sc): 
    out = []
    for i in IX: r, k = leg("TLT", i, n, sc); on = not f or gap("IWM", "TLT", i, n) > 0; out.append(on * (r - .001 * k))
    return np.array(out)


def lag(n, b, w, sc, h="IWM"):
    out = []
    for i in IX:
        g = gap(h, b, i, n); a = float(g < 0) if w == "tam" or (w == "esik" and abs(g) > .01) else .5 if w == "esik" else .5 - .5 * np.clip(g / .02, -1, 1)
        r1, k1 = leg(h, i, n, sc); r2, k2 = leg(b, i, n, sc); out.append(a * (r1 - .001 * k1) + (1 - a) * (r2 - .001 * k2))
    return np.array(out)


sr = lambda x: x.mean() / x.std(ddof=1) * 12 ** .5
def st(x): e = np.cumprod(1 + x); dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max(); return f"yillik %{1200 * x.mean():5.2f} Sharpe {sr(x):5.2f} t={x.mean() / x.std(ddof=1) * len(x) ** .5:5.2f} artida %{100 * (x > 0).mean():.0f} dusus %{100 * dd:.1f}"
GT = list(itertools.product((3, 5, 7), (False, True), (False, True))); GL = list(itertools.product((3, 5, 7), ("IEF", "TLT"), ("tam", "esik", "oranli"), (False, True))); BT, BL = (5, False, False), (5, "IEF", "tam", False)
if __name__ == "__main__":
    if not sinav:
        for nm, fn, G, B in (("TLT", tlt, GT, BT), ("GERIDE", lag, GL, BL)):
            Z = np.array([fn(*g) for g in G]); s = np.array([sr(z) for z in Z]); o = np.argsort(-s); print(nm, "TEMEL", B, st(Z[G.index(B)]), "| sirasi", int(np.flatnonzero(o == G.index(B))[0]) + 1, "/", len(G))
            for k in o[:5]: print("   ", G[k], st(Z[k]))
            print("    izgara Sharpe medyan", round(np.median(s), 2), "en kotu", round(s.min(), 2)); w = []
            for y in range(2012, 2023): k = np.argmax([sr(z[Y < y]) for z in Z]); w.append(Z[k][Y == y])
            print("    YURUYEN SECIM 2012-2022", st(np.concatenate(w))); print("    TEMEL ayni yillar        ", st(Z[G.index(B)][Y >= 2012])); print("    SECILEN", G[o[0]])
    else:
        sT, sL = eval(sys.argv[2]), eval(sys.argv[3]); n = Y >= 2023
        for nm, fn, B, s in (("TLT", tlt, BT, sT), ("GERIDE", lag, BL, sL)): a, b = fn(*B)[n], fn(*s)[n]; print("SINAV 1", nm, "ay", n.sum()); print("   temel ", st(a)); print("   yeni  ", st(b), "| fark t", round((b - a).mean() / (b - a).std(ddof=1) * n.sum() ** .5, 2) if (b != a).any() else "-")
        ok = 0
        for h in ("EEM", "EWJ", "EWG", "EWU"): a, b = lag(*BL, h), lag(*sL, h); ok += sr(b) > sr(a) and b.mean() > 0; print("SINAV 2", h); print("   temel ", st(a)); print("   yeni  ", st(b))
        print("SINAV 2 iyilesen", ok, "/ 4")
