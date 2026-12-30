"""Bilgi amacli: Faber'in avantaji yalniz 2008'den mi geliyor?"""
import numpy as np
from yayin_test import *
days, P, rf = load(); mm, e, R, M, y, r, cash = prep(days, P, rf); end = mm[1:]
f = pnl(weights(e, R, M, y)[1], r, cash); h = pnl(fixed(len(e), {s: .2 for s in B}), r, cash)
rng = np.random.default_rng(5); sh = lambda x: x.mean(-1) / x.std(-1) * 12 ** .5
for a, b in (("2008-01", "2027-01"), ("2010-01", "2027-01"), ("2010-01", "2018-07"), ("2018-07", "2027-01")):
    q = (end >= np.datetime64(a)) & (end < np.datetime64(b)); x, z = (f - cash)[q], (h - cash)[q]
    print(a, b); print(stat("  Faber", f, cash, q)[1]); print(stat("  5 ETF tut", h, cash, q)[1])
    n = len(x); i = (rng.integers(0, n, (4000, n // 6 + 1))[:, :, None] + np.arange(6)).reshape(4000, -1)[:, :n] % n
    d = sh(x[i]) - sh(z[i]); print(f"  Sharpe farki {sh(x) - sh(z):+.2f}, %90 araligi {np.quantile(d, .05):+.2f} .. {np.quantile(d, .95):+.2f}")
