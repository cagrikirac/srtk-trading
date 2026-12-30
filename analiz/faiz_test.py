"""faiz_kurallari.md: python analiz/faiz_test.py [son A|B]"""
import csv, io, sys, zipfile
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from gercek_maliyet import cost
ROOT = Path(__file__).parent.parent; DAY = 86400
CUR = ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "NZD"]; AREA = dict(zip(["US", "XM", "GB", "JP", "AU", "CA", "CH", "NZ"], CUR))
PAIR = dict(EUR="EURUSD", GBP="GBPUSD", JPY="USDJPY", AUD="AUDUSD", CAD="USDCAD", CHF="USDCHF", NZD="NZDUSD")
day = lambda x: int(np.datetime64(x, "D").astype("int64"))


def rates(days):
    z = zipfile.ZipFile(ROOT / "data/faiz/WS_CBPOL_csv_col.zip"); r = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")); h = next(r)
    cols = [(i, day(k)) for i, k in enumerate(h) if len(k) == 10 and k[4] == "-" and k >= "2006"]; out = np.zeros((len(days), 8))
    for x in r:
        if x[0] == "D" and x[2] in AREA:
            v = [(d, float(x[i])) for i, d in cols if x[i] not in ("", "NaN")]; t, q = np.array([a for a, _ in v]), np.array([b for _, b in v])
            out[:, CUR.index(AREA[x[2]])] = q[t.searchsorted(days - 2, "right") - 1]   # en az 2 gun once bilinen faiz
    return out / 100


def prices():
    P = {c: np.load(ROOT / f"data/{p}_D1.npz") for c, p in PAIR.items()}; D = None
    for z in P.values(): d = z["t"] // DAY; D = d if D is None else np.intersect1d(D, d)
    D = D[(D + 3) % 7 < 5][:-1]; X = np.zeros((len(D), 8))   # hafta ici, son yarim gun haric
    for c, z in P.items(): X[:, CUR.index(c)] = (-1 if PAIR[c].startswith("USD") else 1) * np.log(z["c"][(z["t"] // DAY).searchsorted(D)])
    return D, X


def run(D, X, I, kind, rng=None):
    n = len(D); mon = D.astype("datetime64[D]").astype("datetime64[M]").astype(int); w = np.zeros(8); F, G, K = np.zeros(n), np.zeros(n), np.zeros(n); W = np.zeros((n, 8))
    C = np.array([(0, 0) if c == "USD" else cost(PAIR[c]) for c in CUR]); px = np.array([1 if c == "USD" else __import__("gercek_maliyet").Mj[PAIR[c]]["px"] for c in CUR]); sp, mk = C[:, 0] / px, C[:, 1]
    for i in range(262 if kind == "B" else 1, n):
        dt = D[i] - D[i - 1]; F[i] = w @ (X[i] - X[i - 1]); G[i] = w @ I[i - 1] * dt / 365; K[i] = -np.abs(w) @ mk * dt / 365
        if mon[i] != mon[i - 1]:
            o = np.argsort(I[i] + 1e-9 * np.arange(8)) if rng is None else rng.permutation(8); new = np.zeros(8); new[o[-3:]], new[o[:3]] = 1 / 3, -1 / 3
            if kind == "B": m = X[i] - X[i - 261]; m = m - m.mean(); new[np.sign(new) != np.sign(m)] = 0
            K[i] -= np.abs(new - w) @ sp / 2; w = new
        W[i] = w
    return F, G, K, W


def rep(name, D, F, G, K, a, b):
    s = (D >= day(a)) & (D < day(b)); r = (F + G + K)[s]; y = (D[s][-1] - D[s][0]) / 365.25; q = 21; m = np.add.reduceat(r, np.arange(0, len(r), q)); t = m.mean() / m.std(ddof=1) * len(m) ** .5
    c = np.cumsum(r); dd = (np.maximum.accumulate(np.r_[0, c]) - np.r_[0, c]).max(); f = lambda x: 100 * x[s].sum() / y
    print(f"{name:<24} yillik net %{100 * r.sum() / y:>5.2f} t={t:>5.2f} | fiyat %{f(F):>5.2f} faiz %{f(G):>5.2f} maliyet %{f(K):>5.2f} | oynaklik %{100 * r.std() * 260 ** .5:.1f} en buyuk dusus %{100 * dd:.1f}"); return t


if __name__ == "__main__":
    D, X = prices(); I = rates(D); print(D[0].astype("datetime64[D]"), D[-1].astype("datetime64[D]"), len(D), "gun")
    if sys.argv[1:2] == ["son"]:
        F, G, K, W = run(D, X, I, sys.argv[2]); rep("SINAV " + sys.argv[2], D, F, G, K, "2023-01-01", "2027-01-01"); sys.exit()
    n = D.searchsorted(day("2023-01-01")); D, X, I = D[:n], X[:n], I[:n]; END = "2023-01-01"
    for k in "AB":
        F, G, K, W = run(D, X, I, k); rep(k, D, F, G, K, "2008-01-01", END)
        for a, b in (("2008-01-01", "2010-01-01"), ("2010-01-01", "2015-01-01"), ("2015-01-01", "2020-01-01"), ("2020-01-01", END)): rep(f"   {a[:4]}-{int(b[:4]) - 1}", D, F, G, K, a, b)
        print("   ortalama yon:", {c: round(float(v), 2) for c, v in zip(CUR, W[300:].mean(0) * 3)})
        fk = []; rs = []
        for s in range(100):
            g = np.random.default_rng(s); d = np.diff(X, axis=0, prepend=X[:1]); fk.append(run(D, np.cumsum(d * g.choice([-1, 1], len(d))[:, None], 0), I, k)[0].sum() / 15 * 100)
            if s < 60: q = run(D, X, I, k, g); rs.append(sum(v.sum() for v in q[:3]) / 15 * 100)
        print(f"   sahte fiyatta fiyat kismi: yilda %{np.mean(fk):.2f} +-{np.std(fk) / 10:.2f} | rastgele 3 al 3 sat: ort %{np.mean(rs):.2f}, en iyi %5 siniri %{np.percentile(rs, 95):.2f}")
