"""fon_kurallari.md: python analiz/fon_test.py"""
import sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from faiz_test import ROOT, day, rates
OOS = day("2023-02-20"); YLD = dict(IWM=.013, EFA=.03, IEF=.023, DBC=0.); N = list(YLD); COST = .001


def data(end=OOS):
    Z = {k: np.load(ROOT / f"data/{k}_D1.npz") for k in N}; D = None
    for z in Z.values(): d = z["t"] // 86400; D = d if D is None else np.intersect1d(D, d)
    D = D[D < end]; I = {k: (z["t"] // 86400).searchsorted(D) for k, z in Z.items()}; yr = (D - D[0])[:, None] / 365.25 * np.array(list(YLD.values()))
    O, C = (np.column_stack([z[f][I[k]] for k, z in Z.items()]) * np.exp(yr) for f in "oc")
    mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int); s = np.flatnonzero(np.diff(mo)) + 1   # yeni ayin ilk gunu
    r = rates(D)[:, 0]; cash = np.r_[1, np.cumprod(1 + r[:-1] * np.diff(D) / 365)]
    return D, s, O, C, cash


def pnl(w, s, O, cash):
    """w[j]: s[j] acilisindan s[j+1] acilisina agirlik; nakit ustu aylik getiri"""
    r = O[s[1:]] / O[s[:-1]] - 1; f = cash[s[1:]] / cash[s[:-1]] - 1; w = w[:-1]
    to = np.abs(np.diff(np.vstack([np.zeros(w.shape[1]), w]), axis=0)).sum(1); return (w * (r - f[:, None])).sum(1) - COST * to, to, f


def gtaa(s, C, cash, n):
    c = C[s - 1]; w = np.zeros(c.shape)
    for j in range(n - 1, len(s)): w[j] = (c[j] > c[j - n + 1:j + 1].mean(0)) / 4
    return w


def gem(s, C, cash, n):
    c, k = C[s - 1], cash[s - 1]; w = np.zeros(c.shape)
    for j in range(n, len(s)): m = c[j, :2] / c[j - n, :2]; b = m.argmax(); w[j, b if m[b] > k[j] / k[j - n] else 2] = 1
    return w


def st(x, f):
    e = np.cumprod(1 + x + f); dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max(); return dict(yillik=100 * (e[-1] ** (12 / len(x)) - 1), nakit_ustu=1200 * x.mean(), sharpe=x.mean() / x.std(ddof=1) * 12 ** .5, t=x.mean() / x.std(ddof=1) * len(x) ** .5, dusus=100 * dd)


if __name__ == "__main__":
    D, s, O, C, cash = data(); day_ = lambda i: str(D[i].astype("datetime64[D]"))
    print("ay sayisi", len(s), day_(s[0]), day_(s[-1]), "| kontrol: nakit yillik %", round(100 * (cash[-1] ** (365.25 / (D[-1] - D[0])) - 1), 2))
    fmt = lambda d: " ".join(f"{k} {v:6.2f}" for k, v in d.items())
    for nm, fn, ns, bw in (("GTAA", gtaa, (10, 6, 8, 12), [.25] * 4), ("GEM", gem, (12, 6, 9), [.5, .5, 0, 0])):
        a = 12   # butun ayarlar ayni aylarda karsilastirilir
        B = np.tile(np.array(bw), (len(s) - a, 1)); xb, _, f = pnl(B, s[a:], O, cash); b = st(xb, f); print(nm, "AL-TUT     ", fmt(b))
        for n in ns:
            w = fn(s, C, cash, n)[a:]; x, to, f = pnl(w, s[a:], O, cash); r = st(x, f); sh = []
            for k in range(12, len(w) - 12): y, _, f2 = pnl(np.roll(w, k, 0), s[a:], O, cash); sh.append(st(y, f2)["sharpe"])
            print(f"{nm} {n:>2} ay{' ASIL' if n == ns[0] else '     '}", fmt(r), f"| kaydirmalarin %{100 * np.mean(r['sharpe'] > np.array(sh)):.0f}'inden iyi | yillik el degistirme {12 * to.mean():.1f}x")
            if n == ns[0]:
                ym = D[s[a:-1]].astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970; print("    yil (strateji/al-tut, %):", " ".join(f"{y}:{100 * ((1 + (x + f)[ym == y]).prod() - 1):+.0f}/{100 * ((1 + (xb + f)[ym == y]).prod() - 1):+.0f}" for y in np.unique(ym)))
    c2 = C.copy(); q = s[100]; c2[q:] = 1; print("geleceğe bakma:", (gtaa(s[:101], c2, cash, 10) != gtaa(s, C, cash, 10)[:101]).sum() + (gem(s[:101], c2, cash, 12) != gem(s, C, cash, 12)[:101]).sum())
