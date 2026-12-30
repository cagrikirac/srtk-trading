"""gercek_maliyet.md: python analiz/gercek_maliyet.py video|halftrend|cot|bot|samuray"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from srtk.blind import SYMBOLS
Mj = json.loads((Path(__file__).parent.parent / "data" / "maliyet.json").read_text())


def cost(s):
    x = Mj[s]; return (x["medyan"] + x["p90"]) / 2 + 7e-5 * x["px"], max(0., -(x["yillik"][0] + x["yillik"][1]) / 200)


def job(a):
    kind, s = a; sp, carry = cost(s); cfg = replace(SYMBOLS[s], spread=sp)
    if kind in ("video", "halftrend"):
        import video_test as V
        old = V.run_trade
        def rt(m, i, en, st, tg, days, sp_, c=.02): return old(m, i, en, st, tg, days, sp_, 0 if c == 0 else carry)
        V.run_trade = rt; V.SYMBOLS = {s: cfg}
        if kind == "video": return [(f"{x[0]} {x[1]}", *x[2:6]) for x in V.job((s, False))]
        import halftrend_test as H
        H.SYMBOLS = {s: cfg}; return [(f"HT gamma {x[0]} hedef {x[1]}", *x[2:6]) for x in H.job((s, "gercek"))]
    if kind == "bot":
        from srtk.engine import run
        from srtk.mt5_data import load
        m = load(s, "M1"); return [("BOT", s, t.entry_t, t.r, t.r + sp / abs(t.entry - t.stop0)) for t in run(m, cfg).trades if t.reason != "OPEN"]
    import v2_ara as Q, samuray_v2 as Z
    Q.CARRY = carry; D = Q.rows(s, cfg); Q.CARRY = 0; free = {(v["t"], v["sd"]): v[Z.K] for v in Q.rows(s, replace(cfg, spread=1e-12))}
    out = []
    for v in D:
        r = (s, v["t"], v[Z.K], free.get((v["t"], v["sd"]), np.nan)); out.append(("SAMURAY v1", *r))
        if Z.ok(v): out.append(("SAMURAY v2", *r))
    return out


def stat(x, days=30.4):
    r, g = np.array([v[3] for v in x]), np.array([v[4] for v in x]); k = np.array([v[2] for v in x]) // (days * 86400); k = (k - k.min()).astype(int)
    se = (np.bincount(k, r - r.mean()) ** 2).sum() ** .5 / len(r); return len(r), r.mean(), se, r.mean() / se, np.nanmean(g)


if __name__ == "__main__":
    kind = sys.argv[1]
    if kind == "cot":
        import cot_test as T
        o = T.trade
        def tr(m, i, atr, side, sc):
            x, _, raw = o(m, i, atr, side, 0); en = abs(m.o[i]); return x, raw - (sc[0] + en * sc[1] * (m.t[x] - m.t[i]) / 31536000) / (3 * atr), raw
        T.trade = tr
        class W:
            def __init__(s, v): s.spread = v
        T.SYMBOLS = {s: W(cost(s)) for s in T.PAIR.values()}; R = [(f"COT {v[0]}", v[1], v[3], v[4], v[5]) for v in T.run("gercek")]
    else:
        with ProcessPoolExecutor(4) as ex: R = [x for r in ex.map(job, [(kind, s) for s in SYMBOLS]) for x in r]
    for n in dict.fromkeys(v[0] for v in R):
        x = [v for v in R if v[0] == n]
        if len(x) < 20: continue
        a = stat(x, 91 if kind == "cot" else 30.4); print(f"{n:<26}{a[0]:>6} islem yeni maliyet {a[1]:>6.3f} +-{a[2]:.3f} t={a[3]:>5.2f} | maliyetsiz {a[4]:>6.3f}")
