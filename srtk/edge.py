"""Girislerin tek basina avantaji var mi? Stop tasimadan, +nR'ye stoptan once ulasma orani.

Yazi tura gibi bir piyasada bu oran (maliyetsiz) 1 / (1 + n) olur.
Kullanim: python -m srtk.edge EURUSD USDJPY
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .backtest import CONFIGS
from .engine import run
from .mt5_data import load

TARGETS = (1, 2, 3, 5)


def job(sym):
    m, out = load(sym, "M1"), []
    for t in run(m, CONFIGS[sym]).trades:
        s = 1 if t.side == "LONG" else -1
        a = slice(t.entry_i + 1, t.entry_i + 1 + 90 * 1440)  # en fazla ~90 islem gunu
        fav = (m.h[a] if s == 1 else -m.l[a]) - s * t.entry
        adv = s * t.entry - (m.l[a] if s == 1 else -m.h[a])
        risk = abs(t.entry - t.stop0)
        hit = np.flatnonzero(adv >= risk)
        end = hit[0] if len(hit) else None
        best = fav[:end].max(initial=0) / risk  # stop dakikasi sayilmaz
        out.append([None if end is None and best < n else best >= n for n in TARGETS])
    return sym, out


if __name__ == "__main__":
    syms = sys.argv[1:]
    with ProcessPoolExecutor(min(4, len(syms))) as ex:
        res = list(ex.map(job, syms))
    print("hedef       " + "".join(f"{'+' + str(n) + 'R':>9}" for n in TARGETS))
    print("yazi tura   " + "".join(f"{100 / (1 + n):>8.0f}%" for n in TARGETS))
    for sym, rows in res + [("HEPSI", [r for _, x in res for r in x])]:
        cols = [[r[i] for r in rows if r[i] is not None] for i in range(len(TARGETS))]
        print(f"{sym:<12}" + "".join(f"{100 * np.mean(c):>8.0f}%" for c in cols) + f"   ({len(rows)} islem)")
