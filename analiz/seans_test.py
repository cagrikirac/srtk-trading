"""seans_kurallari.md: python analiz/seans_test.py [son HAFTASONU|XAUUSD|XAGUSD]"""
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from gercek_maliyet import cost, stat
from video_kontrol import fake
from video_test import CUT
from srtk.bars import ny_offset
from srtk.blind import SYMBOLS
from srtk.mt5_data import load
DAY = 86400


def job(a):
    s, mode = a; b = load(s, "M1"); n = int(b.t.searchsorted(CUT)); sp = cost(s)[0]; out = []
    if mode != "son": b = b.cut(n)
    if mode == "sahte": b = fake(b, 5 + sum(map(ord, s)))
    lt = b.t + ny_offset(b.t); days = np.unique(lt // DAY)
    def px(d, m, tol=20):   # d gununde m. dakikadaki ilk fiyat (acilis); yoksa nan
        q = d * DAY + m * 60; i = lt.searchsorted(q); ok = (i < len(lt)); i = np.minimum(i, len(lt) - 1); return np.where(ok & (lt[i] - q <= tol * 60), b.o[i], np.nan), b.t[i]
    fr = days[(days + 3) % 7 == 4]; p0, _ = px(fr, 1005); p1, t1 = px(fr + 2, 1095); g = p1 / p0 - 1; X = {"24sa": px(fr + 3, 1005)[0], "4sa": px(fr + 2, 1335)[0], "Cuma": px(fr + 7, 1005)[0]}
    for i in range(52, len(fr)):
        sd = np.nanstd(g[i - 52:i])
        if not np.isfinite(g[i]) or g[i] == 0: continue
        for th in (1, 0, 2):
            if abs(g[i]) <= th * sd: continue
            for nm, x in X.items():
                r = -np.sign(g[i]) * (x[i] / p1[i] - 1) / sd
                if np.isfinite(r): out.append((("HAFTASONU", th, nm), s, t1[i], r - 2 * sp / p1[i] / sd, r))
    if s in ("XAUUSD", "XAGUSD"):
        d = days[(days + 3) % 7 < 5]   # islem gunu d: Asya bir onceki aksam baslar
        A = px(d - 1, 1095), px(d, 180), px(d, 480), px(d, 1005); N = ("ASYA", "AVRUPA", "ABD"); R = [A[k + 1][0] / A[k][0] - 1 for k in range(3)]
        for j in range(3):
            c = sp / A[j][0]
            for i in range(1, len(d)):
                r = R[j][i]; T = A[j][1][i]
                if not np.isfinite(r): continue
                out.append(((s, "herzaman", N[j]), s, T, 1e4 * (r - c[i]), 1e4 * r))
                for k in range(3):
                    z = R[k][i] if k < j else R[k][i - 1]   # en son biten k seansi
                    if not np.isfinite(z): continue
                    if z > 0: out.append(((s, N[k], N[j]), s, T, 1e4 * (r - c[i]), 1e4 * r))
                    if z != 0: out.append(((s, N[k], N[j] + " +short"), s, T, 1e4 * (np.sign(z) * r - c[i]), 1e4 * np.sign(z) * r))
    return [x for x in out if (x[2] >= CUT) == (mode == "son")]


if __name__ == "__main__":
    mode = sys.argv[1]; want = sys.argv[2:]
    with ProcessPoolExecutor(6) as ex: Z = [x for r in ex.map(job, [(s, mode) for s in SYMBOLS]) for x in r]
    G = defaultdict(list)
    for x in Z: G[x[0]].append(x)
    main = {("HAFTASONU", 1, "24sa"), ("XAUUSD", "ASYA", "ASYA"), ("XAGUSD", "ASYA", "ASYA")}; print(mode)
    for k in sorted(G, key=lambda k: (k not in main, str(k))):
        if want and k[0] not in want: continue
        a = stat(G[k]); print(f"{'ASIL' if k in main else 'yan ':<5}{' '.join(map(str, k)):<32}{a[0]:>6} islem net {a[1]:>7.3f} t={a[3]:>6.2f} | maliyetsiz {a[4]:>7.3f} +-{a[2]:.3f}")
