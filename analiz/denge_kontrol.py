"""ASIL 3 (IWM/IEF geride kalani al): python denge_kontrol.py [son]"""
import sys
import numpy as np
from faiz_test import day
from trend20 import S, data
son = sys.argv[1:] == ["son"]; D, _, R, *_ = data(day("2026-12-01") if son else day("2023-01-01")); a, b = R[:, S.index("IWM")], R[:, S.index("IEF")]
mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int); t_ = lambda v: v.mean() / v.std(ddof=1) * len(v) ** .5; pr = lambda x: np.prod(1 + x) - 1; M = [m for m in np.unique(mo)[1:] if not son or m >= 53 * 12]
def rows(lag=0, n=5): return np.array([(m, pr(a[i[:-n - lag]]) - pr(b[i[:-n - lag]]), pr(a[i[-n:]]), pr(b[i[-n:]])) for m in M for i in [np.flatnonzero(mo == m)]])
def rep(nm, X, c=.001):
    s = X[:, 1] < 0; L = np.where(s, X[:, 2], X[:, 3]) - c; H = X[:, 2:4].mean(1) - c; e = np.cumprod(1 + L); dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max()
    print(f"{nm:<22}{len(L)} ay net %{1200 * L.mean():5.2f}/yil Sharpe {L.mean() / L.std(ddof=1) * 12 ** .5:5.2f} t={t_(L):5.2f} artida %{100 * (L > 0).mean():.0f} dusus %{100 * dd:.1f} | yari-yari %{1200 * H.mean():5.2f}, fark t={t_(L - H):5.2f} | IWM secilen ay {s.sum()}"); return L, s
X = rows(); L, s = rep("ASIL", X); y = (X[:, 0] // 12 + 1970).astype(int); print("  yillar %:", {int(q): float(round(100 * L[y == q].sum(), 1)) for q in np.unique(y)}); print("  yalniz IWM aylari ort %", round(100 * L[s].mean(), 3), "yalniz IEF aylari ort %", round(100 * L[~s].mean(), 3)); print("  her ay IWM/her ay IEF yillik %", round(1200 * (X[:, 2] - .001).mean(), 2), round(1200 * (X[:, 3] - .001).mean(), 2))
rng = np.random.default_rng(8); d = X[:, 2] - X[:, 3]; z = np.where(s, 1, -1); print("  karistirmalarin %", 100 * np.mean([(rng.permutation(z) * d).mean() < (z * d).mean() for _ in range(5000)]), "inden iyi"); rep("maliyet 2 kat", X, .002)
if not son: rep("1 gun gec sinyal", rows(1)); rep("3 gun", rows(0, 3)); rep("7 gun", rows(0, 7)); k = np.argsort(L)[:-5]; print("  en iyi 5 ay cikinca yillik %", round(1200 * L[k].mean(), 2), "t", round(t_(L[k]), 2)); rep("2010 sonrasi", X[y >= 2010])
