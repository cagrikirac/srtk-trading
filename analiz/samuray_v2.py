"""samuray_v2_kurallari.md: python analiz/samuray_v2.py eski | sinav"""
import pickle, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import parca as P
import v2_ara as Q
from srtk.engine import Config
C = Config
EXAM = dict(GBPAUD=C(spread=.00025), GBPCAD=C(spread=.00025), EURAUD=C(spread=.0002), EURCAD=C(spread=.0002), CADJPY=C(tick=.001, spread=.018),
            NZDJPY=C(tick=.001, spread=.02), CHFJPY=C(tick=.001, spread=.022), AUDNZD=C(spread=.0002), AUDCAD=C(spread=.00018), GBPCHF=C(spread=.0002))
K = "3R 45g (v1)"
ok = lambda v: v["yelpaze"] <= .85 and v["trend"] <= 2.5 and v["oynaklik"] >= .95 and v["maliyet"] <= .04


def job(s):
    cfg = EXAM[s]; D = Q.rows(s, cfg); base = P.load(s, "M1"); rng = np.random.default_rng(1)
    for sd, m in (("LONG", base), ("SHORT", base.mirrored())):
        f = P.resample(m, 43200, cfg.anchor_hour); e20, e100, a = P.ema(f.c, 20), P.ema(f.c, 100), P.atr(f)
        up = np.r_[False, (f.c > e20)[:-1] & (e20 > e100)[:-1]]; up[:101] = False; z0 = np.flatnonzero(up[f.idx]); w = 90 * 86400
        for v in D:
            if v["sd"] != sd or not ok(v): continue
            z = z0[z0.searchsorted(m.t.searchsorted(v["t"] - w)):z0.searchsorted(m.t.searchsorted(v["t"] + w))]
            z = z[z < len(m.t) - 10]
            if len(z) > 100: v["rast"] = np.mean([Q.outcome(m, j, m.c[j], m.c[j] - v["stop"] * a[f.idx[j] - 1], 3, 45, cfg.spread)[0] for j in rng.choice(z, 20)])
    return D


def line(n, r):
    r = np.array(r); se = r.std(ddof=1) / len(r) ** .5
    return f"{n:<22}{len(r):>5} islem {r.mean():>6.3f}+-{se:.3f} t={r.mean() / se:>5.2f} toplam {r.sum():>6.1f}R kazanan %{100 * (r > 0).mean():.0f}"


if __name__ == "__main__":
    if sys.argv[1] == "eski": D = pickle.load(open("data/v2_ara.pkl", "rb"))
    else:
        with ProcessPoolExecutor(4) as ex: D = [v for r in ex.map(job, list(EXAM)) for v in r]
    v2 = [v for v in D if ok(v)]
    print(line("v1", [v[K] for v in D])); print(line("v2", [v[K] for v in v2])); print(line("v2'nin eledikleri", [v[K] for v in D if not ok(v)]))
    for n, q in (("  2022 oncesi", lambda v: v["t"] < P.CUT), ("  2022 ve sonrasi", lambda v: v["t"] >= P.CUT), ("  long", lambda v: v["sd"] == "LONG"), ("  short", lambda v: v["sd"] == "SHORT")): print(line("v2" + n, [v[K] for v in v2 if q(v)]))
    if sys.argv[1] != "eski":
        print(line("rastgeleden fark", [v[K] - v["rast"] for v in v2 if "rast" in v]))
        for s in EXAM: print(line(s, [v[K] for v in v2 if v["s"] == s]))
