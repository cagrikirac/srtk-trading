"""1 dakikalik veriden 4 saatlik mum uretir (New York kapanisina hizali)."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent.parent))
from srtk.bars import ny_offset
from srtk.mt5_data import load

for s in sys.argv[1:]:
    m = load(s, "M1")
    t = m.t + ny_offset(m.t) + 7 * 3600   # New York 17:00 = 00:00
    k = t // 14400
    a = np.flatnonzero(np.r_[True, np.diff(k) != 0])
    e = np.r_[a[1:], len(k)] - 1
    np.savez_compressed(f"data/{s}_H4.npz", t=k[a] * 14400, o=m.o[a], h=np.maximum.reduceat(m.h, a), l=np.minimum.reduceat(m.l, a), c=m.c[e])
    print(s, len(a))
