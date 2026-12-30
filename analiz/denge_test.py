"""denge_kurallari.md: python analiz/denge_test.py"""
import csv
import numpy as np
from faiz_test import ROOT, day, rates
from trend20 import S, data
END = day("2023-01-01"); D, _, R, *_ = data(END); ief = np.nan_to_num(R[:, S.index("IEF")])
q = [x for x in list(csv.reader(open(ROOT / "data/sp500/SP500.csv")))[1:] if x[1] not in ("", ".")]; Ds = np.array([day(x[0]) for x in q]); P = np.array([float(x[1]) for x in q]); k = np.isin(Ds, D); Ds, P = Ds[k], P[k]
g = np.r_[0, np.diff(Ds)] / 365; sp = np.full(len(D), np.nan); sp[D.searchsorted(Ds)] = np.r_[np.nan, P[1:] / P[:-1] - 1] + .018 * g - np.r_[0, rates(Ds)[:-1, 0]] * g
mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int); t_ = lambda v: v.mean() / v.std(ddof=1) * len(v) ** .5; rng = np.random.default_rng(6)
pr = lambda x: np.prod(1 + x) - 1


def show(nm, n, per, y, extra=""):
    e = np.cumprod(1 + n); dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max(); print(f"{nm:<34}{len(n):>5} | yillik net %{100 * per * n.mean():6.2f} Sharpe {n.mean() / n.std(ddof=1) * per ** .5:5.2f} t={t_(n):5.2f} artida %{100 * (n > 0).mean():.0f} dusus %{100 * dd:.1f} {extra}")
    if y is not None: print("      yillar %:", {int(a): float(round(100 * n[y == a].sum(), 1)) for a in np.unique(y)})


for nm, h in (("S&P", sp), ("IWM", R[:, S.index("IWM")]), ("EFA", R[:, S.index("EFA")])):
    X = []
    for m in np.unique(mo)[1:]:
        i = np.flatnonzero(mo == m); a, b = i[:-5], i[-5:]; j = np.flatnonzero(mo == m + 1)[:5]
        if not np.isfinite(h[i]).all(): continue
        nx = pr(h[j]) - pr(ief[j]) if len(j) == 5 and np.isfinite(h[j]).all() else np.nan; X.append((m, pr(h[a]) - pr(ief[a]), pr(h[b]), pr(ief[b]), nx))
    X = np.array(X); s = -np.sign(X[:, 1]); y = X[:, 0] // 12 + 1970; d = X[:, 2] - X[:, 3]; sh = np.array([(rng.permutation(s) * d).mean() for _ in range(5000)])
    show(("yan  " if nm == "EFA" else "ASIL ") + f"AY SONU {nm}-IEF", s * d - .002, 12, y, f"masrafsiz %{1200 * (s * d).mean():.2f}, karistirmalarin %{100 * (sh < (s * d).mean()).mean():.0f}'inden iyi")
    L = np.where(s > 0, X[:, 2], X[:, 3]); half = X[:, 2:4].mean(1); show(("ASIL " if nm == "IWM" else "yan  ") + f"GERIDE KALAN {nm}/IEF", L - .001, 12, None, f"yari-yaridan fark t={t_(L - half):.2f}")
    n = X[:, 4]; k = np.isfinite(n); show(f"yan  yeni ay ters {nm}-IEF", (-s * n - .002)[k], 12, None)
    w = .6; pos = np.zeros(len(D)); u = np.where(np.isfinite(h), h, 0); st = np.flatnonzero(np.isfinite(h))[0]
    for i in range(st, len(D)):
        w = w * (1 + u[i]) / (w * (1 + u[i]) + (1 - w) * (1 + ief[i])); pos[i] = -np.clip((w - .6) / .025, -1, 1)
        if abs(w - .6) > .025: w = .6
    p = np.r_[0, pos[:-1]]; n = p * (u - ief) - np.abs(np.diff(np.r_[0, 0, pos[:-1]]))[:len(D)] * .001; show(f"yan  ESIK gunluk {nm}-IEF", n[st + 1:], 252, None)
