import numpy as np
from gpt4_test import *
if __name__ == "__main__":
    NEW = ("USDCAD", "USDCHF", "NZDUSD", "XAUUSD", "XAGUSD")
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(job, [(s, "D1", 0, 0.) for s in SYMS + NEW]))
    for nm, rr in (("ilk 4", R[:4]), ("yeni 5", R[4:]), ("9 birlikte", R)):
        for n in (100, 120, 150, 180, 200):
            m = met(rr, ("A", n)); print(nm, n, f"n={m['n']} net={m['net']:+.3f} t={m['t']:.2f} dusus %{m['dd']:.1f} toplam %{m['tot']:.1f}")
        p = ("A", 150)
        for a, lo, hi in (("gelistirme", 0, VAL), ("dogrulama", VAL, OOS)): m = met(rr, p, lo, hi); print("  ", a, f"n={m['n']} net={m['net']:+.3f} t={m['t']:.2f}")
        tr, mo, ks = merge(rr, p); r = np.sort([x[4] for x in tr]); print("   en iyi 5 islem:", r[-5:].round(1), "| onlar olmadan ortalama", r[:-5].mean().round(3))
        y = np.array(ks) // 12 + 1970; print("   yillar % (0.5 risk):", {int(k): round(float(mo[y == k].sum() * .5), 1) for k in np.unique(y)})
    print("parite:", {r[0][0]: round(met([r], p)["net"], 3) for r in R})
