"""Test makinesi gercek bir kari yakaliyor mu? Sahte fiyata, sinyalden SONRA bilinen bir itme eklenir."""
import sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import video_test as V
from video_kontrol import fake
from srtk.bars import Minutes, resample
from srtk.mt5_data import load
b = load("EURUSD", "M1"); b = b.cut(int(b.t.searchsorted(V.CUT)))
for itme in (0, .1, .2, .4):
    top = []
    for seed in range(6):
        m = fake(b, 50 + seed); g = resample(m, 3600); st = np.append(g.idx.searchsorted(np.arange(len(g.c))), len(m.t)); rng = np.random.default_rng(seed)
        add = np.zeros(len(m.t)); sig = []; q = 100
        while q < len(g.c) - 200:
            i = int(st[q]); R = 4 * float((g.h - g.l)[q - 24:q].mean()); s = int(rng.choice([-1, 1])); n = 1440
            add[i:i + n] += s * itme * R / n; sig.append((i, s, R)); q += 60
        d = np.cumsum(add); z = np.r_[0, d[:-1]]; m2 = Minutes(m.t, m.o + z, m.h + d if itme == 0 else np.maximum(m.h + d, m.o + z), np.minimum(m.l + d, m.o + z), m.c + d); mm = m2.mirrored()
        for i, s, R in sig:
            w = m2 if s > 0 else mm; en = float(w.o[i]); top.append(V.run_trade(w, i, en, en - R, en + 2 * R, 1, 0, 0)[1])
    x = np.array(top); print(f"eklenen itme {itme:.1f}R -> test {x.mean():+.3f}R +-{x.std() / len(x) ** .5:.3f} ({len(x)} islem)")
