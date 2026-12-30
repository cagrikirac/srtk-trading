"""kirilim_kurallari.md, kutu hali: python analiz/kutu_test.py sahte|gercek"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import kirilim_test as K
from kirilim_test import V, SYMBOLS, cost, fake, load, ny_offset, stat


def one(m, a5, z, last, top, bot, sp):
    c5 = np.flatnonzero(np.diff(m.t[a5 - 1:z + 1] // 300)) + a5 - 1; C = m.c[c5]; up = C > top
    for b in np.flatnonzero(up[1:] & ~up[:-1]) + 1:
        d = np.flatnonzero(C[b + 1:] < bot); e = int(c5[b + 1 + d[0]]) if len(d) else z - 1; s = int(c5[b]) + 1
        t = V.first(m.l[s:e + 1] <= top)
        if t is None: continue
        t += s; k = V.first(m.c[t:e] > top)
        if k is None: continue
        i = t + k + 1
        if i > last: return None
        en, st = float(m.o[i]), min(bot, float(m.l[t:i].min()))
        return (i, *V.run_trade(m.cut(z), i, en, st, en + 2 * (en - st), 1, sp, 0)) if en - st > 3 * sp else None


def job(a):
    s, mode = a; b = load(s, "M1"); b = b.cut(int(b.t.searchsorted(V.CUT))); sp = cost(s)[0]; out = []
    if mode == "sahte": b = fake(b, 77 + sum(map(ord, s)))
    ny = b.t + ny_offset(b.t); D = np.unique(ny // 86400); D = D[(D + 3) % 7 < 5]; at = lambda h: ny.searchsorted(D * 86400 + int(h * 3600)); P = [at(h) for h in (9.5, 9.5 + 1 / 12, 15, 16)]
    for m in (b, b.mirrored()):
        prev = None
        for o, a5, last, z in zip(*P):
            if z - o < 300 or a5 - o < 3: prev = None; continue
            if prev:
                r = one(m, int(a5), int(z), int(last), *prev, sp)
                if r: out.append(("KUTU", s, m.t[r[0]], r[1], r[2]))
            p = o + int(m.h[o:z].argmax()); q = m.t[o:z] // 900 == m.t[p] // 900; w = np.flatnonzero(q) + o; prev = (float(m.h[p]), float(max(m.o[w[0]], m.c[w[-1]])))
    return out


if __name__ == "__main__":
    for mode in ("sahte", "gercek"):
        with ProcessPoolExecutor(4) as ex: R = [x for r in ex.map(job, [(s, mode) for s in SYMBOLS]) for x in r]
        for g, f in (("24 piyasa", lambda s: True), ("altin gumus", lambda s: s[:2] == "XA")):
            x = [v for v in R if f(v[1])]; a = stat(x); print(f"{mode} {g:<12}{a[0]:>6} islem net {a[1]:.3f} +-{a[2]:.3f} t={a[3]:.2f} maliyetsiz {a[4]:.3f} kazanan %{100 * np.mean([v[4] > 0 for v in x]):.0f}")
