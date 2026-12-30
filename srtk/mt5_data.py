"""MetaTrader 5'ten gecmis fiyat okur ve data/ klasorune kaydeder. Emir GONDERMEZ.

Kullanim: python -m srtk.mt5_data GBPUSD XAGUSD --tf M10
"""
import argparse
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from .bars import Minutes

DATA = Path(__file__).resolve().parent.parent / "data"


def _last_sunday(year, month):
    d = datetime(year, month, 31, tzinfo=timezone.utc)
    return int((d - timedelta(days=(d.weekday() + 1) % 7)).timestamp())


def server_to_utc(t):
    """Sunucu saati UTC+2, Avrupa yaz saatinde UTC+3 (MetaQuotes-Demo ile dogrulandi)."""
    t = np.asarray(t, dtype=np.int64)
    out = t - 2 * 3600
    y0, y1 = (datetime.fromtimestamp(int(x), timezone.utc).year for x in (t.min(), t.max()))
    for y in range(y0, y1 + 1):
        start, end = (_last_sunday(y, mo) + 3600 for mo in (3, 10))
        summer = t - 3 * 3600
        out = np.where((summer >= start) & (summer < end), summer, out)
    return out


def fetch(symbol, tf="M1", since=2016, budget=50):
    """Geriye dogru 30'ar gunluk parcalar okur; eski veriyi MT5 sunucudan indirir.

    budget saniye dolunca durur. Tekrar calistirinca MT5'in indirdigi yerden daha geriye gider.
    """
    import MetaTrader5 as mt
    mt.symbol_select(symbol, True)
    code, parts, t0 = getattr(mt, f"TIMEFRAME_{tf}"), [], time.time()
    end, floor = int(time.time()) + 86400, int(datetime(since, 1, 1, tzinfo=timezone.utc).timestamp())
    empty = 0
    while end > floor and empty < 3 and time.time() - t0 < budget:
        start = end - 30 * 86400
        r = None
        for _ in range(8):
            r = mt.copy_rates_range(symbol, code, start, end - 1)
            r = r[(r["time"] >= start) & (r["time"] < end)] if r is not None and len(r) else None
            # Parcanin basi eksikse indirme suruyordur, biraz bekle.
            if r is not None and len(r) and r["time"][0] < start + 5 * 86400:
                break
            time.sleep(0.5)
        if r is None or len(r) == 0:
            empty += 1
        else:
            empty = 0
            parts.append(r)
        end = start
    if not parts:
        raise RuntimeError(f"{symbol} {tf} verisi gelmedi: {mt.last_error()}")
    r = np.concatenate(parts[::-1])
    _, keep = np.unique(r["time"], return_index=True)
    r = r[keep]
    return Minutes(server_to_utc(r["time"]), *(r[k].astype(float) for k in ("open", "high", "low", "close")))


def save(symbol, tf, m):
    DATA.mkdir(exist_ok=True)
    p = DATA / f"{symbol}_{tf}.npz"
    np.savez_compressed(p, t=m.t, o=m.o, h=m.h, l=m.l, c=m.c)
    return p


def load(symbol, tf="M1"):
    d = np.load(DATA / f"{symbol}_{tf}.npz")
    return Minutes(d["t"], d["o"], d["h"], d["l"], d["c"])


def main():
    import MetaTrader5 as mt
    a = argparse.ArgumentParser()
    a.add_argument("symbols", nargs="+")
    a.add_argument("--tf", default="M1")
    a = a.parse_args()
    if not mt.initialize(timeout=20000):
        raise SystemExit(f"MT5'e baglanilamadi: {mt.last_error()}")
    try:
        for s in a.symbols:
            m = fetch(s, a.tf)
            p = save(s, a.tf, m)
            d = m.t[[0, -1]].astype("datetime64[s]")
            print(f"{s} {a.tf}: {len(m.t)} mum, {d[0]} - {d[1]} UTC, {p.stat().st_size / 1e6:.1f} MB")
    finally:
        mt.shutdown()


if __name__ == "__main__":
    main()
