"""yayin_kurallari.md testi: python analiz/yayin_test.py [deneme]"""
import sys
from pathlib import Path
import numpy as np
D = Path(__file__).parent.parent / "data" / "etf"
A = "SPY QQQ IWM EFA EEM EWJ EWG EWU EWZ FXI TLT IEF LQD TIP USO UNG DBA DBB VNQ GLD SLV FXE FXY FXB FXA FXC".split()
B = "SPY EFA IEF VNQ DBC".split()
ALL = list(dict.fromkeys(A + B + ["AGG"]))


def load():
    day = {s: np.load(D / f"{s}.npz") for s in ALL + ["IRX"]}
    days = day["SPY"]["t"] // 86400
    P = np.full((len(days), len(ALL)), np.nan)
    for k, s in enumerate(ALL):
        d = day[s]["t"] // 86400; i = np.searchsorted(d, days, "right") - 1
        P[:, k] = np.where(i >= 0, day[s]["c"][np.clip(i, 0, None)], np.nan)
    d = day["IRX"]["t"] // 86400
    rf = np.maximum(day["IRX"]["c"][np.clip(np.searchsorted(d, days, "right") - 1, 0, None)], 0) / 100
    return days, P, rf


def prep(days, P, rf):
    m = days.astype("datetime64[D]").astype("datetime64[M]")
    e = np.flatnonzero(m[1:] != m[:-1])                      # biten aylarin son gunu
    R = np.full_like(P, np.nan); R[1:] = P[1:] / P[:-1] - 1
    M, y = P[e], rf[e]
    r = M[1:] / M[:-1] - 1                                   # r[i]: i. ay sonundan i+1'e
    return m[e], e, R, M, y, r, y[:-1] / 12


def pnl(W, r, cash, short_fee=.01):
    """W[i]: i. ay sonunda alinan agirlik. Getiri = nakit + agirlik*(getiri-nakit) - maliyet."""
    W = W[:-1]; x = np.nan_to_num(r)
    drift = np.zeros_like(W); drift[1:] = W[:-1] * (1 + x[:-1])
    cost = np.abs(W - drift).sum(1) * .0005 + np.maximum(-W, 0).sum(1) * short_fee / 12
    return cash + (W * (x - cash[:, None])).sum(1) - cost


def weights(e, R, M, y):
    n, ix = len(e), {s: k for k, s in enumerate(ALL)}
    WA, WB, WC = (np.zeros((n, len(ALL))) for _ in range(3))
    a, b = [ix[s] for s in A], [ix[s] for s in B]
    for i in range(12, n):
        cash12 = np.prod(1 + y[i - 12:i] / 12) - 1
        mom = M[i] / M[i - 12] - 1
        h = R[max(e[i] - 59, 0):e[i] + 1]
        ok = [k for k in a if np.isfinite(mom[k]) and np.isfinite(h[:, k]).all()]
        if len(ok) > 4:
            w = np.sign(mom[ok] - cash12) / np.maximum(h[:, ok].std(0), 1e-4)
            vol = (h[:, ok] @ w).std() * 252 ** .5
            w = w * .10 / vol
            WA[i, ok] = w * min(1, 3 / np.abs(w).sum())
        if np.isfinite(M[i - 9:i + 1][:, b]).all():
            for k in b:
                WB[i, k] = .2 * (M[i, k] > M[i - 9:i + 1, k].mean())
        s, f, g = ix["SPY"], ix["EFA"], ix["AGG"]
        if np.isfinite(mom[[s, f, g]]).all():
            WC[i, (s if mom[s] >= mom[f] else f) if mom[s] > cash12 else g] = 1
    return WA, WB, WC


def fixed(n, parts):
    W = np.zeros((n, len(ALL)))
    for s, v in parts.items():
        W[:, ALL.index(s)] = v
    return W


def stat(name, x, cash, sel):
    x, c = x[sel], cash[sel]; ex = x - c; eq = np.r_[1, np.cumprod(1 + x)]
    yr = len(x) / 12; sh = ex.mean() / ex.std(ddof=1) * 12 ** .5
    return sh, f"{name:<26} yilda %{100 * (eq[-1] ** (1 / yr) - 1):>5.1f}  bono ustu %{1200 * ex.mean():>5.1f}  oynaklik %{100 * ex.std(ddof=1) * 12 ** .5:>4.1f}  Sharpe {sh:>5.2f}  t {sh * yr ** .5:>5.2f}  en buyuk dusus %{100 * (1 - eq / np.maximum.accumulate(eq)).max():>3.0f}  arti ay %{100 * (x > 0).mean():.0f}"


if __name__ == "__main__":
    days, P, rf = load()
    if "deneme" in sys.argv:                                 # yonsuz fiyatta bono ustu getiri sifir civari olmali
        rng = np.random.default_rng(3); S = [[], [], []]
        for _ in range(60):
            Q = np.cumprod(1 + rng.normal(0, .01, P.shape), 0) * 100; z = np.zeros(len(rf))
            mm, e, R, M, y, r, cash = prep(days, Q, z)
            for q, W in zip(S, weights(e, R, M, y)):
                q.append(stat("", pnl(W, r, cash, 0), cash, slice(13, None))[0])
        print("yonsuz Sharpe ort +- hata:", [f"{np.mean(q):.3f}+-{np.std(q) / 60 ** .5:.3f}" for q in S])
        mm, e, R, M, y, r, cash = prep(days, P, rf); k = 200; W = weights(e, R, M, y)
        P2 = P.copy(); P2[e[k] + 1:] *= rng.uniform(.5, 2, P2[e[k] + 1:].shape)
        W2 = weights(*prep(days, P2, rf)[1:5])
        print("gelecege bakmiyor:", all(np.allclose(u[:k + 1], v[:k + 1]) for u, v in zip(W, W2)))
        sys.exit()
    mm, e, R, M, y, r, cash = prep(days, P, rf)
    n, end = len(e), mm[1:]
    X = dict(zip("ABC", (pnl(W, r, cash) for W in weights(e, R, M, y))))
    H = {"SPY tut": pnl(fixed(n, {"SPY": 1}), r, cash), "B olcusu (5 ETF tut)": pnl(fixed(n, {s: .2 for s in B}), r, cash), "C olcusu (60/40)": pnl(fixed(n, {"SPY": .6, "AGG": .4}), r, cash)}
    for s, name, start, ref in (("A", "A momentum long/short", "2013-01", "SPY tut"), ("B", "B Faber", "2008-01", "B olcusu (5 ETF tut)"), ("C", "C cift momentum", "2015-01", "C olcusu (60/40)")):
        q = end >= np.datetime64(start)
        a, ta = stat(name, X[s], cash, q); b, tb = stat(ref, H[ref], cash, q)
        print(f"\nSINAV {start} - {end[-1]}"); print(ta); print(tb)
        if ref != "SPY tut":
            print(stat("SPY tut", H["SPY tut"], cash, q)[1])
        print(f"1. sart {'GECTI' if a * (q.sum() / 12) ** .5 > 2 else 'KALDI'}, 2. sart {'GECTI' if a > b else 'KALDI'}")
        half = np.flatnonzero(q); c = len(half) // 2
        print("  ilk yari Sharpe %.2f, ikinci yari %.2f" % (stat("", X[s], cash, half[:c])[0], stat("", X[s], cash, half[c:])[0]))
        for yy in (2008, 2020, 2022):
            v = (end.astype("datetime64[Y]").astype(int) + 1970 == yy) & q
            if v.any():
                print(f"  {yy}: strateji %{100 * (np.prod(1 + X[s][v]) - 1):.0f}, SPY %{100 * (np.prod(1 + H['SPY tut'][v]) - 1):.0f}", end="")
        print()
