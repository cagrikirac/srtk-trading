"""Yahoo'dan gunluk ETF verisi indirir: python analiz/etf_indir.py  ->  data/etf/SEMBOL.npz"""
import json, subprocess, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
S = "SPY QQQ IWM EFA EEM EWJ EWG EWU EWZ FXI TLT IEF LQD TIP USO UNG DBA DBB VNQ GLD SLV DBC AGG FXE FXY FXB FXA FXC ^IRX".split()
out = Path(__file__).parent.parent / "data" / "etf"; out.mkdir(parents=True, exist_ok=True)


def get(s):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=946684800&period2=1798329600&interval=1d&events=div%2Csplit"
    # IPv4 zorunlu: IPv6 bu baglantida her istekte uzun sure bekletiyor
    r = json.loads(subprocess.run(["curl", "-4", "-sf", "-m", "40", "--retry", "2", "-A", "Mozilla/5.0", u], capture_output=True, check=True).stdout)["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    a = np.array([r["timestamp"], q["open"], q["high"], q["low"], q["close"], r["indicators"]["adjclose"][0]["adjclose"]], float)
    a = a[:, np.isfinite(a).all(0)]
    t, o, h, l, c, adj = a
    k = np.ones(len(c)) if s == "^IRX" else adj / c
    # bazi eski kayitlarda acilis/kapanis aralik disinda: araligi genislet
    h, l = np.maximum.reduce([o, h, c]), np.minimum.reduce([o, l, c])
    np.savez(out / f"{s.strip('^')}.npz", t=t.astype(np.int64), o=o * k, h=h * k, l=l * k, c=c * k)
    d = np.abs(np.diff(np.log(np.maximum(c * k, 1e-9))))
    return (f"{s:5} {len(t):5} gun {str(np.datetime64(int(t[0]), 's'))[:10]} - {str(np.datetime64(int(t[-1]), 's'))[:10]}  en buyuk gunluk hareket %{100*d.max():.0f}  en uzun ara {np.diff(t).max()/86400:.0f} gun  sifir/eksi {int((l<=0).sum())}")


with ThreadPoolExecutor(3) as ex:
    for x in ex.map(get, S):
        print(x, flush=True)
