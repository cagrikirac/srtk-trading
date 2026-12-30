"""4 saatlik gecmisi tek baglantiyla ceker: python analiz/h4_cek.py XPTUSD EURJPY ..."""
import sys, time
import MetaTrader5 as mt
import numpy as np
t0 = time.time()
if not mt.initialize(timeout=30000):
    sys.exit(f"baglanamadi {mt.last_error()}")
print("baglandi", round(time.time() - t0, 1), flush=True)
for s in sys.argv[1:]:
    mt.symbol_select(s, True)
    n, r = 0, None
    for _ in range(5):
        r = mt.copy_rates_from_pos(s, mt.TIMEFRAME_H4, 0, 30000)
        k = 0 if r is None else len(r)
        if k > 3000 and k == n:
            break
        n = k
        time.sleep(0.5)
    if not k:
        print(s, "veri yok", mt.last_error(), flush=True)
        continue
    np.savez_compressed(f"data/{s}_H4.npz", t=r["time"], o=r["open"], h=r["high"], l=r["low"], c=r["close"])
    d = r["time"].astype("datetime64[s]").astype("datetime64[D]")
    i = mt.symbol_info(s)
    print(s, k, d[0], d[-1], "bosluk", int(np.diff(d).astype(int).max()), "spread", round(i.spread * i.point, 5), round(time.time() - t0, 1), flush=True)
mt.shutdown()
