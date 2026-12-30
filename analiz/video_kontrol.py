"""FIB sonucu gercek mi? sahte: dakikalik hareketlerin yonu rastgele cevrilir (beklenen maliyetsiz ~0). gercek: yon, yil ve saat dokumu.
Yalnizca 2023 oncesi kullanilir."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import video_test as V
from srtk.bars import Minutes, ema, ny_offset, resample
from srtk.blind import SYMBOLS
from srtk.mt5_data import load


def fake(m, seed):
    s = np.random.default_rng(seed).choice([-1., 1.], len(m.t)); pc = np.r_[m.o[0], m.c[:-1]]
    c = m.c[0] + np.cumsum(s * (m.c - pc)); p = np.r_[m.c[0], c[:-1]]
    a, b = p + s * (m.h - pc), p + s * (m.l - pc)
    return Minutes(m.t, p + s * (m.o - pc), np.maximum(a, b), np.minimum(a, b), c)


def job(arg):
    s, sahte = arg; base, cfg = load(s, "M1"), SYMBOLS[s]; n = int(base.t.searchsorted(V.CUT)); out = []
    base = Minutes(*(x[:n] for x in (base.t, base.o, base.h, base.l, base.c)))
    if sahte: base = fake(base, sum(map(ord, s)))
    for side, m in (("L", base), ("S", base.mirrored())):
        f = resample(m, 43200, cfg.anchor_hour); e20, e100 = ema(f.c, 20), ema(f.c, 100); up = (f.c > e20) & (f.c > e100) & (e20 > e100); up[:100] = False
        for nm, sec in (("1s", 3600), ("4s", 14400)):
            g = resample(m, sec); st = np.append(g.idx.searchsorted(np.arange(len(g.c))), len(m.t))
            for i, r, g0 in V.fib(m, g, st, cfg.spread):
                mn = int((m.t[i] + ny_offset(m.t[i:i + 1])[0]) % 86400 // 60)
                out.append((nm, f.idx[i] > 0 and bool(up[f.idx[i] - 1]), s, m.t[i], r, g0, side, mn))
    return out


def line(n, x):
    if len(x) > 20:
        a = V.stat(x); print(f"  {n:<22}{a[0]:>6} net {a[1]:>6.3f} +-{a[2]:.3f} t={a[3]:>5.2f} | maliyetsiz {a[4]:>6.3f} | kazanan %{a[5]:.0f}")


if __name__ == "__main__":
    sahte = sys.argv[1] == "sahte"
    with ProcessPoolExecutor(4) as ex: R = [x for r in ex.map(job, [(s, sahte) for s in SYMBOLS]) for x in r]
    for nm in ("1s", "4s"):
        print(sys.argv[1], "FIB", nm); A = [x for x in R if x[0] == nm]; B = [x for x in A if x[1]]
        line("yalin", A); line("bizim", B)
        if sahte: continue
        roll = lambda x: 16 * 60 + 50 <= x[7] < 18 * 60 + 15
        line("bizim long", [x for x in B if x[6] == "L"]); line("bizim short", [x for x in B if x[6] == "S"])
        line("bizim rollover haric", [x for x in B if not roll(x)]); line("bizim yalniz rollover", [x for x in B if roll(x)])
        line("bizim metalsiz", [x for x in B if x[2][:2] != "XA"])
        for y in range(2016, 2023): line(f"bizim {y}", [x for x in B if str(np.int64(x[3]).astype("datetime64[s]"))[:4] == str(y)])
