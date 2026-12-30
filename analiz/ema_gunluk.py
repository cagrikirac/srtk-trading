"""ema_gunluk_kurallari.md testi: python analiz/ema_gunluk.py   (uydurma veri denemesi: python analiz/ema_gunluk.py deneme)"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
from srtk.bars import ema
from trend_test import atr14, SP

GROUP = {"hisse": "SPY QQQ IWM EFA EEM EWJ EWG EWU EWZ FXI".split(), "tahvil": "TLT IEF LQD TIP".split(),
         "emtia": "USO UNG DBA DBB".split(), "emlak": ["VNQ"]}
EXAM = [s for g in GROUP.values() for s in g]
CUT, K = 1451606400, 3.0
ROOT = Path(__file__).parent.parent / "data"


def etf(s):
    d = np.load(ROOT / "etf" / f"{s}.npz")
    r = np.load(ROOT / "etf" / "IRX.npz")
    rf = r["c"][np.clip(np.searchsorted(r["t"], d["t"], "right") - 1, 0, None)] / 100
    return d["t"], d["o"], d["h"], d["l"], d["c"], .001, rf + .01, np.full(len(rf), .01)


def fx(s):
    d = np.load(ROOT / f"{s}_H4.npz")
    key = d["t"] // 86400
    a = np.flatnonzero(np.r_[True, np.diff(key) != 0]); e = np.r_[a[1:], len(key)] - 1
    c = d["c"][e]; y = np.full(len(c), .03)
    return d["t"][a], d["o"][a], np.maximum.reduceat(d["h"], a), np.minimum.reduceat(d["l"], a), c, SP[s] / np.median(c), y, y


def leave(j, en, o, l, c, a, risk, gap_ok):
    """j gununde en fiyatindan giren islemin cikis gunu ve fiyati (veri biterse son kapanis)."""
    stop, top = en - risk, -np.inf
    first = j
    while j < len(c):
        if l[j] <= stop:
            return j, (stop if j == first and not gap_ok else min(stop, o[j]))
        top = max(top, c[j]); stop = max(stop, top - K * a[j]); j += 1
    return None, None


def run(s, data, side):
    t, o, h, l, c, cost, yl, ys = data
    y = yl if side == "LONG" else ys
    if side == "SHORT":
        o, h, l, c = -o, -l, -h, -c
    e20, e50, e200, a = ema(c, 20), ema(c, 50), ema(c, 200), atr14(h, l, c)
    up = e50 > e200

    def trade(j, en):
        risk = K * a[j - 1]
        x, xp = leave(j, en, o, l, c, a, risk, False)
        if x is None:
            return None
        fee = abs(en) * (cost + y[j] * (t[x] - t[j]) / (365 * 86400))
        return (s, side, int(t[j]), (xp - en - fee) / risk, (xp - en) / risk, int(t[x])), x

    main, now, state, i = [], [], 0, 201          # state: 0 uzakta degil, 1 EMA20 ustunde goruldu, 2 degdi
    while i < len(c):
        if not up[i - 1]:
            state = 0
        elif state == 2 and h[i] > h[i - 1]:
            r = trade(i, max(o[i], h[i - 1]))
            if r is None:
                break
            main.append(r[0]); i, state = r[1] + 1, 0
            continue
        elif state == 0 and l[i - 1] > e20[i - 1]:
            state = 1
        if state == 1 and up[i] and l[i] <= e20[i]:
            state = 2
        i += 1
    i = 201
    while i < len(c):
        if up[i - 1]:
            r = trade(i, o[i])
            if r is None:
                break
            now.append(r[0]); i = r[1] + 1
        else:
            i += 1
    rnd = [r[0] for i in range(201, len(c)) if up[i - 1] and (r := trade(i, o[i]))]
    return main, now, rnd


def se(t, r):
    """Ayni ceyrekte acilan islemler tek grup."""
    q = np.asarray(t, "datetime64[s]").astype("datetime64[M]").astype(int) // 3
    g = np.bincount(q - q.min(), r - r.mean())
    n = len(np.unique(q))
    return np.sqrt((g ** 2).sum() * n / max(n - 1, 1)) / len(r)


def line(name, x):
    if len(x) < 5:
        return f"{name:<18}{len(x):>5} islem"
    r = np.array([v[3] for v in x]); b = np.array([v[4] for v in x]); s = se([v[2] for v in x], r)
    return f"{name:<18}{len(r):>5} islem {r.sum():>7.1f}R  ort {r.mean():>6.3f} +-{s:.3f} (t={r.mean() / s:>5.2f})  maliyetsiz {b.mean():>6.3f}  kazanan %{100 * (r > 0).mean():.0f}"


def book(x):
    """Kapanan islemlere gore portfoy: islem basina %0,5 risk."""
    x = sorted(x, key=lambda v: v[5]); eq = np.cumprod(1 + .005 * np.array([v[3] for v in x]))
    yrs = (x[-1][5] - min(v[2] for v in x)) / 31557600
    dd = (1 - eq / np.maximum.accumulate(np.r_[1, eq])[1:]).max()
    return f"%0,5 riskle: yilda %{100 * (eq[-1] ** (1 / yrs) - 1):.1f}, en buyuk dusus %{100 * dd:.0f} ({yrs:.0f} yil, yalniz kapanan islemler, faiz geliri haric)"


def versus(name, x, rnd):
    """Her islemden ayni piyasa+yon+yilin rastgele giris ortalamasini cikarir."""
    yr = lambda v: (v[0], v[1], str(np.datetime64(v[2], "s"))[:4])
    m = {}
    for v in rnd:
        m.setdefault(yr(v), []).append(v[3])
    d = [(v, v[3] - np.mean(m[yr(v)])) for v in x if yr(v) in m]
    r = np.array([k for _, k in d]); s = se([v[2] for v, _ in d], r)
    return f"{name:<18} rastgele giristen fark {r.mean():+.3f}R +-{s:.3f} (t={r.mean() / s:.2f})"


def fake(n, drift, rng, noise=.01):
    w = rng.normal(drift / 24, noise / 24 ** .5, (n, 24)); p = np.exp(np.cumsum(w).reshape(n, 24)) * 100
    o = np.r_[100, p[:-1, -1]]
    z = np.zeros(n)
    return np.arange(n) * 86400, o, np.maximum(o, p.max(1)), np.minimum(o, p.min(1)), p[:, -1], 0., z, z


if __name__ == "__main__":
    if "deneme" in sys.argv:
        rng = np.random.default_rng(1)
        for name, dr in (("yonsuz", 0), ("yukselen", .002)):
            M = [[], [], []]
            for k in range(25):
                f = fake(5000, dr, rng)
                for d in ("LONG", "SHORT"):
                    for q, v in zip(M, run("X", f, d)):
                        q += v
            for n, v in zip(("ema", "hemen", "rastgele"), M):
                print(line(f"{name} {n}", v))
        f = fake(3000, 0, rng); g = (f[0], -f[1], -f[3], -f[2], -f[4], *f[5:])
        A, B = run("X", f, "LONG")[0], run("X", g, "SHORT")[0]
        print("ayna ayni:", len(A) == len(B) and np.allclose([v[3] for v in A], [v[3] for v in B]))
        # gelecege bakma: veriyi kesince, kesimden once biten islemler degismemeli
        cut = tuple(v[:2000] if isinstance(v, np.ndarray) else v for v in f)
        C = run("X", cut, "LONG")[0]
        print("gelecege bakmiyor:", C == [v for v in A if v[5] < 2000 * 86400], len(C))
        sys.exit()
    E = {s: [run(s, etf(s), d) for d in ("LONG", "SHORT")] for s in EXAM}
    pick = lambda k, q=lambda v: True, D=E: [v for s in D for p in D[s] for v in p[k] if q(v)]
    m, h, r = pick(0), pick(1), pick(2)
    print("ASIL SINAV: 19 ETF"); print(line("EMA stratejisi", m))
    for n, q in (("  2016 oncesi", lambda v: v[2] < CUT), ("  2016 sonrasi", lambda v: v[2] >= CUT), ("  long", lambda v: v[1] == "LONG"), ("  short", lambda v: v[1] == "SHORT"),
                 *((f"  {g}", lambda v, L=L: v[0] in L) for g, L in GROUP.items())):
        print(line(n, [v for v in m if q(v)]))
    print(book(m)); print("\nGERI CEKILME ISE YARIYOR MU"); print(line("H hemen giris", h)); print(book(h)); print(line("R rastgele giris", r))
    print(versus("EMA", m, r)); print(versus("H", h, r)); print("\nETF TEK TEK")
    for s in EXAM:
        print(line(s, [v for p in E[s] for v in p[0]]))
    print("\nYALNIZCA BILGI (gecmisi daha once kullanildi)")
    I = {s: [run(s, etf(s), d) for d in ("LONG", "SHORT")] for s in ("GLD", "SLV")}
    F = {s: [run(s, fx(s), d) for d in ("LONG", "SHORT")] for s in SP}
    print(line("GLD+SLV", pick(0, D=I))); print(line("MT5 metal", pick(0, lambda v: v[0][0] == "X", F))); print(line("MT5 doviz", pick(0, lambda v: v[0][0] != "X", F)))
