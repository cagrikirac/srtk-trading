"""CFTC legacy COT raporlari -> {piyasa: (rapor gunu epoch, ticari net, buyuk spekulator net, kucuk yatirimci net, acik pozisyon)}"""
import csv, io, zipfile
from pathlib import Path
import numpy as np
CODES = {"099741": "EUR", "096742": "GBP", "097741": "JPY", "232741": "AUD", "090741": "CAD", "092741": "CHF", "112741": "NZD", "088691": "XAU", "084691": "XAG"}


def read():
    out = {v: {} for v in CODES.values()}
    for p in sorted((Path(__file__).parent.parent / "data" / "cot").glob("deacot*.zip")):
        with zipfile.ZipFile(p) as z:
            rows = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), "latin-1")); h = [c.strip().lower() for c in next(rows)]
            nl, ns = h.index("noncommercial positions-long (all)"), h.index("noncommercial positions-short (all)")
            cl, cs = h.index("commercial positions-long (all)"), h.index("commercial positions-short (all)")
            rl, rs, oi = h.index("nonreportable positions-long (all)"), h.index("nonreportable positions-short (all)"), h.index("open interest (all)")
            dt, code = h.index("as of date in form yyyy-mm-dd"), h.index("cftc contract market code")
            for r in rows:
                k = CODES.get(r[code].strip())
                if k:
                    v = lambda i: float(r[i].replace(",", "")); t = int(np.datetime64(r[dt].strip()[:10], "s").astype("int64"))
                    out[k][t] = (v(cl) - v(cs), v(nl) - v(ns), v(rl) - v(rs), v(oi))
    return {k: np.array([(t, *d[t]) for t in sorted(d)]) for k, d in out.items()}
