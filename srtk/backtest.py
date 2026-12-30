"""Pariteleri ayni kurallarla test eder.

Kullanim: python -m srtk.backtest EURUSD USDJPY --wait 10 20
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

from .engine import Config, run
from .mt5_data import load

# Spread varsayimi: doviz 1 pip, gumus 0.02, altin 0.30 dolar. Swap ve komisyon yok.
CONFIGS = {s: Config(spread=0.0001) for s in ("GBPUSD", "EURUSD", "AUDUSD", "USDCAD", "USDCHF")}
CONFIGS["USDJPY"] = Config(tick=0.001, spread=0.01)
CONFIGS["XAGUSD"] = Config(tick=0.001, spread=0.02, anchor_hour=18)
CONFIGS["XAUUSD"] = Config(tick=0.01, spread=0.30, anchor_hour=18)


def job(args):
    sym, waits = args
    m, cfg = load(sym, "M1"), CONFIGS[sym]
    out = {}
    for w in waits:
        ts = [t for t in run(m, replace(cfg, max_wait_1h=w)).trades if t.reason != "OPEN"]
        out[w] = [(t.entry_t, t.kind, t.side, t.r, cfg.spread / abs(t.entry - t.stop0)) for t in ts]
    return sym, m.t[[0, -1]].astype("datetime64[s]").astype(str).tolist(), out


def line(name, ts):
    r = np.array([t[3] for t in ts])
    k = np.array([t[4] for t in ts])
    if len(r) < 2:
        return f"{name:<16}{len(r):>4} islem"
    return (f"{name:<16}{len(r):>4} islem  toplam {r.sum():>7.1f}R  ort {r.mean():>6.3f} +- {r.std(ddof=1) / len(r) ** .5:.3f}"
            f"  spreadsiz {(r + k).mean():>6.3f}  kazanan %{100 * (r > 0).mean():.0f}")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("symbols", nargs="+")
    a.add_argument("--wait", nargs="+", type=int, default=[20])
    a = a.parse_args()
    with ProcessPoolExecutor(min(4, len(a.symbols))) as ex:
        res = list(ex.map(job, [(s, a.wait) for s in a.symbols]))
    for w in a.wait:
        print(f"--- en fazla {w} mum")
        every = []
        for sym, span, out in res:
            print(line(sym, out[w]), " ", span[0][:10], "-", span[1][:10])
            every += out[w]
        print(line("HEPSI", every))
        for kind in ("2MB", "TREND"):
            print(line("  " + kind, [t for t in every if t[1] == kind]))
        for side in ("LONG", "SHORT"):
            print(line("  " + side, [t for t in every if t[2] == side]))


if __name__ == "__main__":
    main()
