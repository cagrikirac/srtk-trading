"""trend20_kurallari.md: python analiz/trend20.py [son]"""
import sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from faiz_test import CUR, ROOT, day, rates
from gercek_maliyet import Mj, cost
OOS = day("2023-02-20")
ETF = dict(IWM=.013, EFA=.03, EEM=.02, EWJ=.015, EWG=.025, EWU=.038, TLT=.028, IEF=.023, DBC=0., DBB=0., USO=0.)
FX = ["XAUUSD", "XAGUSD", "EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "USDCHF", "NZDUSD"]
S = list(ETF) + FX; CLS = np.array([0] * 6 + [1] * 2 + [2] * 5 + [3] * 7)


def data(end):
    Z = {k: np.load(ROOT / f"data/{k}_D1.npz") for k in S}; D = None
    for k in ETF: d = Z[k]["t"] // 86400; D = d if D is None else np.intersect1d(D, d)
    D = D[D < end]; n = len(D); dt = np.r_[0, np.diff(D)] / 365; I = rates(D); R = np.full((n, 20), np.nan); notes = []
    for j, k in enumerate(S):
        t, c = Z[k]["t"] // 86400, Z[k]["c"]; i = t.searchsorted(D, "right") - 1; ok = i >= 0; p = np.where(ok, c[np.maximum(i, 0)], np.nan); r = np.r_[np.nan, p[1:] / p[:-1] - 1]
        for q in np.flatnonzero(np.abs(np.log1p(r)) > .5):
            if k in ("EEM", "EWJ", "EWU", "USO"): f = np.exp(np.log1p(r[q])); m = round(max(f, 1 / f)); f = f / m if f > 1 else f * m; notes.append((k, str(D[q].astype("datetime64[D]")), m, round(f - 1, 3))); r[q] = f - 1
            else: notes.append((k, "DUZELTILMEDI", round(r[q], 2)))
        if k in ETF: ca = (ETF[k] - np.r_[0, I[:-1, 0]]) * dt
        else: b, u = k[:3], k[3:]; g = lambda x: np.r_[0, I[:-1, CUR.index(x)]] if x in CUR else 0; ca = (g(b) - g(u)) * dt
        R[:, j] = r + ca
    one = np.array([.001] * 11 + [cost(k)[0] / Mj[k]["px"] / 2 for k in FX]); hold = np.array([[0., .01]] * 11 + [[cost(k)[1]] * 2 for k in FX])   # long, short yillik
    return D, dt, R, one, hold, notes


def weights(D, R, looks, cls=False):
    """W[i]: i gununun kapanisinda karar (ay sonu), i+1 kapanisindan sonra gecerli"""
    n = len(D); mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int); me = np.flatnonzero(np.diff(mo)); L = np.where(np.isnan(R), 0, np.log1p(np.nan_to_num(R))); cs = np.cumsum(L, 0); st = np.argmax(~np.isnan(R), 0)
    a = 60 / 61; v = np.zeros(20); V = np.zeros((n, 20))
    for i in range(n): v = np.where(i < st, 0, np.where(i < st + 20, v + L[i] ** 2 / 20, a * v + (1 - a) * L[i] ** 2)); V[i] = v
    W = np.zeros((n, 20)); w = np.zeros(20); k = 0; last = -1
    for q, i in enumerate(me):
        if q >= 12:
            ok = st <= me[q - 12] + 1; s = np.mean([np.sign(cs[i] - cs[me[q - m]]) for m in looks], 0) if looks else np.ones(20)
            w = np.where(ok, s * .4 / np.sqrt(np.maximum(V[i], 1e-12) * 261), 0)
            w = w / ok.sum() if not cls else w * np.array([1 / (len(set(CLS[ok])) * (ok & (CLS == c)).sum()) if ok[j] else 0 for j, c in enumerate(CLS)])
        W[i:me[q + 1] if q + 1 < len(me) else n] = w
    return W, me[12]


def pnl(D, dt, R, one, hold, W):
    P = np.vstack([np.zeros((2, 20)), W[:-2]])   # karar i, giris i+1 kapanisi, kazanc i+2'den
    g = (P * np.nan_to_num(R)).sum(1); to = np.abs(np.diff(P, axis=0, prepend=0)); c = (to * one).sum(1) + (np.where(P > 0, P * hold[:, 0], -P * hold[:, 1])).sum(1) * dt; return g - c, g, P


def monthly(D, x, a, b=1 << 60):
    q = (np.arange(len(D)) > a + 1) & (D < b); m = D[q].astype("datetime64[D]").astype("datetime64[M]").astype(int); return np.unique(m), np.bincount(m - m.min(), x[q])[np.unique(m) - m.min()]


def st(m): e = np.cumsum(m); return m.mean() * 1200, m.mean() / m.std(ddof=1) * 12 ** .5, m.mean() / m.std(ddof=1) * len(m) ** .5, 100 * (np.maximum.accumulate(np.r_[0, e])[1:] - e).max(), 100 * m.std(ddof=1) * 12 ** .5


def show(n, D, a, net, g, lo=None):
    ym, m = monthly(D, net, a)
    if lo: m = m[ym >= lo]
    r = st(m); k = 10 / r[4]; print(f"{n:<26} Sharpe {r[1]:5.2f} t {r[2]:5.2f} | %10 oynaklikta yillik net %{r[0] * k:5.1f} dusus %{r[3] * k:4.1f} | maliyetsiz Sharpe {st(monthly(D, g, a)[1])[1]:5.2f}"); return ym, m * k


if __name__ == "__main__":
    son = "son" in sys.argv; D, dt, R, one, hold, notes = data(1 << 40 if son else OOS); lo = day("2023-03-01") and int(np.datetime64("2023-03", "M").astype(int)) if son else None
    print("bolunme", notes, "| son gun", D[-1].astype("datetime64[D]")); V = [("ASIL 12 ay", (12,), 0)] + ([] if son else [("1 ay", (1,), 0), ("3 ay", (3,), 0), ("6 ay", (6,), 0), ("1/3/12 karisik", (1, 3, 12), 0), ("12 ay, sinif esit", (12,), 1)]) + [("hep long (kiyas)", (), 0)]
    for nm, lk, c in V:
        W, a = weights(D, R, lk, c); net, g, P = pnl(D, dt, R, one, hold, W); ym, m = show(nm, D, a, net, g, lo)
        if nm[:4] == "ASIL":
            y = ym // 12 + 1970; print("   ilk ay", np.datetime64(int(ym[0]), "M"), "ay", len(ym), "| yillar %:", {int(k): round(100 * m[y == k].sum()) for k in np.unique(y)}); q = (np.arange(len(D)) > a + 1) & (D >= (OOS if son else 0)); C = P * np.nan_to_num(R)
            print("   sinif katkisi (brut toplam):", {n: round(float(C[q][:, CLS == i].sum()), 2) for i, n in enumerate(("borsa", "tahvil", "emtia", "doviz"))}); print("   artida piyasa", int((C[q].sum(0) > 0).sum()), "/ 20", {S[j]: round(float(C[q][:, j].sum()), 2) for j in range(20)}); base = st(monthly(D, net, a)[1])[1]
    if not son:
        rng = np.random.default_rng(5); sh = []
        for _ in range(500): F = R * rng.choice([-1., 1.], len(D))[:, None]; W, a = weights(D, F, (12,)); sh.append(st(monthly(D, pnl(D, dt, F, one, hold, W)[1], a)[1])[1])
        sh = np.array(sh); print(f"rastgele gecmis (maliyetsiz): ort Sharpe {sh.mean():.2f}, %95 siniri {np.percentile(sh, 95):.2f}; ASIL net {base:.2f} denemelerin %{100 * np.mean(base > sh):.0f}'inden iyi")
        k = 2500; bad = np.abs(weights(D[:k], R[:k], (12,))[0][:k - 40] - weights(D, R, (12,))[0][:k - 40]).max(); print("gelecege bakma farki", bad)
