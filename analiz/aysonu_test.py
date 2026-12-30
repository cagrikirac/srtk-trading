"""aysonu_kurallari.md: python analiz/aysonu_test.py"""
import csv, sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from faiz_test import ROOT, day, rates
rows = [r for r in list(csv.reader(open(ROOT / "data/sp500/SP500.csv")))[1:] if r[1] not in ("", ".")]
D = np.array([day(r[0]) for r in rows]); P = np.array([float(r[1]) for r in rows]); d = np.abs(np.diff(np.log(P)))
print("gun", len(D), rows[0], rows[-1], "| en buyuk gunluk %", round(100 * d.max(), 1), rows[int(d.argmax()) + 1][0], "| en buyuk bosluk", np.diff(D).max())
z = np.load(ROOT / "data/IWM_D1.npz"); a = {int(t // 86400): c for t, c in zip(z["t"], z["c"])}; k = [i for i in range(len(D)) if int(D[i]) in a]; s = np.array([a[int(D[i])] for i in k]); print("MT5 IWM ile gunluk getiri korelasyonu", np.corrcoef(np.diff(np.log(s)), np.diff(np.log(P[k])))[0, 1].round(4), len(k), "gun")
I = rates(D)[:, 0]; cash = np.r_[0, np.cumsum(I[:-1] * np.diff(D) / 365)]; mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int); e = np.flatnonzero(np.diff(mo))
def fri4(m): f = int(np.datetime64(int(m), "M").astype("datetime64[D]").astype(int)); return f + (4 - (f + 3) % 7) % 7 + 21
def series(lag=0):
    out = []
    for q in range(len(e) - 1):
        i = e[q]; j = D.searchsorted(fri4(mo[i]), "right") - 1
        if D[0] > fri4(mo[i]) - 5: continue
        a, b = i + lag, e[q + 1] + lag; sg = -np.sign(P[i] / P[j] - 1); out.append((mo[b - lag], sg, P[b] / P[a] - 1 + .015 * (D[b] - D[a]) / 365 - (cash[b] - cash[a]), P[i] / P[j] - 1))
    return np.array(out)
def st(x): e = np.cumsum(x); return f"yillik %{1200 * x.mean():6.2f} Sharpe {x.mean() / x.std(ddof=1) * 12 ** .5:5.2f} t={x.mean() / x.std(ddof=1) * len(x) ** .5:5.2f} artida ay %{100 * (x > 0).mean():.0f} dusus %{100 * (np.maximum.accumulate(np.r_[0, e])[1:] - e).max():.1f}"
M = lambda s: int(np.datetime64(s, "M").astype(int)); S = series()
for i in (30, 60): print("   ornek: ay", np.datetime64(int(S[i, 0]), "M"), "sinyal", int(S[i, 1]), "ay sonu getirisi %", round(100 * S[i, 3], 2), "sonraki ay %", round(100 * S[i, 2], 2))
for nm, lo, hi in (("2017-2019 (kontrol)", "2016-01", "2019-12"), ("2020-2026 SINAV", "2020-01", "2026-11")):
    T = S[(S[:, 0] >= M(lo)) & (S[:, 0] <= M(hi))]; sg, r = T[:, 1], T[:, 2]; c = np.abs(np.diff(sg, prepend=0)) * .0005; L = (sg > 0) * 1.; cl = np.abs(np.diff(L, prepend=0)) * .0005; print(nm, "ay", len(T), "long ay", int((sg > 0).sum()))
    print("  ASIL net     ", st(sg * r - c)); print("  yalniz long  ", st(L * r - cl)); print("  al-tut       ", st(r)); b = np.cov(sg * r - c, r)[0, 1] / r.var(ddof=1); al = (sg * r - c) - b * r; print(f"  alfa yillik %{1200 * al.mean():.2f} t={al.mean() / al.std(ddof=1) * len(al) ** .5:.2f} beta {b:.2f} | sinyal-getiri korelasyonu {np.corrcoef(T[:, 3], r)[0, 1]:.2f}")
    rng = np.random.default_rng(1); sh = np.array([(rng.permutation(sg) * r).mean() for _ in range(10000)]); print(f"  sans kontrolu: karistirmalarin %{100 * (sh < (sg * r).mean()).mean():.0f}'inden iyi"); y = (T[:, 0] // 12 + 1970).astype(int); print("  yillar strateji/al-tut %:", {int(k): (round(100 * (sg * r - c)[y == k].sum()), round(100 * r[y == k].sum())) for k in np.unique(y)})
G = series(1); T = G[(G[:, 0] >= M("2020-01")) & (G[:, 0] <= M("2026-11"))]; print("1 gun gec:", st(T[:, 1] * T[:, 2] - np.abs(np.diff(T[:, 1], prepend=0)) * .0005))
