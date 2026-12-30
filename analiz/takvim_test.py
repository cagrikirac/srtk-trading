"""takvim_kurallari.md: python analiz/takvim_test.py"""
import csv
import numpy as np
from faiz_test import ROOT, day, rates
from trend20 import S, data
END = day("2023-01-01"); C = .001


def opex(D):
    """ayin 3. cumasi (veya onceki is gunu) indeksleri ve o haftanin girisi (onceki haftanin son gunu)"""
    out = []
    for m in range(int(D[0].astype("datetime64[D]").astype("datetime64[M]").astype(int)), int(D[-1].astype("datetime64[D]").astype("datetime64[M]").astype(int)) + 1):
        f = int(np.datetime64(m, "M").astype("datetime64[D]").astype(int)); fri = f + (4 - (f + 3) % 7) % 7 + 14; x = D.searchsorted(fri, "right") - 1; e = D.searchsorted(fri - 4) - 1
        if e >= 0 and x < len(D) and fri <= D[-1] and fri - D[x] <= 1: out.append((e, x))
    return out


def line(nm, W, O, yr):
    W, O = np.array(W), np.array(O); n = W - C; d = W - O; t = lambda v: v.mean() / v.std(ddof=1) * len(v) ** .5
    print(f"{nm:<38}{len(W):>4} olay | net %{100 * n.mean():6.3f} yillik %{1200 * n.mean():5.1f} t={t(n):5.2f} artida %{100 * (n > 0).mean():.0f} | diger pencerelerden fark %{100 * d.mean():6.3f} t={t(d):5.2f}")
    print("      yillar %:", {int(y): round(100 * n[np.array(yr) == y].sum(), 1) for y in np.unique(yr)})


def test(nm, D, r, ev, lo, hi):
    """ev: (giris, cikis) indeksleri. Diger pencere: ayni ay, olayla ortusmeyen gunlerin ayni uzunluga olceklenmis ortalamasi"""
    mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int); W, O, Y = [], [], []
    for e, x in ev:
        if not day(lo) <= D[x] < day(hi) or not np.isfinite(r[e + 1:x + 1]).all(): continue
        k = np.flatnonzero(mo == mo[x]); k = k[(k <= e) | (k > x)]
        W.append(np.prod(1 + r[e + 1:x + 1]) - 1); O.append(np.nanmean(r[k]) * (x - e)); Y.append(mo[x] // 12 + 1970)
    line(nm, W, O, Y)


D, dt, R, *_ = data(END); rows = [q for q in list(csv.reader(open(ROOT / "data/sp500/SP500.csv")))[1:] if q[1] not in ("", ".")]
Ds = np.array([day(q[0]) for q in rows]); P = np.array([float(q[1]) for q in rows]); k = Ds < END; Ds, P = Ds[k], P[k]; g = np.r_[0, np.diff(Ds)] / 365; rs = np.r_[0, P[1:] / P[:-1] - 1] + .018 * g - np.r_[0, rates(Ds)[:-1, 0]] * g
iw = R[:, S.index("IWM")]; A, B = opex(Ds), opex(D); after = lambda E, n: [(x, x + 5) for _, x in E if x + 5 < n]
print("ornek vade gunleri", [str(D[x].astype("datetime64[D]")) for _, x in B[-4:]])
test("ASIL VADE S&P 2017-2022", Ds, rs, A, "2017-01-01", "2023-01-01"); test("ASIL VADE IWM 2011-2022", D, iw, B, "2011-01-01", "2023-01-01")
test("yan  VADE IWM 2007-2010", D, iw, B, "2007-01-01", "2011-01-01"); test("yan  SONRAKI hafta S&P", Ds, rs, after(A, len(Ds)), "2017-01-01", "2023-01-01"); test("yan  SONRAKI hafta IWM 2011-2022", D, iw, after(B, len(D)), "2011-01-01", "2023-01-01")
mo = D.astype("datetime64[D]").astype("datetime64[M]").astype(int); st = [i for i in np.flatnonzero(np.diff(mo)) + 1 if i + 13 < len(D)]
for s in ("USO", "DBC"):
    r = R[:, S.index(s)]; test(f"ASIL YENILEME sonrasi {s}", D, r, [(i + 8, i + 13) for i in st], "2007-02-01", "2023-01-01"); test(f"yan  yenileme sirasinda {s}", D, r, [(i + 3, i + 8) for i in st], "2007-02-01", "2023-01-01")
