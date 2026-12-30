"""1 dakikalik veriden ust zaman dilimlerini, EMA ve ATR degerlerini uretir.

Zamanlar UTC epoch saniyesidir ve mumun ACILIS anini gosterir.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import numpy as np


def _nth_sunday(year, month, n):
    first = datetime(year, month, 1, tzinfo=timezone.utc)
    return first + timedelta(days=(6 - first.weekday()) % 7 + 7 * (n - 1))


def ny_offset(t):
    """New York saatinin UTC farki (saniye). ABD yaz saati kurali 2007'den beri ayni."""
    t = np.asarray(t, dtype=np.int64)
    off = np.full(t.shape, -5 * 3600, dtype=np.int64)
    if t.size == 0:
        return off
    y0 = datetime.fromtimestamp(int(t.min()), timezone.utc).year
    y1 = datetime.fromtimestamp(int(t.max()), timezone.utc).year
    for y in range(y0, y1 + 1):
        start = (_nth_sunday(y, 3, 2) + timedelta(hours=7)).timestamp()
        end = (_nth_sunday(y, 11, 1) + timedelta(hours=6)).timestamp()
        off[(t >= start) & (t < end)] = -4 * 3600
    return off


@dataclass
class Minutes:
    t: np.ndarray
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray

    def mirrored(self):
        """Short tarafi, fiyati ters cevirip ayni long kurallariyla bulunur."""
        return Minutes(self.t, -self.o, -self.l, -self.h, -self.c)

    def cut(self, n):
        return Minutes(self.t[:n], self.o[:n], self.h[:n], self.l[:n], self.c[:n])


@dataclass
class Frame:
    idx: np.ndarray    # her dakikanin ait oldugu mumun sirasi
    start: np.ndarray  # mumun baslangici (saniye, kendi saat ekseninde)
    clock: np.ndarray  # dakikalarin ayni eksendeki zamani
    size: int
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray


def resample(m, seconds, ny_anchor_hour=None):
    """ny_anchor_hour verilirse mumlar New York saatine gore acilir (12 saatlik icin)."""
    clock = m.t
    if ny_anchor_hour is not None:
        clock = m.t + ny_offset(m.t) - ny_anchor_hour * 3600
    bucket = clock // seconds
    first = np.r_[0, np.flatnonzero(np.diff(bucket)) + 1]
    last = np.r_[first[1:], len(bucket)] - 1
    idx = np.zeros(len(bucket), dtype=np.int64)
    idx[first[1:]] = 1
    return Frame(np.cumsum(idx), bucket[first] * seconds, clock, seconds, m.o[first],
                 np.maximum.reduceat(m.h, first), np.minimum.reduceat(m.l, first), m.c[last])


def ema(x, n):
    out = np.empty(len(x))
    a, v = 2.0 / (n + 1), float(x[0])
    for i, p in enumerate(x.tolist()):
        v += a * (p - v)
        out[i] = v
    return out


def atr(f, n=14):
    prev = np.r_[f.c[0], f.c[:-1]]
    tr = np.maximum(f.h, prev) - np.minimum(f.l, prev)
    out = np.empty(len(tr))
    v = float(tr[0])
    for i, x in enumerate(tr.tolist()):
        v += (x - v) / min(i + 1, n)
        out[i] = v
    return out
