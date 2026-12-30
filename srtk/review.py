"""Botun islemlerinden rastgele secip, SONUCU GOSTERMEYEN bir inceleme sayfasi uretir.

Kullanim: python -m srtk.review
Cikti   : inceleme.html (trader'a gonderilir), data/review_key.json (sonuclar, bizde kalir)
"""
import json
import random
from pathlib import Path

import numpy as np

from .bars import ema, ny_offset, resample
from .engine import Config, run
from .mt5_data import DATA, load

ROOT = Path(__file__).resolve().parent.parent
SYMBOLS = {
    "GBPUSD": (Config(spread=0.0001), 5),
    "XAGUSD": (Config(tick=0.001, spread=0.02, anchor_hour=18), 3),
}
PERIODS = (10, 20, 50, 100, 200)
SKIP = [("GBPUSD", 1787040000, 1787212800)]  # trader'in kendi ornegi (18-19 Agustos 2026)


def pick(trades, per_kind, rng):
    out = []
    for kind in ("2MB", "TREND"):
        pool = [t for t in trades if t.kind == kind and t.reason != "OPEN"]
        out += rng.sample(pool, per_kind)
    return out


def frame_view(m, f, emas, i, entry, first, digits):
    """Mumlar giris anina kadar; son mum yalnizca o ana kadarki fiyatla cizilir."""
    b = int(f.idx[i])
    s = int(f.idx.searchsorted(b))
    o = float(m.o[s])
    hs, ls = [o, entry], [o, entry]
    if i > s:
        hs.append(float(m.h[s:i].max()))
        ls.append(float(m.l[s:i].min()))
    first = max(first, 0)
    rows = [[float(x[k]) for x in (f.o, f.h, f.l, f.c)] for k in range(first, b)]
    rows.append([o, max(hs), min(ls), entry])
    lines = []
    for n, e in zip(PERIODS, emas):
        last = float(e[b - 1]) + 2 / (n + 1) * (entry - float(e[b - 1]))
        lines.append([round(float(v), digits) for v in e[first:b]] + [round(last, digits)])
    starts = np.searchsorted(f.idx, np.arange(first, b + 1))
    t = m.t[starts]
    return {"bars": [[round(v, digits) for v in r] for r in rows], "ema": lines,
            "t": (t + ny_offset(t)).tolist(), "first": first}


def view(sym, digits, m, frames, tr):
    f12, f1, f10, e12, e1, e10 = frames
    i, sign = tr.entry_i, 1 if tr.side == "LONG" else -1
    b12, b1, b10 = (int(f.idx[i]) for f in (f12, f1, f10))
    mb, p = tr.mb, lambda v: round(sign * v, digits)

    def box(f, x, name, end=None):
        return {"a": int(f.idx[x.top_i]), "b": int(f.idx[x.break_i if end is None else end]),
                "y1": p(x.high), "y2": p(x.low), "name": name}

    first1 = min(b1 - 90, int(f1.idx[(tr.mb1 or mb).top_i]) - 15)
    v12 = frame_view(m, f12, e12, i, tr.entry, min(b12 - 45, tr.top_bar - 25), digits)
    v1 = frame_view(m, f1, e1, i, tr.entry, max(first1, b1 - 260), digits)
    v10 = frame_view(m, f10, e10, i, tr.entry, max(int(f10.idx[mb.top_i]) - 30, b10 - 330), digits)
    main = "MB2" if tr.kind == "2MB" else "MB"
    v1["boxes"] = ([box(f1, tr.mb1, "MB1")] if tr.mb1 else []) + [box(f1, mb, main)]
    v10["boxes"] = [box(f10, mb, "1 saatlik " + main)]
    v12["top"] = {"bar": tr.top_bar, "y": round(tr.top12, digits)}
    if tr.line:
        v12["line"] = {"a": tr.top_bar, "y": tr.top12, "slope": sign * tr.line[1], "touch": tr.line[0]}
    t = np.array([tr.entry_t])
    return {"sym": sym, "side": tr.side, "kind": tr.kind, "digits": digits,
            "time": int((t + ny_offset(t))[0]), "entry": round(tr.entry, digits),
            "stop": round(tr.stop0, digits), "h12": v12, "h1": v1, "m10": v10}


def main(seed=7, per_kind=5):
    rng, items = random.Random(seed), []
    for sym, (cfg, digits) in SYMBOLS.items():
        m = load(sym, "M1")
        frames = [resample(m, 43200, cfg.anchor_hour), resample(m, 3600), resample(m, 600)]
        frames += [[ema(f.c, n) for n in PERIODS] for f in frames]
        ok = [t for t in run(m, cfg).trades
              if not any(s == sym and a <= t.entry_t < b for s, a, b in SKIP)]
        items += [(view(sym, digits, m, frames, t), t) for t in pick(ok, per_kind, rng)]
    rng.shuffle(items)
    html = (Path(__file__).parent / "review_template.html").read_text(encoding="utf8")
    data = json.dumps([v for v, _ in items], separators=(",", ":"))
    out = ROOT / "inceleme.html"
    out.write_text(html.replace("/*DATA*/[]", data), encoding="utf8")
    key = [{"no": n + 1, "sym": v["sym"], "side": t.side, "kind": t.kind, "entry_t": t.entry_t,
            "entry": t.entry, "stop": t.stop0, "exit": t.exit, "r": round(t.r, 3), "reason": t.reason}
           for n, (v, t) in enumerate(items)]
    (DATA / "review_key.json").write_text(json.dumps(key, indent=1), encoding="utf8")
    print(f"{out.name}: {len(items)} islem, {out.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
