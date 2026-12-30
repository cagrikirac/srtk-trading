"""Stratejiyi parcalarina ayirir: hangi kural, giris yeri, stop ve cikis ne katiyor?"""
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
import numpy as np
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from srtk.backtest import CONFIGS
from srtk.bars import atr, ema, resample
from srtk.engine import Config
from srtk.mt5_data import load

src = (ROOT / "srtk/engine.py").read_text(encoding="utf8").replace("from .", "from srtk.")
for a, b in (("elif not has_two_mb(", "elif 'no10' not in FLAGS and not has_two_mb("),
             ("elif f1.idx[i] < 1 or e1max[f1.idx[i] - 1] >= entry:", "elif f1.idx[i] < 1 or ('noema' not in FLAGS and e1max[f1.idx[i] - 1] >= entry):"),
             ('elif kind == "2MB" and setup.slope is not None:', 'elif "noline" not in FLAGS and kind == "2MB" and setup.slope is not None:')):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
E = type(sys)("eng"); sys.modules["eng"] = E; E.FLAGS = (); exec(src, E.__dict__)
V = {"simdiki": ((), {}), "10dk sarti yok": (("no10",), {}), "1s EMA sarti yok": (("noema",), {}), "EMA10 temasi yok": ((), dict(touch_tol_atr=99.)),
     "cizgi beklenmez": (("noline",), dict(break_atr_1h=0.)), "sert mum sarti yok": ((), dict(impulse_atr=0.)),
     "hepsi gevsek": (("no10", "noema", "noline"), dict(touch_tol_atr=.25, break_atr_1h=0.))}
ENTRY, STOP, EXIT = ("kirilim", "yari geri cekilme"), ("MB dibi", "12s geri cekilme dibi"), ("2R", "3R", "5R", "12s EMA20")
CUT = int(np.datetime64("2022-01-01", "s").astype("int64"))
CROSS = dict(EURJPY=Config(tick=.001, spread=.015), GBPJPY=Config(tick=.001, spread=.025), AUDJPY=Config(tick=.001, spread=.018),
             NZDUSD=Config(spread=.00015), EURGBP=Config(spread=.00012), EURCHF=Config(spread=.00018))


def first(x): 
    k = np.flatnonzero(x); return int(k[0]) if len(k) else None


def sims(m, f, e20, ends, a, t, sg, sp):
    i, top_b = t.entry_i, t.top_bar; en0, mblow = sg * t.entry, t.mb.low; b = int(f.idx[i]); out = {}
    tm = int(f.idx.searchsorted(top_b)); tm += int(m.h[tm:i].argmax()) if i > tm else 0
    plow = min(float(m.l[tm:i + 1].min()), mblow)
    for en_n in ENTRY:
        if en_n == "kirilim": j, en = i, en0
        else:
            en = (en0 + mblow) / 2; w = m.l[i + 1:i + 1 + 1440]; k = first(w <= en)  # 1 gun gecerli emir
            if k is None: continue
            j = i + 1 + k
        for st_n, st in zip(STOP, (mblow, plow)):
            R = en - st
            if R < .05 * a[b - 1]: continue
            end = min(j + 45 * 1440, len(m.t)); s0 = j if en_n != "kirilim" else j + 1
            ks = first(m.l[s0:end] <= st); ks = 10**9 if ks is None else ks
            for ex in EXIT:
                if ex[-1] == "R":
                    n = float(ex[:-1]); kt = first(m.h[j + 1:end] >= en + n * R); kt = 10**9 if kt is None else kt + (j + 1 - s0)
                    r = n if kt < ks else (-1. if ks < 10**9 else (m.c[end - 1] - en) / R)
                else:
                    q = int(f.idx[j]); r = None
                    while q < len(f.c) - 1:
                        if ks < 10**9 and s0 + ks < ends[q]: r = -1.; break
                        if f.c[q] < e20[q]: r = (f.c[q] - en) / R; break
                        q += 1
                    if r is None: continue
                out[en_n, st_n, ex] = r - sp / R
    return out


def job(arg):
    s, names = arg; base = load(s, "M1"); cfg = CONFIGS.get(s) or CROSS[s]; rows = []
    for sd, m, sg in (("LONG", base, 1), ("SHORT", base.mirrored(), -1)):
        f = resample(m, 43200, cfg.anchor_hour); e20, a = ema(f.c, 20), atr(f); ends = np.append(f.idx.searchsorted(np.arange(1, len(f.c))), len(m.t))
        for n in names:
            E.FLAGS, kw = V[n]
            for t in E._run_long(m, replace(cfg, **kw), sd).trades:
                if t.reason == "OPEN": continue
                rows.append((s, n, sd, t.entry_t, ("motor",), t.r))
                rows += [(s, n, sd, t.entry_t, k, r) for k, r in sims(m, f, e20, ends, a, t, sg, cfg.spread).items()]
    return rows


def st(x):
    r = np.array([v[5] for v in x]); return f"{len(r):>5} {r.mean():>6.3f}+-{r.std(ddof=1) / len(r) ** .5:.3f}" if len(r) > 5 else f"{len(r):>5}      -       "


def two(x): return st([v for v in x if v[3] < CUT]) + " | " + st([v for v in x if v[3] >= CUT])


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = [x for r in ex.map(job, [(s, list(V)) for s in CONFIGS]) for x in r]
    print("KURAL (motor cikisi)        2022 oncesi | 2022 ve sonrasi")
    for n in V: print(f"{n:<22}", two([v for v in R if v[1] == n and v[4] == ("motor",)]))
    for n in ("simdiki", "hepsi gevsek"):
        print("---", n)
        for e in ENTRY:
            for s in STOP:
                for x in EXIT: print(f"{e + ' / ' + s + ' / ' + x:<52}", two([v for v in R if v[1] == n and v[4] == (e, s, x)]))
