"""GBPUSD 17:00-21:00 New York long: kar gercek mi, yoksa spread acilmasinin izi mi?"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent.parent))
from srtk.bars import ny_offset
from srtk.mt5_data import load
m = load("GBPUSD", "M1"); t = m.t + ny_offset(m.t); day = t // 86400; mn = (t % 86400) // 60
u = lambda s: int(np.datetime64(s, "s").astype("int64"))
def px(minute, arr):  # o dakikada ya da sonraki 5 dakikada ilk acilis
    out = {}
    for k in np.flatnonzero((mn >= minute) & (mn < minute + 5))[::-1]: out[int(day[k])] = (arr[k], m.t[k])
    return out
end = px(20 * 60 + 55, m.o)
for lab, a, b in (("2023 oncesi", 0, u("2023-01-01")), ("2023 ve sonrasi", u("2023-01-01"), 1 << 40)):
    print(lab)
    for hh, mm in ((16, 50), (17, 0), (17, 5), (17, 15), (17, 30), (18, 0), (19, 0)):
        s = px(hh * 60 + mm, m.o); r = np.array([(end[d][0] - s[d][0]) * 1e4 for d in s if d in end and a <= s[d][1] < b])
        print(f"  giris {hh}:{mm:02d} -> 20:55 cikis: {r.mean():+.2f} pip (spreadsiz) +-{r.std() / len(r) ** .5:.2f}, {len(r)} gun")
