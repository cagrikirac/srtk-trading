"""GBPUSD: gercek alis (ask) ile gir, 20:55'te gercek satisla (bid) cik. Yeniden eskiye gider, 45 sn sinir."""
import sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np, MetaTrader5 as mt
sys.path.insert(0, str(Path(__file__).parent.parent))
from srtk.bars import ny_offset
from srtk.mt5_data import server_to_utc
t0 = time.time(); print(mt.initialize(timeout=30000), flush=True)
U = timezone.utc; probe = np.arange(int(datetime(2026, 1, 1, tzinfo=U).timestamp()), int(datetime(2026, 12, 25, tzinfo=U).timestamp()), 3600)
ut = server_to_utc(probe); shift = dict(zip((ut // 3600).tolist(), (probe - ut).tolist()))
def quote(day, minute):
    loc = int(datetime(day.year, day.month, day.day, tzinfo=U).timestamp()) + minute * 60
    x = loc + 18000; x = loc - int(ny_offset(np.array([x]))[0]); s = x + shift[x // 3600]
    q = mt.copy_ticks_range("GBPUSD", datetime.fromtimestamp(s, U), datetime.fromtimestamp(s + 120, U), mt.COPY_TICKS_INFO)
    return None if q is None or not len(q) else (q["bid"][0], q["ask"][0])
R = {1025: [], 1050: [], 1080: []}; day = datetime(2026, 12, 23)
while time.time() - t0 < 45 and day > datetime(2026, 1, 5):
    if day.weekday() < 4:
        e = quote(day, 1255)
        if e:
            for a in R:
                s = quote(day, a)
                if s: R[a].append(((e[0] - s[1]) * 1e4, (s[0] - e[1]) * 1e4, (s[1] - s[0]) * 1e4, (e[0] - s[0]) * 1e4))
    day -= timedelta(1)
mt.shutdown(); print("en eski gun", day.date(), round(time.time() - t0), "sn")
for a, v in R.items():
    v = np.array(v)
    if len(v): print(f"{a // 60}:{a % 60:02d} {len(v)} gun | long net {v[:, 0].mean():+.2f} +-{v[:, 0].std() / len(v) ** .5:.2f} | short net {v[:, 1].mean():+.2f} | giris spreadi {v[:, 2].mean():.2f} | yalniz bid {v[:, 3].mean():+.2f}")
