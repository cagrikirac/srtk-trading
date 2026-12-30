"""Sinavdan sonra yalniz saglamlik; hicbir ayar degistirilmez."""
import sys; sys.argv = ["x", "sinav"]
import numpy as np
import iyilestir as Z
T, G = (5, True, False), (5, "TLT", "esik", True); n = Z.Y >= 2023; full = Z.IX; st = Z.st
a, b = Z.tlt(*T), Z.lag(*G); print("iki yeni stratejinin korelasyonu", round(np.corrcoef(a, b)[0, 1], 2), "| 2023+", round(np.corrcoef(a[n], b[n])[0, 1], 2))
rng = np.random.default_rng(2); 
on = np.array([Z.gap("IWM", "TLT", i, 5) > 0 for i in full]); t5 = Z.tlt(5, False, False)
for nm, q in (("2007-2022", ~n), ("2023+", n)):
    c = np.array([(rng.permutation(on[q]) * t5[q]).mean() for _ in range(5000)]); print(nm, "TLT filtresi: rastgele ay secimlerinin %", round(100 * (c < (on[q] * t5[q]).mean()).mean(), 1), "inden iyi | tahvil geride ay ort %", round(100 * t5[q & on].mean(), 2), "digerleri %", round(100 * t5[q & ~on].mean(), 2), "| GERIDE en iyi 3 ay cikinca", st(np.sort(b[q])[:-3]))
    print("   GERIDE yillar %", {int(y): float(round(100 * b[Z.Y == y].sum(), 1)) for y in np.unique(Z.Y[q])}); print("   TLT yillar %   ", {int(y): float(round(100 * a[Z.Y == y].sum(), 1)) for y in np.unique(Z.Y[q])})
half = np.array([.5 * Z.leg("IWM", i, 5, True)[0] + .5 * Z.leg("TLT", i, 5, True)[0] - .001 for i in full]); print("secmeden yari yari: 2007-22", st(half[~n]), "\n                    2023+  ", st(half[n]))
print("maliyet 2 kat 2023+: TLT", st(a[n] - .001 * on[n]), "\n                     GERIDE", st(b[n] - .001))
for k in (5, 10):   # ayni kural ay sonu yerine ay ortasinda
    Z.IX = [i[:-k] for i in full if len(i) > 5 + k + 1]; ok = np.array([len(i) > 5 + k + 1 for i in full]); print(f"KONTROL pencere {k} gun once: GERIDE", st(Z.lag(*G)), "\n                             TLT   ", st(Z.tlt(*T)))
Z.IX = full
