import numpy as np
from seans_test import job, SYMBOLS, stat
if __name__ == "__main__":
    x = [v for s in SYMBOLS for v in job((s, "gercek")) if v[0] == ("HAFTASONU", 2, "Cuma")]
    w = {}
    for v in x: w.setdefault(int(v[2] // 604800), []).append(v)
    o = sorted(w, key=lambda k: -sum(v[3] for v in w[k])); T = sum(v[3] for v in x)
    print("islem", len(x), "farkli hafta sonu", len(w), "toplam", round(T, 1))
    for k in o[:4]: print(np.datetime64(k * 604800, "s").astype("datetime64[D]"), len(w[k]), "parite, toplam katkisi %", round(100 * sum(v[3] for v in w[k]) / T))
    y = [v for k in o[3:] for v in w[k]]; a = stat(y); print("en iyi 3 hafta sonu cikinca net", round(a[1], 2), "t", round(a[3], 2)); m = [np.mean([v[3] for v in w[k]]) for k in w]; print("hafta basi ortalama", round(np.mean(m), 2), "t", round(np.mean(m) / np.std(m, ddof=1) * len(m) ** .5, 2))
