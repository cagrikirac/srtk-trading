"""sicrama_kurallari.md: python analiz/sicrama_test.py sahte|gercek"""
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from gercek_maliyet import cost, stat
from video_kontrol import fake
from video_test import CUT
from srtk.bars import ny_offset, resample
from srtk.blind import SYMBOLS
from srtk.mt5_data import load


def job(a):
    s, mode = a; b = load(s, "M1"); b = b.cut(int(b.t.searchsorted(CUT))); sp = cost(s)[0]; out = []
    if mode == "sahte": b = fake(b, 13 + sum(map(ord, s)))
    f = resample(b, 300); st = f.start; e = np.append(f.idx.searchsorted(np.arange(1, len(f.c))), len(b.t)); r = np.diff(np.log(np.abs(f.c)), prepend=np.nan); r[0] = 0
    r[np.diff(st, prepend=st[0]) > 300] = 0   # bosluklar sicrama sayilmaz
    bp = np.r_[0, np.abs(r[1:] * r[:-1])]; cs = np.r_[0, np.cumsum(bp)]; sg = np.full(len(r), np.inf); sg[289:] = np.sqrt(np.pi / 2 * (cs[289:-1] - cs[1:-289 + 0][:len(r) - 289]) / 288)
    z = r / np.maximum(sg, 1e-9); mn = (b.t + ny_offset(b.t)) % 86400 // 60
    for th in (4.5, 6.):
        J = np.flatnonzero(np.abs(z) > th)
        for h in (60, 30, 240):
            busy = {"KUME": 0, "TEK": 0}
            for q, k in enumerate(J):
                pr = J[max(0, q - 12):q]; pr = pr[st[pr] >= st[k] - 3600]
                kind = "TEK" if not len(pr) else "KUME" if (np.sign(z[pr]) == np.sign(z[k])).any() else None
                i = int(e[k])
                if kind is None or i >= len(b.t) or b.t[i] < busy[kind] or b.t[i] - st[k] > 600: continue
                x = int(b.t.searchsorted(b.t[i] + h * 60))
                if x >= len(b.t) or b.t[x] - b.t[i] > h * 60 + 600 or mn[i] < 1095 and mn[i] + h > 1005: continue
                busy[kind] = b.t[x]; en = b.o[i]; u = en * sg[k] * (h / 5) ** .5; g = np.sign(z[k]) * (b.o[x] - en) / u
                for d, v in (("DEVAM", g), ("TERS", -g)): out.append(((kind, th, h, d), s, b.t[i], v - sp / u, v))
    return out


if __name__ == "__main__":
    mode = sys.argv[1]
    with ProcessPoolExecutor(6) as ex: R = [x for r in ex.map(job, [(s, mode) for s in SYMBOLS]) for x in r]
    G = defaultdict(list)
    for x in R: G[x[0]].append(x)
    print(mode); asil = lambda k: k[:3] == ("KUME", 4.5, 60)
    for k in sorted(G, key=lambda k: (not asil(k), str(k))):
        for nm, y in (("24 parite", G[k]), ("EUR+JPY", [x for x in G[k] if x[1] in ("EURUSD", "USDJPY")])):
            if len(y) < 20 or (mode == "sahte" and not asil(k)): continue
            a = stat(y); print(f"{'ASIL' if asil(k) else 'yan ':<5}{' '.join(map(str, k)):<22}{nm:<10}{a[0]:>6} islem net {a[1]:>6.3f} t={a[3]:>6.2f} | maliyetsiz {a[4]:>6.3f} +-{a[2]:.3f}")
