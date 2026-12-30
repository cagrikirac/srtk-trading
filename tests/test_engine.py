"""Calistirma: python -m unittest discover -s tests -t ."""
import calendar
import time
import unittest

import numpy as np

from srtk.bars import Minutes, ema, ny_offset, resample
from srtk.engine import Config, _run_long, run
from srtk.structure import Leg, Scanner, has_two_mb


def utc(*a):
    return calendar.timegm(a + (0,) * (6 - len(a)))


def path(points, start=utc(2025, 1, 6), wick=0.0):
    """points: [(dakika, fiyat)...] arasini duz cizgiyle doldurur."""
    x, y = zip(*points)
    p = np.interp(np.arange(x[-1] + 1), x, y)
    o, c = p[:-1], p[1:]
    t = start + 60 * np.arange(len(o), dtype=np.int64)
    return Minutes(t, o, np.maximum(o, c) + wick, np.minimum(o, c) - wick, c)


def walk(n, seed):
    r = np.random.default_rng(seed)
    p = 100 + np.cumsum(r.normal(0, 0.02, n + 1))
    o, c = p[:-1], p[1:]
    w = np.abs(r.normal(0, 0.01, (2, n)))
    t = utc(2024, 1, 1) + 60 * np.arange(n, dtype=np.int64)
    return Minutes(t, o, np.maximum(o, c) + w[0], np.minimum(o, c) - w[1], c)


class Bars(unittest.TestCase):
    def test_ny_offset(self):
        got = ny_offset([utc(2025, 3, 9, 6, 59), utc(2025, 3, 9, 7), utc(2025, 11, 2, 5, 59), utc(2025, 11, 2, 6)])
        self.assertEqual((got // 3600).tolist(), [-5, -4, -4, -5])

    def test_12h_opens_at_17_ny(self):
        m = path([(0, 1), (4000, 2)], utc(2025, 7, 1))
        f = resample(m, 43200, 17)
        i = int(np.flatnonzero(np.diff(f.idx))[0]) + 1
        self.assertEqual(time.gmtime(int(m.t[i]))[3:5], (9, 0))  # 05:00 New York (yaz)

    def test_ema(self):
        self.assertAlmostEqual(ema(np.array([1.0, 2.0]), 3)[1], 1.5)


class Structure(unittest.TestCase):
    def test_mb_needs_break(self):
        m = path([(0, 100), (60, 110), (240, 105), (400, 109.9)])
        f = resample(m, 3600)
        leg = Leg(0, m.h[0], f.idx)
        self.assertFalse([1 for i in range(1, len(m.t)) if leg.step(i, m.h[i], m.l[i])])

    def test_mb_box(self):
        m = path([(0, 100), (60, 110), (240, 105), (420, 111)])
        f = resample(m, 3600)
        leg = Leg(0, m.h[0], f.idx)
        got = [x for i in range(1, len(m.t)) if (x := leg.step(i, m.h[i], m.l[i]))]
        self.assertEqual((got[0].high, got[0].low), (110, 105))

    def scan(self, second_low):
        m = path([(0, 100), (120, 90), (240, 95), (420, 85), (660, 99), (900, second_low), (1200, 101)])
        s = Scanner(resample(m, 3600), m, 0)
        return [x for i in range(1, len(m.t)) if (x := s.step(i, m.h[i], m.l[i]))]

    def test_two_mb(self):
        got = self.scan(92)
        self.assertEqual((got[0].high, got[0].low), (99, 92))

    def test_second_low_under_first_is_rejected(self):
        self.assertFalse(self.scan(84))

    def test_10m(self):
        zig = path([(0, 110), (60, 104), (90, 106), (130, 102), (180, 108), (230, 105), (300, 111)])
        self.assertTrue(has_two_mb(resample(zig, 600), zig, 0, 299))
        # Kopan yapi: dip surekli yenileniyor, sonra kirilim yok
        flat = path([(0, 110), (300, 100)])
        self.assertFalse(has_two_mb(resample(flat, 600), flat, 0, 299))


class Engine(unittest.TestCase):
    CFG = Config(tick=0.001, warmup_12h=20, no_entry_from=0, no_entry_to=0)

    def scenario(self, tail, dip=0.5):
        """Yavas yukselis, sert mum, EMA 10-20 arasina geri cekilme, 1 saatlikte MB1 + MB2."""
        bar = 720
        n = 40 * bar
        pts = [(0, 100.0)]
        for k in range(1, 41):  # dalgali yukselis: ATR yaklasik 0.8
            pts += [(k * bar - bar // 2, 100 + 0.2 * k + 0.4), (k * bar, 100 + 0.2 * k)]
        base = pts[-1][1]
        pts += [(n + bar, base + 3.0)]
        q = n + bar
        z = base
        pts += [(q + 700, z + 3.4), (q + 1500, z + 1.45), (q + 1620, z + 1.75), (q + 1860, z + dip)]  # tepe, MB1
        pts += [(q + 2100, z + 2.30), (q + 2200, z + 1.95), (q + 2230, z + 2.05), (q + 2290, z + 1.80),
                (q + 2350, z + 2.15), (q + 2390, z + 2.00), (q + 2460, z + 2.45)]  # MB2 ve 10dk yapisi
        pts += [(q + 2460 + d, z + v) for d, v in tail]
        # 17:00 New York = 22:00 UTC (kis) acilisina hizali baslangic
        return path(pts, utc(2025, 1, 5, 22)), z

    def test_finds_setup_and_stops_out(self):
        m, z = self.scenario([(60, z_) for z_ in (1.0,)])
        t = [x for x in run(m, self.CFG).trades if x.side == "LONG"]
        self.assertEqual(len(t), 1)
        self.assertAlmostEqual(t[0].entry, z + 2.301, places=3)
        self.assertAlmostEqual(t[0].stop0, z + 1.80, places=3)
        self.assertEqual(t[0].reason, "STOP")
        self.assertAlmostEqual(t[0].r, -1.0, places=6)

    def test_no_touch_no_trade(self):
        m, _ = self.scenario([(60, 1.0)], dip=1.3)
        got = _run_long(m, self.CFG, "LONG")
        self.assertFalse(got.trades)
        self.assertEqual(got.rejects["2MB: 12s bolgeye degmedi"], 1)

    def test_break_even(self):
        m, _ = self.scenario([(60, 2.95), (200, 1.0)])
        t = [x for x in run(m, self.CFG).trades if x.side == "LONG"][0]
        self.assertEqual((t.reason, round(t.r, 6)), ("BE", 0.0))

    def test_trailing(self):
        m, z = self.scenario([(60, 3.0), (240, 2.7), (400, 3.3), (600, 1.0)])
        t = [x for x in run(m, self.CFG).trades if x.side == "LONG"][0]
        self.assertEqual(t.reason, "TRAIL")
        self.assertAlmostEqual(t.exit, z + 2.7, places=3)

    def test_only_rollover_is_blocked(self):
        c = Config()
        self.assertEqual((c.no_entry_from, c.no_entry_to), (16 * 60 + 55, 17 * 60 + 10))

    def test_short_is_mirror(self):
        m, _ = self.scenario([(60, 1.0)])
        flip = Minutes(m.t, 300 - m.o, 300 - m.l, 300 - m.h, 300 - m.c)
        a, b = run(m, self.CFG).trades, run(flip, self.CFG).trades
        self.assertTrue(a)
        self.assertEqual([(x.entry_t, x.kind, round(x.r, 6)) for x in a],
                         [(x.entry_t, x.kind, round(x.r, 6)) for x in b])
        self.assertNotEqual(a[0].side, b[0].side)

    def test_no_lookahead(self):
        """Veri kesilince o ana kadarki girisler degismemeli."""
        cfg = Config(tick=0.001, warmup_12h=20, impulse_atr=1.2)
        total = 0
        for seed in range(6):
            m = walk(150_000, seed)
            full = run(m, cfg).trades
            total += len(full)
            for n in (60_000, 90_001, 123_457):
                part = run(m.cut(n), cfg).trades
                want = [(t.entry_t, t.entry, t.stop0, t.kind) for t in full if t.entry_t <= m.t[n - 1]]
                self.assertEqual([(t.entry_t, t.entry, t.stop0, t.kind) for t in part], want)
        self.assertGreater(total, 0)

    def test_entry_rules_hold(self):
        cfg = Config(tick=0.001, warmup_12h=20, impulse_atr=1.2)
        kinds = set()
        for seed in range(6):
            m = walk(150_000, seed)
            f1 = resample(m, 3600)
            top = np.maximum.reduce([ema(f1.c, n) for n in (10, 20, 50, 100, 200)])
            for t in _run_long(m, cfg, "LONG").trades:
                kinds.add(t.kind)
                i = int(np.searchsorted(m.t, t.entry_t))
                self.assertLess(t.stop0, t.entry)
                self.assertLess(t.entry, t.top12)
                self.assertLess(top[f1.idx[i] - 1], t.entry)
                self.assertGreaterEqual(m.h[i], t.entry - 0.001)
        self.assertEqual(kinds, {"2MB", "TREND"})


if __name__ == "__main__":
    unittest.main()
