"""samuray_kurallari.md: python analiz/samuray.py [eski]"""
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import parca as P
KEY = ("kirilim", "12s geri cekilme dibi", "3R")


def job(s):
    base = P.load(s, "M1"); cfg = P.CONFIGS.get(s) or P.CROSS[s]; rng = np.random.default_rng(1); new, old = [], []
    for sd, m, sg in (("LONG", base, 1), ("SHORT", base.mirrored(), -1)):
        f = P.resample(m, 43200, cfg.anchor_hour); e20, e100, a = P.ema(f.c, 20), P.ema(f.c, 100), P.atr(f)
        ends = np.append(f.idx.searchsorted(np.arange(1, len(f.c))), len(m.t))
        up = np.r_[False, (f.c > e20)[:-1] & (e20 > e100)[:-1]]; up[:101] = False; ok = np.flatnonzero(up[f.idx])
        P.E.FLAGS = ()
        old += [(s, "", sd, t.entry_t, 0, t.r) for t in P.E._run_long(m, cfg, sd).trades if t.reason != "OPEN"]
        for t in P.E._run_long(m, replace(cfg, touch_tol_atr=99.), sd).trades:
            r = P.sims(m, f, e20, ends, a, t, sg, cfg.spread).get(KEY)
            if r is None: continue
            i, en = t.entry_i, sg * t.entry; tm = int(f.idx.searchsorted(t.top_bar)); tm += int(m.h[tm:i].argmax())
            R = en - min(float(m.l[tm:i + 1].min()), t.mb.low); w = 90 * 86400
            z = ok[ok.searchsorted(m.t.searchsorted(t.entry_t - w)):ok.searchsorted(m.t.searchsorted(t.entry_t + w))]
            if len(z) < 100: continue
            q = []
            for j in rng.choice(z, 20):
                e = min(j + 45 * 1440, len(m.t)); x = m.c[j]
                ks, kt = P.first(m.l[j + 1:e] <= x - R), P.first(m.h[j + 1:e] >= x + 3 * R)
                q.append(3. if kt is not None and (ks is None or kt < ks) else -1. if ks is not None else (m.c[e - 1] - x) / R)
            new.append((s, "", sd, t.entry_t, r - np.mean(q) + cfg.spread / R, r))
    return new, old


if __name__ == "__main__":
    S = list(P.CONFIGS) if sys.argv[1:] == ["eski"] else list(P.CROSS)
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(job, S))
    new, old = [v for a, _ in R for v in a], [v for _, b in R for v in b]
    for s in S: print(f"{s:<8} samuray {P.st([v for v in new if v[0] == s])} | mevcut bot {P.st([v for v in old if v[0] == s])}")
    d = np.array([v[4] for v in new]); r = np.array([v[5] for v in new])
    print("HEPSI samuray", P.st(new), "t=", round(r.mean() / r.std(ddof=1) * len(r) ** .5, 2), "kazanan %", round(100 * (r > 0).mean()), "toplam", round(r.sum(), 1))
    print("rastgeleden fark", round(d.mean(), 3), "+-", round(d.std(ddof=1) / len(d) ** .5, 3)); print("mevcut bot", P.st(old)); print("2022 oncesi | sonrasi", P.two(new))
    for x in ("LONG", "SHORT"): print(x, P.st([v for v in new if v[2] == x]))
