"""video_kurallari.md: python analiz/video_test.py [son]"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent.parent))
from srtk.bars import ema, ny_offset, resample
from srtk.blind import SYMBOLS
from srtk.mt5_data import load
CUT = int(np.datetime64("2023-01-01", "s").astype("int64"))
first = lambda x: int(x.argmax()) if x.any() else None


def run_trade(m, i, en, st, tg, days, sp, carry=.02):
    """i dakikasinda en fiyatindan dolmus long. O dakikada yalnizca stop sayilir. (net R, maliyetsiz R)"""
    R, end = en - st, min(i + int(days * 1440), len(m.t)); size = 4096; a = i; r = None
    while a < end and r is None:
        b = min(a + size, end); ks, kt = first(m.l[a:b] <= st), first((m.h[a:b] >= tg) & (np.arange(a, b) > i))
        if ks is not None and (kt is None or ks <= kt): r, x = (min(st, m.o[a + ks]) - en) / R if a + ks > i else -1., a + ks
        elif kt is not None: r, x = (tg - en) / R, a + kt
        a = b
    if r is None: r, x = (m.c[end - 1] - en) / R, end - 1
    return r - (sp + abs(en) * carry * (m.t[x] - m.t[i]) / 31536000) / R, r


def pivots(h):  # onaylanmis tepeler: iki yaninda 3 mum
    w = np.lib.stride_tricks.sliding_window_view(h, 7); return np.flatnonzero(w.argmax(1) == 3) + 3


def fib(m, f, starts, sp):
    piv = pivots(f.h); h, l = f.h, f.l; out = []; p = 0; ref = None; q = 4; n = len(h)
    while q < n:
        while p < len(piv) and piv[p] + 3 < q: ref = int(piv[p]); p += 1
        if ref is None or h[q] <= h[ref]: q += 1; continue
        low = float(l[ref + 1:q].min()) if q > ref + 1 else float(l[q]); brk = float(h[ref]); ref = None
        i = int(starts[q]); e0 = starts[q + 1]; k = first(m.h[i:e0] > brk); i += k or 0
        end = min(i + 20 * 1440, len(m.t)); H, L = m.h[i:end], m.l[i:end]
        top = np.maximum.accumulate(H); prev = np.r_[top[0], top[:-1]]; lim = prev - .618 * (prev - low)
        k = first(np.r_[False, L[1:] <= lim[1:]])
        q += 1
        if k is None: continue
        j = i + k; en = min(float(lim[k]), float(m.o[j])); tg = float(prev[k])
        if en - low > 3 * sp: out.append((j, *run_trade(m, j, en, low, tg, 45, sp)))
    return out


def rsi(c, n=14):
    d = np.diff(c, prepend=c[0]); u, v = np.zeros(len(c)), np.zeros(len(c))
    for i in range(1, len(c)): u[i] = u[i - 1] + (max(d[i], 0) - u[i - 1]) / n; v[i] = v[i - 1] + (max(-d[i], 0) - v[i - 1]) / n
    return 100 * u / np.maximum(u + v, 1e-12)


def div(m, f, starts, sp):
    x = rsi(f.c); piv = pivots(-f.l); out = []
    for a, b in zip(piv, piv[1:]):
        if a < 60 or b + 4 >= len(f.c): continue
        if f.l[b] < f.l[a] and x[a] < 30 <= x[b] <= 70:
            i = int(starts[b + 4]); en, st = float(m.o[i]), float(f.l[b])
            if en - st > 3 * sp: out.append((i, *run_trade(m, i, en, st, en + 3 * (en - st), 45, sp)))
    return out


def tokyo(m, sp, lo, hi):
    t = m.t + ny_offset(m.t); day, mn = (t + 5 * 3600) // 86400, ((t + 5 * 3600) % 86400) // 60   # gun 19:00'da baslar
    s = np.flatnonzero(np.r_[True, np.diff(day) != 0]); e = np.r_[s[1:], len(t)]; out = []
    for a, b in zip(s, e):
        q = a + mn[a:b].searchsorted([480, 840]); r, z = int(q[0]), int(q[1])
        if r - a < 300 or z - r < 200: continue
        H, L = float(m.h[a:r].max()), float(m.l[a:r].min()); w = (H - L) / abs(m.c[r - 1])
        if not lo <= w <= hi: continue
        k = first(m.h[r:z] > H)
        if k is None: continue
        i = r + k; en = max(H, float(m.o[i])); st = (H + L) / 2
        sub = type(m)(m.t[:z], m.o[:z], m.h[:z], m.l[:z], m.c[:z]); out.append((i, *run_trade(sub, i, en, st, en + 2 * (en - st), 1, sp, 0)))
    return out


def job(arg):
    s, son = arg; base, cfg, res = load(s, "M1"), SYMBOLS[s], []
    for m in (base, base.mirrored()):
        f = resample(m, 43200, cfg.anchor_hour); e20, e100 = ema(f.c, 20), ema(f.c, 100); up = (f.c > e20) & (f.c > e100) & (e20 > e100); up[:100] = False
        T = {}
        for nm, sec in (("1s", 3600), ("4s", 14400), ("12s", 43200)):
            g = f if nm == "12s" else resample(m, sec); st = np.append(g.idx.searchsorted(np.arange(len(g.c))), len(m.t))
            if nm != "12s": T["FIB " + nm] = fib(m, g, st, cfg.spread)
            if nm != "1s": T["RSI " + nm] = div(m, g, st, cfg.spread)
        T["TOKYO dar"] = tokyo(m, cfg.spread, .0018, .0027); T["TOKYO hepsi"] = tokyo(m, cfg.spread, 0, .0027)
        for n, x in T.items():
            for i, r, g0 in x:
                if (m.t[i] >= CUT) != son: continue
                res.append((n, "yalin", s, m.t[i], r, g0))
                if f.idx[i] > 0 and up[f.idx[i] - 1]: res.append((n, "bizim", s, m.t[i], r, g0))
    return res


def stat(x):
    r = np.array([v[4] for v in x]); g = np.array([v[5] for v in x]); k = (np.array([v[3] for v in x]) // 2626560).astype(int); k -= k.min()
    se = (np.bincount(k, r - r.mean()) ** 2).sum() ** .5 / len(r); return len(r), r.mean(), se, r.mean() / se, g.mean(), 100 * (r > 0).mean()


if __name__ == "__main__":
    son = sys.argv[1:2] == ["son"]; want = sys.argv[2:]
    with ProcessPoolExecutor(4) as ex: R = [x for r in ex.map(job, [(s, son) for s in SYMBOLS]) for x in r]
    for n in dict.fromkeys(v[0] for v in R):
        for w in ("yalin", "bizim"):
            if want and f"{n} {w}" not in want: continue
            x = [v for v in R if v[0] == n and v[1] == w]
            if len(x) < 10: print(n, w, len(x)); continue
            a = stat(x); print(f"{n:<12}{w:<6}{a[0]:>6} islem net {a[1]:>6.3f}R +-{a[2]:.3f} t={a[3]:>5.2f} | maliyetsiz {a[4]:>6.3f}R | kazanan %{a[5]:.0f}{'  GECTI' if a[1] > 0 and a[3] > 2 else ''}")
