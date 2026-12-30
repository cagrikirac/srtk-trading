"""yapisal_kurallari.md: python analiz/yapisal_test.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import video_test as V
from faiz_test import CUR, rates
from gercek_maliyet import Mj, cost, stat
from saat_test import uk_offset
from srtk.blind import SYMBOLS
from srtk.mt5_data import load
from trend20 import OOS, S, data
c1 = lambda k: cost(k)[0] / Mj[k]["px"]   # gidis-donus, oran


def line(n, x, k=1.):
    x = np.asarray(x); s = x.std(ddof=1); print(f"  {n:<34}{len(x):>5} gozlem ort %{100 * x.mean():7.4f} t={x.mean() / s * len(x) ** .5:5.2f} artida %{100 * (x > 0).mean():.0f}")


def fix(s):
    m = load(s, "M1"); m = m.cut(int(m.t.searchsorted(V.CUT))); lt = m.t + uk_offset(m.t); D = np.unique(lt // 86400); D = D[(D + 3) % 7 < 5]; mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int)
    last = np.r_[np.diff(mo) > 0, False]; c = c1(s); out = []
    P = {h: lt.searchsorted(D * 86400 + int(h * 3600)) for h in (15, 15.75, 16, 17)}
    for j in range(len(D) - 1):
        i = {h: P[h][j] for h in P}; z = P[16][j + 1]
        if z >= len(m.t) or i[16] - i[15] < 50 or i[17] - i[16] < 50 or m.t[i[16]] - m.t[i[15]] > 3700: continue
        if D[j + 1] - D[j] > 4: continue
        o = m.o; k = "SON GUN" if last[j] else "diger gun"
        for n, a, b in (("15dk->1saat", i[15.75], i[17]), ("1saat->ertesi gun", i[15], z)):
            r = -np.sign(o[i[16]] - o[a]) * (o[b] / o[i[16]] - 1)
            if o[i[16]] != o[a]: out.append(((k, n), s, int(m.t[i[16]]), r - c, r))
    return out


if __name__ == "__main__":
    D, dt, R, one, hold, notes = data(OOS); I = rates(D); mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int); e = np.flatnonzero(np.diff(mo)); j = {k: i for i, k in enumerate(S)}
    print("1) AY SONU HEDGE (gunluk)")
    A = {}
    for lab, th, nd in (("ASIL son gun", 0, 1), ("fark > %2", .02, 1), ("son 2 gun", 0, 2)):
        tot = []; gr = []
        for q in range(1, len(e)):
            a, b = e[q - 1], e[q]; v = []; g = []
            for f, p, sg in (("EWG", "EURUSD", 1), ("EWU", "GBPUSD", 1), ("EWJ", "USDJPY", -1)):
                x = sg * R[:, j[p]]; sl = slice(a + 1, b + 1 - nd)
                if np.isnan(x[a + 1:b + 1]).any(): continue
                d = np.log1p(R[sl, j[f]]).sum() - np.log1p(x[sl]).sum() - np.log1p(R[sl, 0]).sum()
                if abs(d) <= th: continue
                r = -np.sign(d) * x[b + 1 - nd:b + 1].sum(); v.append(r - c1(p)); g.append(r)
            if v: tot.append(np.mean(v)); gr.append(np.mean(g))
        line(lab + " net", tot); line(lab + " maliyetsiz", gr)
    print("2) FIX DONUSU (24 piyasa, M1; ay kumeli)")
    with ProcessPoolExecutor(4) as ex: F = [x for r in ex.map(fix, SYMBOLS) for x in r]
    for k in (("SON GUN", "15dk->1saat"), ("SON GUN", "1saat->ertesi gun"), ("diger gun", "15dk->1saat"), ("diger gun", "1saat->ertesi gun")): x = [v for v in F if v[0] == k]; a = stat(x); print(f"  {' '.join(k):<34}{a[0]:>6} islem net %{100 * a[1]:7.4f} t={a[3]:6.2f} | maliyetsiz %{100 * a[4]:7.4f} (t~{a[4] / a[2]:.2f})")
    print("3) ALTIN/GUMUS")
    ig, isv = j["XAUUSD"], j["XAGUSD"]; st = np.flatnonzero(~np.isnan(R[:, isv]) & ~np.isnan(R[:, ig]))[0] + 1; G, Sv = R[st:, ig], R[st:, isv]; L = np.cumsum(np.log1p(G) - np.log1p(Sv)); T = dt[st:]; ms = mo[st:]
    for w, th in ((250, 2.), (120, 2.), (500, 2.), (250, 1.5), (250, 2.5)):
        pos = np.zeros(len(L)); tr = []; p = 0; VG, VS = np.zeros(len(L)), np.zeros(len(L))
        for i in range(500, len(L)):
            y = L[i - w + 1:i + 1]; z = (L[i] - y.mean()) / y.std()
            if p and np.sign(z) != p: p = 0
            if not p and abs(z) > th: p = np.sign(z); tr.append(i)
            pos[i] = p; VG[i], VS[i] = G[i - 59:i + 1].std() * 16.2, Sv[i - 59:i + 1].std() * 16.2
        with np.errstate(all="ignore"): wg, ws = np.where(pos != 0, -pos * .05 / VG, 0), np.where(pos != 0, pos * .05 / VS, 0)
        wg, ws = (np.r_[0, 0, x[:-2]] for x in (wg, ws)); g = wg * G + ws * Sv; to = lambda x: np.abs(np.diff(x, prepend=0))
        x = g - to(wg) * c1("XAUUSD") / 2 - to(ws) * c1("XAGUSD") / 2 - (np.abs(wg) * cost("XAUUSD")[1] + np.abs(ws) * cost("XAGUSD")[1]) * T
        q = np.arange(len(L)) >= 502; u = np.bincount(ms[q] - ms[q].min(), x[q]); e2 = np.cumsum(u); print(f"  {w} gun z{th}{' ASIL' if (w, th) == (250, 2.) else '     '} giris {len(tr):>3} aylik ort %{100 * u.mean():.3f} t={u.mean() / u.std(ddof=1) * len(u) ** .5:5.2f} | brut yillik %{1200 * np.bincount(ms[q] - ms[q].min(), g[q]).mean():.2f} | en buyuk dusus %{100 * (np.maximum.accumulate(e2) - e2).max():.1f} (toplam %{100 * e2[-1]:.1f})")
    print("4) SAD")
    md = np.array([(int(str(d)[5:7]), int(str(d)[8:10])) for d in D.astype("datetime64[D]")]); yaz = ((md[:, 0] * 100 + md[:, 1]) >= 321) & ((md[:, 0] * 100 + md[:, 1]) <= 920)
    for p in ("EURUSD", "GBPUSD"):
        x = R[:, j[p]]; ok = ~np.isnan(x); s = np.where(np.r_[False, yaz[:-1]], -1, 1); r = s * np.nan_to_num(x) - cost(p)[1] * dt - np.abs(np.diff(s, prepend=s[0])) / 2 * c1(p); u = np.bincount(mo[ok] - mo[ok].min(), r[ok]); line(p + " aylik net", u); print("     yaz short katkisi %", round(100 * r[ok & (s < 0)].sum(), 1), "kis long katkisi %", round(100 * r[ok & (s > 0)].sum(), 1))
