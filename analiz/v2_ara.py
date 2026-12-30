"""Samuray v1'in zayif yerleri: 14 eski parite, 4 hucre (iki parite grubu x 2022 oncesi/sonrasi). Maliyet: spread + yilda %2 tasima."""
import pickle, sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import parca as P
from srtk.bars import ny_offset as NY
CARRY = .02


def outcome(m, i, en, st, tp, days, sp, be=None):
    """long; +be R'de stop girise (istenirse). Net R ve sure (gun)."""
    R = en - st; end = min(i + 1 + int(days * 1440), len(m.t)); l, h = m.l[i + 1:end], m.h[i + 1:end]
    ks = P.first(l <= st); kt = P.first(h >= en + tp * R) if tp else None
    if be:
        kb = P.first(h >= en + be * R)
        if kb is not None and (ks is None or kb < ks):
            k2 = P.first(l[kb + 1:] <= en); ks = None if k2 is None else kb + 1 + k2; loss = 0.
        else: loss = -1.
    else: loss = -1.
    if kt is not None and (ks is None or kt < ks): r, k = float(tp), kt
    elif ks is not None: r, k = loss, ks
    else: r, k = (m.c[end - 1] - en) / R, end - i - 2
    d = (m.t[min(i + 1 + k, len(m.t) - 1)] - m.t[i]) / 86400
    return r - (sp + abs(en) * CARRY * d / 365) / R, d


X = {"3R 45g (v1)": (3, 45, None), "2R 45g": (2, 45, None), "5R 45g": (5, 45, None), "3R 5g": (3, 7, None), "3R 10g": (3, 14, None), "hedefsiz 10g": (None, 14, None), "3R, 1.5R'de girise": (3, 45, 1.5)}


def rows(s, cfg):
    base = P.load(s, "M1"); out = []
    for sd, m, sg in (("LONG", base, 1), ("SHORT", base.mirrored(), -1)):
        f = P.resample(m, 43200, cfg.anchor_hour); e10, e20, e100, a = (P.ema(f.c, 10), P.ema(f.c, 20), P.ema(f.c, 100), P.atr(f)); al = P.ema(a, 100)
        age = np.zeros(len(f.c), int)
        for q in range(1, len(f.c)): age[q] = age[q - 1] + 1 if f.c[q] > e100[q] else 0
        P.E.FLAGS = ()
        for t in P.E._run_long(m, replace(cfg, touch_tol_atr=99.), sd).trades:
            i, en = t.entry_i, sg * t.entry; b = int(f.idx[i]) - 1; tb = t.top_bar; tm = int(f.idx.searchsorted(tb)); tm += int(m.h[tm:i].argmax())
            low = min(float(m.l[tm:i + 1].min()), t.mb.low); R, A, top = en - low, a[b], sg * t.top12
            if R <= 0 or i + 2 > len(m.t): continue
            v = dict(s=s, sd=sd, t=t.entry_t, kind=t.kind, stop=R / A, derinlik=(top - low) / A, tepeye=(top - en) / R, geri=(top - low) / max(top - e100[b], 1e-9),
                     yelpaze=(e10[b] - e20[b]) / A, trend=(e20[b] - e100[b]) / A, yas=float(age[b]), bekleme=float(b - tb), oynaklik=A / al[b],
                     ema10=(low - e10[b]) / A, maliyet=cfg.spread / R, saat=int((t.entry_t + int(NY(np.array([t.entry_t]))[0])) % 86400 // 3600))
            for n, (tp, d, be) in X.items(): v[n], v["gun " + n] = outcome(m, i, en, low, tp, d, cfg.spread, be)
            out.append(v)
    return out


def job(s): return rows(s, P.CONFIGS.get(s) or P.CROSS[s])


def cell(r): return f"{len(r):>4} {r.mean():>6.2f}" if len(r) > 9 else f"{len(r):>4}    - "


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: D = [v for r in ex.map(job, list(P.CONFIGS) + list(P.CROSS)) for v in r]
    pickle.dump(D, open("data/v2_ara.pkl", "wb"))
    g = lambda k: np.array([v[k] for v in D]); old = np.array([v["s"] in P.CONFIGS for v in D]); late = g("t") >= P.CUT
    C = [old & ~late, old & late, ~old & ~late, ~old & late]; r = g("3R 45g (v1)")
    def show(n, q, r=r):
        x = r[q]; print(f"{n:<24}{len(x):>5} {x.mean():>6.3f}+-{x.std(ddof=1) / len(x) ** .5:.3f} | " + " | ".join(cell(r[q & c]) for c in C))
    A = np.ones(len(D), bool); print("                         tum        | eski once | eski sonra | yeni once | yeni sonra")
    for n in X: show(n, A, g(n))
    print("ortalama sure (gun)", round(g("gun 3R 45g (v1)").mean(), 1))
    for k in ("sd", "kind"):
        for v in sorted(set(g(k))): show(v, g(k) == v)
    for k in ("stop", "derinlik", "tepeye", "geri", "yelpaze", "trend", "yas", "bekleme", "oynaklik", "ema10", "maliyet"):
        x = g(k); lo, hi = np.quantile(x, [1 / 3, 2 / 3])
        show(f"{k} < {lo:.2f}", x < lo); show(f"{k} orta", (x >= lo) & (x < hi)); show(f"{k} > {hi:.2f}", x >= hi)
    h = g("saat")
    for n, a, b in (("asya 18-03", 18, 27), ("londra 03-08", 3, 8), ("new york 08-17", 8, 17)): show(n, ((h >= a) & (h < b)) | ((h + 24 >= a) & (h + 24 < b)))
