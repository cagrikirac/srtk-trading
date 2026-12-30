"""tahvil_kurallari.md: python analiz/tahvil_test.py [son]"""
import sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from faiz_test import ROOT, day, rates
son = sys.argv[1:] == ["son"]; lo, hi = ("2023-01-01", "2026-12-01") if son else ("2007-02-01", "2023-01-01")


def load(s):
    z = np.load(ROOT / f"data/{s}_D1.npz"); D = z["t"] // 86400; C = z["c"]; k = D < day(hi); D, C = D[k], C[k]
    r = np.r_[0, C[1:] / C[:-1] - 1]; I = rates(D)[:, 0]; f = np.r_[0, I[:-1] * np.diff(D) / 365]; mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int)
    return D, r, f, mo


def months(D, r, f, mo, n, back=0):
    """her ay: sondan back gun geriye kaydirilmis n gunluk pencere, nakit ustu brut getiri"""
    out = []
    for m in np.unique(mo[D >= day(lo)]):
        i = np.flatnonzero(mo == m); e = i[-1] + 1 - back; q = slice(e - n, e); out.append((m, np.prod(1 + r[q]) - 1 - f[q].sum()))
    return np.array(out)


def st(x):
    e = np.cumprod(1 + x); dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max(); return f"yillik %{1200 * x.mean():5.2f} Sharpe {x.mean() / x.std(ddof=1) * 12 ** .5:5.2f} t={x.mean() / x.std(ddof=1) * len(x) ** .5:5.2f} artida %{100 * (x > 0).mean():.0f} dusus %{100 * dd:.1f}"


for s, yl in (("TLT", .027), ("IEF", .022)):
    D, r, f, mo = load(s); A = months(D, r, f, mo, 5); x = A[:, 1]; print(s, "ay", len(x), D[-1].astype("datetime64[D]"))
    for bp in (5, 2, 10): print(f"  {'ASIL' if s == 'TLT' and bp == 5 else 'yan '} 5 gun {bp:>2} bp", st(x - 2e-4 * bp))
    if True:
        for n in (1, 2, 3, 7, 10): print(f"  yan  {n:>2} gun  5 bp", st(months(D, r, f, mo, n)[:, 1] - .001))
    k = D >= day(lo); dt = np.r_[0, np.diff(D)]; ex = (r - f + yl * dt / 365)[k]; print(f"  al-tut (yaklasik temettulu) yillik %{252 * 100 * ex.mean():.2f} Sharpe {ex.mean() / ex.std() * 252 ** .5:.2f}")
    W = np.stack([months(D, r, f, mo, 5, b)[:, 1] for b in range(0, 15)]); print("  pencere sondan kac gun once bitiyor (0=asil), yillik brut %:", {b: round(1200 * W[b].mean(), 1) for b in range(0, 15, 2)})
    rng = np.random.default_rng(3); sh = np.array([W[rng.integers(0, 15, len(x)), np.arange(len(x))].mean() for _ in range(10000)]); print(f"  sans kontrolu: rastgele pencerelerin %{100 * (sh < x.mean()).mean():.1f}'inden iyi")
    y = (A[:, 0] // 12 + 1970).astype(int); print("  yillar %:", {int(q): round(100 * (x - .001)[y == q].sum(), 1) for q in np.unique(y)})
