"""trend_kurallari.md dosyasindaki dondurulmus kurallari test eder: python analiz/trend_test.py [sembol ...]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent.parent))
from srtk.bars import ema

SP = dict(XPTUSD=2.5, XPDUSD=5, XAUUSD=.3, XAGUSD=.02, EURJPY=.015, GBPJPY=.025, AUDJPY=.018, NZDUSD=.00015, EURGBP=.00012,
          EURCHF=.00018, USDMXN=.005, USDNOK=.005, USDSEK=.005, USDJPY=.01, GBPUSD=.0001, EURUSD=.0001, AUDUSD=.0001, USDCAD=.0001, USDCHF=.0001)
NEW = "XPTUSD XPDUSD EURJPY GBPJPY AUDJPY NZDUSD EURGBP EURCHF USDMXN USDNOK USDSEK".split()
N, K, YEARLY = 40, 3.0, .03


def bars12(s):
    d = np.load(f"data/{s}_H4.npz")
    key = d["t"] // 43200
    a = np.flatnonzero(np.r_[True, np.diff(key) != 0])
    e = np.r_[a[1:], len(key)] - 1
    return d["t"][a], d["o"][a], np.maximum.reduceat(d["h"], a), np.minimum.reduceat(d["l"], a), d["c"][e]


def atr14(h, l, c):
    p = np.r_[c[0], c[:-1]]
    tr = np.maximum(h, p) - np.minimum(l, p)
    out = np.empty(len(tr)); out[0] = tr[0]
    for i in range(1, len(tr)):
        out[i] = out[i - 1] + (tr[i] - out[i - 1]) / 14
    return out


def test(s, side):
    t, o, h, l, c = bars12(s)
    if side == "SHORT":
        o, h, l, c = -o, -l, -h, -c
    e, a, out, i = ema(c, 100), atr14(h, l, c), [], 100
    while i < len(c) - 1:
        if not (c[i] > e[i] and c[i] >= c[i - N + 1:i + 1].max()):
            i += 1
            continue
        en, risk = o[i + 1], K * a[i]
        stop, top, j, x = en - risk, c[i], i + 1, None
        while j < len(c):
            if l[j] <= stop:                      # ilk stop mum icinde
                x, xi = min(stop, o[j]), j
                break
            top = max(top, c[j])
            if c[j] < top - K * a[j] and j + 1 < len(c):
                x, xi = o[j + 1], j + 1
                break
            j += 1
        if x is None:
            break
        cost = SP[s] + abs(en) * YEARLY * (t[xi] - t[i + 1]) / (365 * 86400)
        out.append((s, side, int(t[i + 1]), (x - en - cost) / risk, (x - en) / risk))
        i = xi if xi > i else i + 1
    return out


def line(name, x):
    r = np.array([v[3] for v in x])
    if len(r) < 2:
        return f"{name:<20}{len(r)}"
    b = np.array([v[4] for v in x])
    return f"{name:<20}{len(r):>5} islem {r.sum():>7.1f}R ort {r.mean():>6.3f}+-{r.std(ddof=1) / len(r) ** .5:.3f} maliyetsiz {b.mean():>6.3f} kazanan %{100 * (r > 0).mean():.0f}"


if __name__ == "__main__":
    want = sys.argv[1:] or list(SP)
    res = [v for s in want for d in ("LONG", "SHORT") for v in test(s, d)]
    cut = 1609459200
    for s in want:
        t = bars12(s)[0]
        print(line(s, [v for v in res if v[0] == s]), str(t[0].astype("datetime64[s]"))[:10], "" if s in NEW else "(bakilmis)")
    if len(want) > 1:
        for n, q in (("ASIL SINAV", lambda v: v[0] in NEW), ("  2021 oncesi", lambda v: v[0] in NEW and v[2] < cut), ("  2021 sonrasi", lambda v: v[0] in NEW and v[2] >= cut),
                     ("  long", lambda v: v[0] in NEW and v[1] == "LONG"), ("  short", lambda v: v[0] in NEW and v[1] == "SHORT"),
                     ("  platin+paladyum", lambda v: v[0][:2] == "XP"), ("  yeni doviz", lambda v: v[0] in NEW and v[0][:2] != "XP"),
                     ("bakilmislar", lambda v: v[0] not in NEW), ("  altin+gumus", lambda v: v[0][:2] == "XA"), ("  doviz", lambda v: v[0] not in NEW and v[0][:2] != "XA"),
                     ("HEPSI", lambda v: True), ("  2021 oncesi", lambda v: v[2] < cut), ("  2021 sonrasi", lambda v: v[2] >= cut)):
            print(line(n, [v for v in res if q(v)]))
