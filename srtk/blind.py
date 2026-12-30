"""Kapali test: grafik karar aninda kesilir; parite, tarih ve botun gorusu gizlidir.

python -m srtk.blind              -> kapali_test.html + data/kapali_key.json (cevap anahtari, gonderilmez)
python -m srtk.blind puan DOSYA   -> trader'in cevaplarini gercek fiyatlarla hesaplar
"""
import json
import random
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from . import engine
from .backtest import CONFIGS
from .bars import ema, ny_offset, resample
from .engine import Config
from .mt5_data import DATA, load
from .review import PERIODS, ROOT, frame_view
from .structure import Leg

C = Config
SYMBOLS = {**CONFIGS, "EURJPY": C(tick=.001, spread=.015), "GBPJPY": C(tick=.001, spread=.025), "AUDJPY": C(tick=.001, spread=.018),
           "NZDUSD": C(spread=.00015), "EURGBP": C(spread=.00012), "EURCHF": C(spread=.00018), "GBPAUD": C(spread=.00025),
           "GBPCAD": C(spread=.00025), "EURAUD": C(spread=.0002), "EURCAD": C(spread=.0002), "CADJPY": C(tick=.001, spread=.018),
           "NZDJPY": C(tick=.001, spread=.02), "CHFJPY": C(tick=.001, spread=.022), "AUDNZD": C(spread=.0002),
           "AUDCAD": C(spread=.00018), "GBPCHF": C(spread=.0002)}
LAST = 1782864000            # 1 Temmuz 2026: trader'in bilinen islemleri bundan sonra
SKIP_WHY = ("12s tepe gecildi", "rollover saati")
BARS = {"h12": 130, "h1": 220, "m10": 220}
ORDER_MIN, HOLD_MIN = 3 * 1440, 45 * 1440   # bekleyen emir ~3, islem ~45 islem gunu
DAY = 86400



def signals(m, cfg, side):
    """Botun aldigi ve eledigi sinyaller: (dakika, aldi mi, sebep, bot girisi, bot stopu)."""
    src = Path(engine.__file__).read_text(encoding="utf8").replace("from .", "from srtk.")
    mark = "        if why:\n"
    assert src.count(mark) == 1
    src = src.replace(mark, "        LOG.append((i, not why, why or '', entry, mb.low))\n" + mark)
    mod = type(sys)("srtk_blind_engine")
    sys.modules[mod.__name__] = mod
    mod.LOG = []
    exec(src, mod.__dict__)
    mod._run_long(m, replace(cfg, touch_tol_atr=.25), side)
    return mod.LOG


def candidates(arg):
    sym, n_yes, seed, used = arg
    rng, cfg, base = random.Random(f"{seed}{sym}"), SYMBOLS[sym], load(sym, "M1")
    pool = []
    for side, m, sg in (("LONG", base, 1), ("SHORT", base.mirrored(), -1)):
        pool += [(i, ok, why, side, sg * en, sg * st) for i, ok, why, en, st in signals(m, cfg, side)
                 if why not in SKIP_WHY and base.t[i] < LAST and base.t[i] > base.t[0] + 200 * DAY
                 and abs(en - st) >= 5 * cfg.spread and not any(abs(base.t[i] - u) < 10 * DAY for u in used)]
    pool.sort()
    rng.shuffle(pool)
    out, need = [], {True: n_yes, False: 1}
    for x in pool:
        if need[x[1]] and all(abs(base.t[x[0]] - base.t[y[0]]) > 30 * DAY for y in out):
            out.append(x)
            need[x[1]] -= 1
    frames = {"h12": resample(base, 43200, cfg.anchor_hour), "h1": resample(base, 3600), "m10": resample(base, 600)}
    emas = {k: [ema(f.c, p) for p in PERIODS] for k, f in frames.items()}
    items = []
    for i, ok, why, side, en, st in out:
        now = float(base.c[i])
        k = 100 / now             # fiyat 100'e cevrilir, parite anlasilmaz
        local = int(base.t[i] + ny_offset(base.t[i:i + 1])[0])
        view = {"clock": local % (7 * DAY) // 60}   # yalnizca haftanin gunu ve saat
        for name, f in frames.items():
            v = frame_view(base, f, emas[name], i, now, int(f.idx[i]) - BARS[name], 9)
            view[name] = {"b": [[round(p * k, 3) for p in b] for b in v["bars"]], "e": [[round(p * k, 3) for p in e] for e in v["ema"]],
                          "t": [(t - local) // 60 for t in v["t"]]}
        items.append((view, {"sym": sym, "t": int(base.t[i]), "scale": k, "bot": ok, "why": why, "side": side, "entry": en, "stop": st}))
    return items


def make(seed=11):
    old = json.loads((DATA / "review_key.json").read_text(encoding="utf8"))
    syms = list(SYMBOLS)
    random.Random(seed).shuffle(syms)
    args = [(s, 2 if n < 12 else 1, seed, [k["entry_t"] for k in old if k["sym"] == s]) for n, s in enumerate(syms)]
    with ProcessPoolExecutor(4) as ex:
        items = [x for r in ex.map(candidates, args) for x in r]
    random.Random(seed).shuffle(items)
    html = (Path(__file__).parent / "blind_template.html").read_text(encoding="utf8")
    out = ROOT / "kapali_test.html"
    out.write_text(html.replace("/*DATA*/[]", json.dumps([v for v, _ in items], separators=(",", ":"))), encoding="utf8")
    (DATA / "kapali_key.json").write_text(json.dumps([k for _, k in items], indent=1), encoding="utf8")
    print(f"{out.name}: {len(items)} kurulum, bot aldi {sum(k['bot'] for _, k in items)}, {out.stat().st_size / 1e6:.2f} MB")


def simulate(m, i, side, spread, stop, entry=None, half=None, target=None):
    """Karar i dakikasinin kapanisinda. Net R; emir dolmazsa None. Ayni dakikada stop once sayilir."""
    if side == "SHORT":
        m = m.mirrored()
        stop, entry, half, target = (None if x is None else -x for x in (stop, entry, half, target))
    j = i + 1
    if entry is None:
        entry = float(m.o[j])
    else:
        a = slice(j, j + ORDER_MIN)
        hit = np.flatnonzero((m.l[a] <= entry) & (m.h[a] >= entry))
        if not len(hit):
            return None
        j += int(hit[0])
    risk = entry - stop
    if risk <= 0:
        return None
    end = min(j + HOLD_MIN, len(m.t))
    f1 = resample(m.cut(end), 3600)
    leg, cur, size, got = Leg(j, float(m.h[j]), f1.idx), stop, 1.0, 0.0
    cost = spread / risk
    for q in range(j, end):
        hi, lo = float(m.h[q]), float(m.l[q])
        if lo <= cur:
            return got + size * (min(cur, float(m.o[q])) - entry if q > j else cur - entry) / risk - cost
        if q == j:
            continue
        if half is not None and size == 1 and hi >= half:
            got, size, cur = .5 * (half - entry) / risk, .5, max(cur, entry)
        if target is not None:
            if hi >= target:
                return got + size * (target - entry) / risk - cost
        else:
            mb = leg.step(q, hi, lo)
            if mb:
                cur = max(cur, mb.low)
    return got + size * (float(m.c[end - 1]) - entry) / risk - cost


NUM = r"(\d+(?:[.,]\d+)?)"


def parse(text):
    """'7) LONG | giriş ŞİMDİ | stop 99.120 | yarı 100.9 | hedef MB' satirlarini okur."""
    out = {}
    for line in text.splitlines():
        line = line.split("| not:")[0]
        g = re.match(r"\s*(\d+)\)\s*(LONG|SHORT|GİRMEM)", line)
        if not g:
            continue
        val = lambda name: (lambda x: float(x.group(1).replace(",", ".")) if x else None)(re.search(name + r"\s+" + NUM, line))
        out[int(g.group(1))] = {"side": g.group(2), "entry": val("giriş"), "stop": val("stop"), "half": val("yarı"), "target": val("hedef")}
    return out


def _score(arg):
    sym, rows = arg
    m, sp, out = load(sym, "M1"), SYMBOLS[sym].spread, []
    for no, key, a in rows:
        i = int(m.t.searchsorted(key["t"]))
        bot = simulate(m, i, key["side"], sp, key["stop"], target=key["entry"] + 3 * (key["entry"] - key["stop"]))
        r = None
        if a and a["side"] != "GİRMEM":
            p = {k: None if a[k] is None else a[k] / key["scale"] for k in ("entry", "stop", "half", "target")}
            r = simulate(m, i, a["side"], sp, **p)
        out.append((no, key, a, r, bot))
    return out


def score(path):
    keys = json.loads((DATA / "kapali_key.json").read_text(encoding="utf8"))
    ans, by = parse(Path(path).read_text(encoding="utf8")), {}
    for n, k in enumerate(keys, 1):
        by.setdefault(k["sym"], []).append((n, k, ans.get(n)))
    with ProcessPoolExecutor(4) as ex:
        rows = sorted((x for r in ex.map(_score, by.items()) for x in r), key=lambda x: x[0])

    def show(name, r):
        r = np.array([x for x in r if x is not None])
        se = r.std(ddof=1) / len(r) ** .5 if len(r) > 1 else 0
        print(f"{name:<34}{len(r):>3} islem" + (f"  toplam {r.sum():>6.1f}R  ort {r.mean():>6.3f} +- {se:.3f}  kazanan %{100 * (r > 0).mean():.0f}" if len(r) else ""))
    for no, k, a, r, bot in rows:
        d = str(np.int64(k["t"]).astype("datetime64[s]"))[:16]
        print(f"{no:>2} {k['sym']} {d} {'CEVAP YOK' if not a else a['side']:<9} {'' if r is None else f'{r:+.2f}R'}")
    took = [x for x in rows if x[2] and x[2]["side"] != "GİRMEM"]
    print("Dolmayan emir:", sum(x[3] is None for x in took))
    show("Trader", [x[3] for x in took])
    show("Sinyal (3R), trader girdi", [x[4] for x in took])
    show("Sinyal (3R), trader girmedi", [x[4] for x in rows if x[2] and x[2]["side"] == "GİRMEM"])


if __name__ == "__main__":
    score(sys.argv[2]) if sys.argv[1:2] == ["puan"] else make()
