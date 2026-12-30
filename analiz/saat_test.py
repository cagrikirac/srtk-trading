"""saat_kurallari.md: python analiz/saat_test.py"""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
from gercek_maliyet import cost, Mj
from srtk.bars import ny_offset
from srtk.mt5_data import load


def uk_offset(t):
    out = np.zeros(len(t), int)
    for y in range(2015, 2028):
        last = lambda mo: (lambda d: d - timedelta(days=(d.weekday() + 1) % 7))(datetime(y, mo, 31, 1, tzinfo=timezone.utc)).timestamp()
        out[(t >= last(3)) & (t < last(10))] = 3600
    return out


def legs(s):
    m = load(s, "M1"); g = -1 if s == "USDCHF" else 1; D = np.arange(m.t[0] // 86400 + 1, m.t[-1] // 86400); D = D[(D + 3) % 7 < 5]; noon = D * 86400 + 43200
    T = (D * 86400 + 7 * 3600 - uk_offset(noon), D * 86400 + 8 * 3600 - ny_offset(noon), D * 86400 + 16 * 3600 - ny_offset(noon))
    I = [m.t.searchsorted(x) for x in T]; ok = np.all([(i < len(m.t)) for i in I], 0); I = [np.minimum(i, len(m.t) - 1) for i in I]
    ok &= np.all([np.abs(m.t[i] - x) <= 600 for i, x in zip(I, T)], 0); p = [np.log(m.o[i]) for i in I]
    return D[ok], -g * (p[1] - p[0])[ok], g * (p[2] - p[1])[ok], cost(s)[0] / Mj[s]["px"], (m, [i[ok] for i in I])


def row(n, r, c, k):
    x = r - k * c; t = x.mean() / x.std(ddof=1) * len(x) ** .5; tg = r.mean() / r.std(ddof=1) * len(r) ** .5
    print(f"{n:<26}{len(r):>5} gun net yilda %{26000 * x.mean():>6.2f} t={t:>5.2f} | maliyetsiz %{26000 * r.mean():>6.2f} t={tg:>5.2f} | kazanan gun %{100 * (x > 0).mean():.0f} | basa bas maliyet {1e4 * r.mean() / k:.2f} baz puan (varsayilan {1e4 * c:.2f})")


if __name__ == "__main__":
    for s in ("EURUSD", "GBPUSD", "USDCHF"):
        D, a, b, c, (m, I) = legs(s); print(s, D[0].astype("datetime64[D]"), D[-1].astype("datetime64[D]"))
        row("  SABAH sat", a, c, 1); row("  OGLEDEN SONRA al", b, c, 1); row("  TOPLAM", a + b, c, 2)
        if s == "EURUSD":
            for y in range(2019, 2027): q = (D >= int(np.datetime64(f"{y}-01-01", "D").astype(int))) & (D < int(np.datetime64(f"{y + 1}-01-01", "D").astype(int))); row(f"    {y}", (a + b)[q], c, 2)
            x = a + b - 2 * c; e = np.cumsum(x); print(f"  en buyuk dusus %{100 * (np.maximum.accumulate(e) - e).max():.1f}")
            for j in (100, 1000): print("  ornek gun", D[j].astype("datetime64[D]"), [str(np.int64(m.t[i[j]]).astype("datetime64[s]"))[11:16] + " UTC " + format(m.o[i[j]], ".5f") for i in I])
