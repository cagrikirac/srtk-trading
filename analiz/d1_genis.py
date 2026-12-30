"""MT5'te gunluk gecmisi olan diger piyasalar (yalnizca okur). python analiz/d1_genis.py liste | SEMBOL..."""
import sys, time
from pathlib import Path
import numpy as np
import MetaTrader5 as mt
D = lambda t: str(np.int64(t).astype("datetime64[s]"))[:10]
if not mt.initialize(timeout=15000): sys.exit(f"baglanamadi {mt.last_error()}")
if sys.argv[1] == "liste":
    from collections import defaultdict
    g = defaultdict(list)
    for s in mt.symbols_get(): g["\\".join(s.path.split("\\")[:2])].append(s.name)
    for k, v in g.items(): print(k, len(v), v[:14])
else:
    for s in sys.argv[1:]:
        if not mt.symbol_select(s, True): print(s, "yok", flush=True); continue
        r = None
        for _ in range(2):
            r = mt.copy_rates_from_pos(s, mt.TIMEFRAME_D1, 0, 5000)
            if r is not None and len(r) > 1500: break
            time.sleep(2)
        if r is None or not len(r): print(s, "veri yok", mt.last_error(), flush=True); continue
        x = mt.symbol_info(s); print(s, len(r), D(r["time"][0]), D(r["time"][-1]), "spread", x.spread * x.point, "swap", x.swap_mode, x.swap_long, x.swap_short, flush=True)
        if len(r) > 1000: np.savez_compressed(Path(__file__).parent.parent / "data" / f"{s}_D1.npz", t=r["time"].astype("int64"), **{k: r[n].astype(float) for k, n in zip("ohlc", ("open", "high", "low", "close"))})
mt.shutdown()
