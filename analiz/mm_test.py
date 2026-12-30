"""mm_kurallari.md testi. python analiz/mm_test.py ref | dev | son A2 [B3 ...]"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent.parent))
from srtk.backtest import CONFIGS
from srtk.bars import atr, ema, ny_offset, resample
from srtk.mt5_data import load

u = lambda s: int(np.datetime64(s, "s").astype("int64"))
CUT = u("2023-01-01")
REF = [("AUDUSD", "SHORT", "2026-12-04T04:58", "gercek"), ("XAUUSD", "SHORT", "2026-11-24T15:10", "gercek"), ("EURUSD", "LONG", "2026-08-19T12:33", "gercek"),
       ("EURUSD", "SHORT", "2026-09-16T18:00", "backtest"), ("EURUSD", "SHORT", "2026-09-22T06:19", "backtest"),
       ("EURUSD", "SHORT", "2026-09-28T10:13", "backtest"), ("EURUSD", "SHORT", "2026-10-01T02:07", "backtest")]


def sim(m, i, stop, tp, end):
    en = m.o[i]; risk = en - stop
    a = np.flatnonzero(m.l[i:end] <= stop); b = np.flatnonzero(m.h[i:end] >= en + tp * risk)
    a = a[0] if len(a) else 10**9; b = b[0] if len(b) else 10**9
    if b < a: return float(tp)
    return -1.0 if a < 10**9 else (m.c[end - 1] - en) / risk


def scan(m, cfg):
    f, g = resample(m, 43200, cfg.anchor_hour), resample(m, 3600)
    e10, e20, e100, a = ema(f.c, 10), ema(f.c, 20), ema(f.c, 100), atr(f)
    nb = len(g.c)
    first = np.r_[g.idx.searchsorted(np.arange(nb)), len(m.t)]     # 1s mumun ilk dakikasi
    b12 = f.idx[first[:-1]]
    ny = ((m.t + ny_offset(m.t)) % 86400) // 3600
    typ = (g.h + g.l + g.c) / 3
    up = (f.c > e100) & (e20 > e100)
    out, state = [], {}
    on = False; seen = 0; done = set(); piv = []
    for q in range(1, nb - 1):
        b = int(b12[q])
        if b != seen:
            seen, c = b, b - 1
            if c >= 101:
                if up[c] and f.c[c] > f.o[c] and f.h[c] - f.l[c] >= 1.5 * a[c - 1] and f.h[c] > max(e10[c], e20[c]):
                    s = int(np.searchsorted(b12, c)); on = True; done = set(); piv = []; base = float(f.l[c])
                    tot, n = float(typ[s:q].sum()), q - s
                    top = float(g.h[s:q].max()); ti = s + int(g.h[s:q].argmax())
                elif not up[c]: on = False
        if not on: continue
        tot += typ[q]; n += 1; cost = tot / n; A = a[b - 1]
        state[q] = (cost, A)
        if g.h[q] > top: top, ti, piv = float(g.h[q]), q, []; continue
        if g.c[q] < base: on = False; continue
        p = q - 3
        if p - 3 > ti and g.l[p] == g.l[p - 3:q + 1].min(): piv.append([float(g.l[p]), 0])
        sig = []
        r = slice(max(q - 2, ti + 1), q + 1)
        low = float(g.l[ti:q + 1].min())
        if g.l[r].min() <= cost < g.c[q] and g.c[q] > g.o[q]: sig.append("A")
        for v in piv[:]:
            if g.l[q] < v[0] and not v[1]: v[1] = q
            if v[1]:
                if q - v[1] > 2: piv.remove(v)
                elif g.c[q] > v[0]:
                    sig.append("B")
                    if g.l[v[1]:q + 1].min() <= cost: sig.append("C")
                    piv.remove(v)
        i = int(first[q + 1])
        if ny[i] == 17: continue
        for k in set(sig) - done:
            stop = min(low, m.o[i] - .15 * A)
            if stop < m.o[i] < top:
                done.add(k); out.append((k, i, stop, A))
    return out, state, g, up[f.idx - 1] & (f.idx > 101)


def job(arg):
    s, part = arg
    base, cfg, res = load(s, "M1"), CONFIGS[s], []
    rng = np.random.default_rng(1)
    for sd in ("LONG", "SHORT"):
        m = base if sd == "LONG" else base.mirrored()
        out, _, _, ok = scan(m, cfg)
        ok = np.flatnonzero(ok)
        for k, i, stop, A in out:
            t = int(m.t[i])
            if (t >= CUT) != (part == "son"): continue
            R = m.o[i] - stop; k0 = cfg.spread / R
            z = ok[ok.searchsorted(m.t.searchsorted(t - 90 * 86400)):ok.searchsorted(m.t.searchsorted(t + 90 * 86400))]
            for tp in (2, 3):
                r = sim(m, i, stop, tp, min(i + 45 * 1440, len(m.t))) - k0
                nul = np.mean([sim(m, j, m.o[j] - R, tp, min(j + 45 * 1440, len(m.t))) for j in rng.choice(z, 20)]) - k0
                res.append((f"{k}{tp}", s, sd, t, r, nul))
    return res


def line(n, x):
    if len(x) < 3: return f"{n:<20}{len(x)}"
    r, z = np.array([v[4] for v in x]), np.array([v[5] for v in x]); d = r - z; e = lambda v: v.std(ddof=1) / len(v) ** .5
    return f"{n:<20}{len(r):>5} islem ort {r.mean():>6.3f}+-{e(r):.3f} | rastgele {z.mean():>6.3f} | fark {d.mean():>6.3f}+-{e(d):.3f} | kazanan %{100 * (r > 0).mean():.0f}"


if __name__ == "__main__":
    part = sys.argv[1]
    if part == "ref":
        for s, sd, t, n in REF:
            m = load(s, "M1"); q = (m.t > u(t) - 400 * 86400) & (m.t < u(t) + 5 * 86400); m = type(m)(*(x[q] for x in (m.t, m.o, m.h, m.l, m.c)))
            m = m if sd == "LONG" else m.mirrored()
            _, st, g, _ = scan(m, CONFIGS[s]); q = int(g.idx[m.t.searchsorted(u(t))]) - 1
            if q not in st: print(s, sd, t, n, "bu tanimla kurulum yok"); continue
            cost, A = st[q]; x = np.array([(g.c[k] - v[0]) / v[1] for k, v in st.items()])
            v = (g.c[q] - cost) / A; back = (g.l[max(q - 24, 0):q + 1].min() - cost) / A
            print(f"{s} {sd} {t} {n}: giris maliyetten {v:+.2f} ATR, son 1 gunun dibi {back:+.2f} ATR (tum kurulum anlari ortanca {np.median(x):+.2f})")
    else:
        with ProcessPoolExecutor(4) as ex: R = [x for r in ex.map(job, [(s, part) for s in CONFIGS]) for x in r]
        for k in sys.argv[2:] or ("A2", "A3", "B2", "B3", "C2", "C3"):
            x = [v for v in R if v[0] == k]; print(line(k, x))
            print(line("   doviz", [v for v in x if v[1][:2] != "XA"])); print(line("   altin+gumus", [v for v in x if v[1][:2] == "XA"]))
