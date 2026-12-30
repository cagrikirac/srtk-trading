"""Varsayilan spread ve tasima gideri, MT5'teki gercek degerlerle ayni mi? (yalnizca okur)"""
import sys, json, time
from pathlib import Path
import numpy as np
import MetaTrader5 as mt
sys.path.insert(0, str(Path(__file__).parent.parent))
from srtk.blind import SYMBOLS
if not mt.initialize(timeout=15000): sys.exit(f"baglanamadi {mt.last_error()}")
a = mt.account_info(); print("hesap turu (0 demo):", a.trade_mode if a else None, flush=True); out = {}
for s, cfg in SYMBOLS.items():
    mt.symbol_select(s, True); x = mt.symbol_info(s)
    if x is None: print(s, "yok"); continue
    r = mt.copy_rates_from_pos(s, mt.TIMEFRAME_M1, 0, 7000); med = p90 = float("nan")
    if r is not None and len(r): sp = r["spread"] * x.point; med, p90 = float(np.median(sp)), float(np.percentile(sp, 90)); px = float(r["close"][-1])
    else: px = x.bid
    k = {1: x.point, 5: px / 36000, 6: px / 36000}.get(x.swap_mode); yil = [None if k is None or not px else 100 * v * k * 365 / px for v in (x.swap_long, x.swap_short)]
    out[s] = dict(varsayilan=cfg.spread, medyan=med, p90=p90, swap_mode=x.swap_mode, swap=(x.swap_long, x.swap_short), yillik=yil, px=px)
    print(f"{s} spread varsayilan {cfg.spread:g} gercek medyan {med:.5g} p90 {p90:.5g} oran {cfg.spread / med if med else 0:.2f} | swap mod {x.swap_mode} {x.swap_long} {x.swap_short} yillik % {[None if v is None else round(v, 2) for v in yil]}", flush=True)
mt.shutdown(); Path("data/maliyet.json").write_text(json.dumps(out, indent=1))
