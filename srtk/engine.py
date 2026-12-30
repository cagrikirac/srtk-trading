"""Kurulum bulucu: 12 saatlik bolge -> 1 saatlik MB -> 10 dakikalik onay -> islem takibi.

Kod yalnizca long yonu bilir. Short icin fiyat ters cevrilir (Minutes.mirrored).
"""
from collections import Counter
from dataclasses import dataclass, field

import numpy as np

from .bars import atr, ema, ny_offset, resample
from .structure import Leg, Scanner, has_two_mb


@dataclass
class Config:
    tick: float = 0.00001         # giris, tepenin bu kadar ustunden
    spread: float = 0.0           # islem basina maliyet (fiyat birimi)
    anchor_hour: int = 17         # 12 saatlik mumun New York acilisi (gumus/altin: 18)
    impulse_atr: float = 1.5      # ONERI: hacimli mum en az bu kadar ATR
    # Trend cizgisinin mum basina dususu (ATR kati). Gumus ornegi yaklasik 0.19.
    line_slope_atr: float = 0.05      # ONERI: daha yatik cizgi sayilmaz
    line_slope_max_atr: float = 0.28  # ONERI: daha dik cizgide kucuk yukselisler kirilim gibi gorunur
    touch_tol_atr: float = 0.0    # EMA 10 temasinda izin verilen pay (ATR kati)
    line_min_gap: int = 2         # temas mumu tepenin hemen yanindaki mum olamaz
    max_wait_1h: int = 20         # cizgi kirilimindan girise en fazla bu kadar 1 saatlik mum
    # Cizgiye tepe disinda birden fazla mumun fitili degiyorsa fitille kirilim yeterli.
    # Tek temas varsa kirilim hacimli olmali; zaman gectigi icin cizgiden tasan mum sayilmaz.
    line_touch_tol_atr: float = 0.1  # ONERI: fitil cizgiye bu kadar yakinsa temas sayilir
    break_atr_1h: float = 1.5        # ONERI: hacimli kirilim = 1 saatlik mum boyu / ATR
    # Asagidaki ikisi tek bir yorumdan cikti ve begenilen islemleri de eliyor: kapali.
    fresh_trend_mb: bool = False  # EMA 100 yeni gecildiyse once bir 12 saatlik MB beklenir
    mb1_at_low: bool = False      # MB1 geri cekilmenin en dibinde olmali
    warmup_12h: int = 100
    no_entry_from: int = 16 * 60 + 55   # New York dakikasi: yalnizca market rollover
    no_entry_to: int = 17 * 60 + 10


@dataclass
class Trade:
    side: str
    kind: str          # "2MB" veya "TREND"
    entry_t: int
    entry: float
    stop0: float
    top12: float       # 12 saatlik tepe
    exit_t: int = 0
    exit: float = 0.0
    r: float = 0.0
    reason: str = "OPEN"
    # Yalnizca grafikte gostermek icin:
    entry_i: int = 0
    mb: object = None        # giris yapilan 1 saatlik MB
    mb1: object = None       # 2MB yolunda onceki MB
    top_bar: int = 0         # 12 saatlik tepe mumu
    line: tuple = None       # (temas mumu, egim) kirilan trend cizgisi


@dataclass
class _Live:
    trade: Trade
    setup: object
    stop: float
    leg: Leg
    mb_formed: bool = False


@dataclass
class _Setup:
    high: float
    bar: int
    scan: Scanner
    touched: bool = False
    slope: float = None   # aktif cizginin egimi (kirilinca None)
    touch: int = None     # cizginin degdigi mum
    line: tuple = None    # son kirilan cizgi (temas mumu, egim)
    broken: bool = False  # gecerli bir cizgi kirildi (artik yeniden cizilmez)
    broken_i: int = 0
    touches: int = 0      # cizgiye degen mum sayisi (tepe haric)
    line_leg: Leg = None
    traded: bool = False
    busy: bool = False


@dataclass
class Result:
    trades: list = field(default_factory=list)
    rejects: Counter = field(default_factory=Counter)
    setups: int = 0


def _trend_has_mb(f, e100):
    """Fiyat EMA 100'un ustune ciktigindan beri 12 saatlikte en az bir MB tamamlandi mi?"""
    out = np.zeros(len(f.c), dtype=bool)
    pivots, done = [], False
    for k in range(1, len(f.c)):
        if f.c[k] < e100[k]:
            pivots, done = [], False
            continue
        if any(f.h[k] > p for p in pivots):
            done = True
        if f.c[k - 1] >= e100[k - 1] and f.h[k] < f.h[k - 1]:
            pivots.append(float(f.h[k - 1]))
        out[k] = done
    return out


def _run_long(m, cfg, side):
    res = Result()
    f12 = resample(m, 12 * 3600, cfg.anchor_hour)
    f1, f10 = resample(m, 3600), resample(m, 600)
    e10, e20, e100 = (ema(f12.c, n) for n in (10, 20, 100))
    a12 = atr(f12)
    a1 = atr(f1)
    e1max = np.maximum.reduce([ema(f1.c, n) for n in (10, 20, 50, 100, 200)])
    ny_min = ((m.t + ny_offset(m.t)) % 86400) // 60
    blocked = (ny_min >= cfg.no_entry_from) & (ny_min < cfg.no_entry_to)

    idx12, H, L, O = f12.idx.tolist(), m.h.tolist(), m.l.tolist(), m.o.tolist()
    frac = ((f12.clock - f12.start[f12.idx]) / f12.size).tolist()
    sign = 1 if side == "LONG" else -1
    setup, top, impulse, live = None, None, False, []
    prev = idx12[0]

    mature = _trend_has_mb(f12, e100)

    def real_break(i, entry):
        """Cizginin gercekten kirildigi 1 saatlik mum; yoksa None."""
        first, now = int(f1.idx[setup.broken_i]), int(f1.idx[i])
        if setup.touches > 1:
            return first
        for k in range(max(first, 1), now):
            if f1.c[k] > f1.o[k] and f1.h[k] - f1.l[k] >= cfg.break_atr_1h * a1[k - 1]:
                return k
        s0 = int(f1.idx.searchsorted(now))  # henuz kapanmamis mum: yalnizca su ana kadarki kismi
        low = min(O[s0], min(L[s0:i], default=O[s0]))
        if entry > O[s0] and entry - low >= cfg.break_atr_1h * a1[now - 1]:
            return now
        return None

    def try_entry(i, mb, kind):
        entry = max(mb.high + cfg.tick, O[i])
        why = None
        if not setup.touched:
            why = "12s bolgeye degmedi"
        elif entry >= setup.high:
            why = "12s tepe gecildi"
        elif blocked[i]:
            why = "rollover saati"
        elif f1.idx[i] < 1 or e1max[f1.idx[i] - 1] >= entry:
            why = "1s EMA ustte"
        elif kind == "2MB" and setup.slope is not None:
            why = "once trend cizgisi kirilmali"
        elif setup.broken and real_break(i, entry) is None:
            why = "cizgi kirilimi hacimsiz"
        elif kind == "TREND" and f1.idx[i] - real_break(i, entry) > cfg.max_wait_1h:
            why = "kirilimdan sonra cok bekledi"
        elif cfg.fresh_trend_mb and not mature[idx12[i] - 1]:
            why = "12s trend yeni, MB yok"
        elif not has_two_mb(f10, m, mb.top_i, i):
            why = "10dk 2 MB yok"
        if why:
            res.rejects[f"{kind}: {why}"] += 1
            return False
        tr = Trade(side, kind, int(m.t[i]), sign * entry, sign * mb.low, sign * setup.high,
                   entry_i=i, mb=mb, mb1=setup.scan.last_mb1 if kind == "2MB" else None,
                   top_bar=setup.bar, line=setup.line if kind == "TREND" else None)
        res.trades.append(tr)
        live.append(_Live(tr, setup, mb.low, Leg(i, H[i], f1.idx)))
        setup.traded = setup.busy = True
        setup.line_leg = None
        return True

    for i in range(len(H)):
        hi, lo, b = H[i], L[i], idx12[i]

        # --- acik islemler ---
        for p in live[:]:
            tr = p.trade
            entry, risk = sign * tr.entry, sign * (tr.entry - tr.stop0)
            if lo <= p.stop:
                out = min(p.stop, O[i])
                tr.exit_t, tr.exit = int(m.t[i]), sign * out
                tr.r = (out - entry - cfg.spread) / risk
                tr.reason = "STOP" if p.stop < entry else ("BE" if p.stop == entry else "TRAIL")
                live.remove(p)
                p.setup.busy = False
                if p.setup.broken:
                    p.setup.line_leg = Leg(i, hi, f1.idx)
                continue
            mb = p.leg.step(i, hi, lo)
            if mb:
                p.mb_formed = True
                p.stop = max(p.stop, mb.low)
            elif not p.mb_formed and hi >= entry + risk:
                p.stop = max(p.stop, entry)

        # --- 12 saatlik mum kapandi ---
        if b != prev:
            c, prev = b - 1, b
            if c >= cfg.warmup_12h:
                strong = (f12.c[c] > f12.o[c]
                          and f12.h[c] - f12.l[c] >= cfg.impulse_atr * a12[c - 1]
                          and f12.h[c] > max(e10[c], e20[c]))  # fitil yeterli
                if strong and not impulse:
                    impulse, top = True, None
                elif impulse and f12.l[c] < e20[c] and not strong:
                    impulse, setup, top = False, None, None
                if impulse and (top is None or f12.h[c] > top):
                    top = float(f12.h[c])
                    setup = _Setup(top, c, Scanner(f1, m, i, single=True, mb1_at_low=cfg.mb1_at_low))
                    res.setups += 1
                elif setup:
                    if f12.l[c] <= e10[c] + cfg.touch_tol_atr * a12[c]:
                        setup.touched = True
                    # Tepeden, sonraki mumlarin hicbirini kesmeyen cizgi. Yeni mum baska bir
                    # temas noktasi verirse cizgi yeniden cizilir.
                    n = np.arange(setup.bar + 1, c + 1)
                    s = (f12.h[n] - setup.high) / (n - setup.bar)
                    j = int(s.argmax())
                    if not setup.broken:
                        gap = setup.high + s[j] * (n - setup.bar) - f12.h[n]
                        setup.touches = int((gap <= cfg.line_touch_tol_atr * a12[c]).sum())
                    if not setup.broken and n[j] != setup.touch:
                        setup.touch, s = int(n[j]), float(s[j])
                        steep = -s / a12[c]
                        ok = (cfg.line_slope_atr <= steep <= cfg.line_slope_max_atr
                              and setup.touch - setup.bar >= cfg.line_min_gap)
                        setup.slope = s if ok else None
        if not impulse:
            continue

        # --- kurulum gecerli mi (fitil yeterli) ---
        if lo < e20[b - 1] or lo < e100[b - 1]:
            impulse, setup, top = False, None, None
            continue
        if setup is None:
            continue
        if hi > setup.high:
            setup = None
            continue
        if lo <= e10[b - 1] + cfg.touch_tol_atr * a12[b - 1]:
            setup.touched = True

        # --- girisler ---
        mb2 = setup.scan.step(i, hi, lo)
        line_mb = setup.line_leg.step(i, hi, lo) if setup.line_leg else None
        if setup.slope is not None:
            line = setup.high + setup.slope * (b + frac[i] - setup.bar)
            if hi > line:
                setup.line = (setup.touch, setup.slope)
                setup.slope, setup.broken, setup.broken_i = None, True, i
                if not setup.busy:
                    # MB, cizginin degdigi tepeden baslar.
                    s0, s1 = f12.idx.searchsorted([setup.line[0], setup.line[0] + 1])
                    k = int(s0 + m.h[s0:s1].argmax())
                    leg = Leg(k, H[k], f1.idx)
                    for q in range(k + 1, i):
                        leg.step(q, H[q], L[q])
                    setup.line_leg = leg
                    line_mb = leg.step(i, hi, lo)
        if setup.busy:
            continue
        if line_mb and try_entry(i, line_mb, "TREND"):
            continue
        if mb2 and not setup.traded:
            try_entry(i, mb2, "2MB")
    return res


def run(m, cfg):
    a, b = _run_long(m, cfg, "LONG"), _run_long(m.mirrored(), cfg, "SHORT")
    return Result(sorted(a.trades + b.trades, key=lambda t: t.entry_t),
                  a.rejects + b.rejects, a.setups + b.setups)
