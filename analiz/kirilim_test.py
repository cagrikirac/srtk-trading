"""kirilim_kurallari.md: python analiz/kirilim_test.py sahte|gercek|son"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import video_test as V
from gercek_maliyet import cost, stat
from video_kontrol import fake
from srtk.bars import ny_offset
from srtk.blind import SYMBOLS
from srtk.mt5_data import load


def one(m, a5, z, last, lev, sp):
    """a5..z arasi (09:35-16:00) tek seviye; (giris, net, brut) ya da None"""
    c5 = np.flatnonzero(np.diff(m.t[a5 - 1:z + 1] // 300)) + a5 - 1   # 5dk mumlarinin son dakikasi
    C = m.c[c5]; up = C > lev; brk = np.flatnonzero(up[1:] & ~up[:-1]) + 1
    for b in brk:
        d = np.flatnonzero(~up[b + 1:]); e = int(c5[b + 1 + d[0]]) if len(d) else z - 1; s = int(c5[b]) + 1
        t = V.first(m.l[s:e + 1] <= lev)
        if t is None: continue
        t += s; k = V.first(m.c[t:e] > lev)
        if k is None: continue
        i = t + k + 1
        if i > last: return None
        en, st = float(m.o[i]), float(m.l[t:i].min())
        return (i, *V.run_trade(m.cut(z), i, en, st, en + 2 * (en - st), 1, sp, 0)) if en - st > 3 * sp else None


def job(a):
    s, mode = a; b = load(s, "M1"); sp = cost(s)[0]; out = []
    if mode != "son": b = b.cut(int(b.t.searchsorted(V.CUT)))
    if mode == "sahte": b = fake(b, 31 + sum(map(ord, s)))
    ny = b.t + ny_offset(b.t); D = np.unique(ny // 86400); D = D[(D + 3) % 7 < 5]; at = lambda h: ny.searchsorted(D * 86400 + int(h * 3600))
    P = [at(h) for h in (4, 9.5, 9.5 + 1 / 12, 15, 16)]
    for m in (b, b.mirrored()):
        prev = None
        for p, o, a5, last, z in zip(*P):
            if z - o < 300 or a5 - o < 3: prev = None; continue
            lev = {"ACILIS": float(m.h[o:a5].max())}
            if prev is not None: lev["ONCEKI GUN"] = prev
            if o - p > 200: lev["ON SEANS"] = float(m.h[p:o].max())
            prev = float(m.h[o:z].max())
            if mode == "son" and m.t[o] < V.CUT: continue
            for n, L in lev.items():
                r = one(m, int(a5), int(z), int(last), L, sp)
                if r: out.append((n, s, m.t[r[0]], r[1], r[2]))
    return out


if __name__ == "__main__":
    mode = sys.argv[1]
    with ProcessPoolExecutor(4) as ex: R = [x for r in ex.map(job, [(s, mode) for s in SYMBOLS]) for x in r]
    for n in ("ACILIS", "ONCEKI GUN", "ON SEANS"):
        for g, f in (("24 piyasa", lambda s: True), ("altin gumus", lambda s: s[:2] == "XA"), ("dolar pariteleri", lambda s: "USD" in s and s[:2] != "XA")):
            x = [v for v in R if v[0] == n and f(v[1])]
            if len(x) < 30 or (mode == "sahte" and g != "24 piyasa"): continue
            a = stat(x); w = 100 * np.mean([v[4] > 0 for v in x]); print(f"{mode} {n:<11}{g:<17}{a[0]:>6} islem net {a[1]:>6.3f} +-{a[2]:.3f} t={a[3]:>6.2f} | maliyetsiz {a[4]:>6.3f} | kazanan %{w:.0f}")
