"""COT testi icin MT5'ten gunluk fiyat (yalnizca okur) -> data/SYM_D1.npz"""
import sys, time
from pathlib import Path
import numpy as np
import MetaTrader5 as mt
D = lambda t: str(np.int64(t).astype("datetime64[s]"))[:10]
if not mt.initialize(timeout=15000): sys.exit(f"baglanamadi {mt.last_error()}")
for s in ["USDJPY", "AUDUSD", "USDCAD", "USDCHF", "NZDUSD", "XAUUSD", "XAGUSD"]:
    mt.symbol_select(s, True); r = None
    for _ in range(3):
        r = mt.copy_rates_from_pos(s, mt.TIMEFRAME_D1, 0, 5000)
        if r is not None and len(r) > 3000: break
        time.sleep(1)
    if r is None or not len(r): print(s, "yok", mt.last_error(), flush=True); continue
    np.savez_compressed(Path(__file__).parent.parent / "data" / f"{s}_D1.npz", t=r["time"].astype("int64"), **{k: r[n].astype(float) for k, n in zip("ohlc", ("open", "high", "low", "close"))})
    d = np.diff(r["time"]) / 86400; print(s, len(r), D(r["time"][0]), D(r["time"][-1]), "en buyuk bosluk gun", d.max(), "2013 sonrasi", d[r["time"][1:] > 1356998400].max(), flush=True)
mt.shutdown()
