"""Temettu dusus gunu (ayin ilk is gunu) geri eklenince rastgele pencere kontrolu degisiyor mu? Yalniz 2023 oncesi."""
import numpy as np, sys
import tahvil_test as T
for s, yl in (("TLT", .027), ("IEF", .022)):
    D, r, f, mo = T.load(s); q = np.flatnonzero(np.diff(mo)) + 1; r = r.copy(); print(s, "ayin ilk is gunu ham ort %", round(100 * r[q].mean(), 3)); r[q] += yl / 12
    W = np.stack([T.months(D, r, f, mo, 5, b)[:, 1] for b in range(15)]); x = W[0]
    rng = np.random.default_rng(4); sh = np.array([W[rng.integers(5, 15, len(x)), np.arange(len(x))].mean() for _ in range(10000)])
    print("  ortusmeyen rastgele pencerelerin %", 100 * (sh < x.mean()).mean(), "inden iyi; ortalamalari yillik %", round(1200 * W[5:].mean(), 2), "asil", round(1200 * x.mean(), 2))
    d = x - W[5:].mean(0); print("  ayni ayin diger pencerelerinden fark t=", round(d.mean() / d.std(ddof=1) * len(d) ** .5, 2))
    i = np.argsort(x); print("  en iyi 5 ay cikinca yillik net %", round(1200 * (np.sort(x)[:-5] - .001).mean(), 2))
