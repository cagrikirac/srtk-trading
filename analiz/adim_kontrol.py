"""Yonsuz uydurma fiyatta kazanc gun ici adim inceldikce sifira iniyor mu?  python analiz/adim_kontrol.py ADIM"""
import sys
import numpy as np
from ema_gunluk import run, line
S = int(sys.argv[1]); rng = np.random.default_rng(7); M = [[], []]
for k in range(60):
    n = 5000
    w = rng.normal(-.00005 / S, .01 / S ** .5, (n, S)).cumsum(1); d = np.r_[0, w[:-1, -1].cumsum()]
    hi, lo, cl = np.exp(d + np.maximum(w.max(1), 0)) * 100, np.exp(d + np.minimum(w.min(1), 0)) * 100, np.exp(d + w[:, -1]) * 100
    f = (np.arange(n) * 86400, np.exp(d) * 100, hi, lo, cl, 0., np.zeros(n), np.zeros(n))
    for side in ("LONG", "SHORT"):
        r = run("X", f, side); M[0] += r[0]; M[1] += r[1]
print(line(f"adim {S} ema", M[0])); print(line(f"adim {S} hemen", M[1]))
