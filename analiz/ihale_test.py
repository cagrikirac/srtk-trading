"""ihale_kurallari.md: python analiz/ihale_test.py [son TLT|IEF]"""
import csv, sys
import numpy as np
from faiz_test import ROOT, day, rates
son = sys.argv[1:2] == ["son"]; LO, HI = ("2023-01-01", "2026-12-01") if son else ("2007-02-01", "2023-01-01"); C = .001
Q = [q for q in csv.DictReader(open(ROOT / "data/hazine/hazine_ihale.csv")) if q["inflation_index_security"] == "No" and q["floating_rate"] == "No"]
T = {k: np.unique([day(q["auction_date"]) for q in Q if q["original_security_term"] == k]) for k in ("30-Year", "10-Year")}


def load(s, yl):
    z = np.load(ROOT / f"data/{s}_D1.npz"); D = z["t"] // 86400; k = D < day(HI); D, c = D[k], z["c"][k]; mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int)
    r = np.r_[0, c[1:] / c[:-1] - 1] - np.r_[0, rates(D)[:-1, 0] * np.diff(D) / 365]; r[np.flatnonzero(np.diff(mo)) + 1] += yl / 12; return D, r, mo


t_ = lambda v: v.mean() / v.std(ddof=1) * len(v) ** .5


def test(nm, D, r, mo, A, a, b, lo=LO, yil=False):
    """A ihale gunleri; T+a kapanisinda al, T+b kapanisinda sat"""
    W, O, Y = [], [], []
    for d in A:
        i = int(D.searchsorted(d))
        if i >= len(D) or D[i] != d or d < day(lo) or i + a < 0 or i + b >= len(D) or D[i + b] - D[i + a] > 3 * (b - a): continue
        W.append(np.prod(1 + r[i + a + 1:i + b + 1]) - 1); k = np.flatnonzero(mo == mo[i]); k = k[(k <= i + a) | (k > i + b)]; O.append(r[k].mean() * (b - a)); Y.append(mo[i] // 12 + 1970)
    W, O, Y = map(np.array, (W, O, Y)); n = W - C; d = W - O; e = np.cumprod(1 + n); dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max(); per = len(n) / ((D[-1] - max(D[0], day(lo))) / 365.25)
    print(f"{nm:<30}{len(n):>4} ihale | net %{100 * n.mean():6.3f} yillik %{100 * per * n.mean():5.2f} t={t_(n):5.2f} artida %{100 * (n > 0).mean():.0f} dusus %{100 * dd:.1f} | diger gunlerden fark t={t_(d):5.2f}")
    if yil: print("      yillar %:", {int(y): float(round(100 * n[Y == y].sum(), 1)) for y in np.unique(Y)})


if __name__ == "__main__":
    for s, k, yl in (("TLT", "30-Year", .027), ("IEF", "10-Year", .022)):
        if son and s not in sys.argv[2:]: continue
        D, r, mo = load(s, yl); A = T[k]; A = A[(A >= D[0]) & (A <= D[-1])]; print(s, k, "ihale", len(A), "ay", len(np.unique(A.astype("datetime64[D]").astype("datetime64[M]"))), "/", len(np.unique(mo)), "fiyat gunu olmayan", (~np.isin(A, D)).sum())
        test(f"ASIL {s} T..T+5", D, r, mo, A, 0, 5, yil=True)
        for a, b in ((0, 3), (0, 10), (-5, 0)): test(f"yan  {s} T{a:+d}..T{b:+d}", D, r, mo, A, a, b)
        if not son: test(f"yan  {s} 2009 sonrasi", D, r, mo, A, 0, 5, "2009-01-01")
