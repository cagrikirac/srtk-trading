"""GBPUSD: New York saatine gore spread ve alis fiyatindan girilen 20:55 cikisli islem."""
import sys
from pathlib import Path
import numpy as np, MetaTrader5 as mt
sys.path.insert(0, str(Path(__file__).parent.parent))
from srtk.bars import ny_offset
from srtk.mt5_data import server_to_utc
print(mt.initialize(timeout=30000), flush=True)
r = mt.copy_rates_from_pos("GBPUSD", mt.TIMEFRAME_M1, 0, 90000); mt.shutdown()
t = server_to_utc(r["time"].astype("int64")); t = t + ny_offset(t); d, mn = t // 86400, (t % 86400) // 60
sp = r["spread"] * .1  # pip
print(len(r), "mum", str(np.int64(t[0]).astype("datetime64[s]"))[:10])
for a, b in ((720, 780), (1000, 1015), (1020, 1025), (1035, 1040), (1050, 1055), (1080, 1085), (1140, 1145), (1255, 1260)):
    q = (mn >= a) & (mn < b); print(f"{a // 60}:{a % 60:02d} spread ortalama {sp[q].mean():.2f} ortanca {np.median(sp[q]):.2f} pip")
end = {int(d[k]): r["open"][k] for k in np.flatnonzero((mn >= 1255) & (mn < 1260))[::-1]}
for a in (1010, 1020, 1025, 1035, 1050, 1080):
    s = {int(d[k]): (r["open"][k], sp[k]) for k in np.flatnonzero((mn >= a) & (mn < a + 5))[::-1]}
    x = np.array([((end[k] - s[k][0]) * 1e4, s[k][1]) for k in s if k in end]); n = x[:, 0] - x[:, 1]
    print(f"giris {a // 60}:{a % 60:02d}: spreadsiz {x[:, 0].mean():+.2f}, spread dahil {n.mean():+.2f} +-{n.std() / len(n) ** .5:.2f} pip, {len(n)} gun")
