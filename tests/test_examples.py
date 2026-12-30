"""Trader'in isaretledigi gercek ornekler (data/ klasorundeki MT5 verisiyle)."""
import unittest

import numpy as np

from srtk.engine import Config, run
from srtk.mt5_data import DATA, load, server_to_utc
from tests.test_engine import utc


class ServerTime(unittest.TestCase):
    def test_eu_summer_time(self):
        t = [utc(2025, 3, 17, 12), utc(2025, 3, 31, 12), utc(2025, 10, 27, 12)]
        self.assertEqual(((np.array(t) - server_to_utc(t)) // 3600).tolist(), [2, 3, 2])


@unittest.skipUnless((DATA / "GBPUSD_M10.npz").exists(), "GBPUSD verisi yok")
class Gbpusd(unittest.TestCase):
    def test_19_august_2026(self):
        t = [x for x in run(load("GBPUSD", "M10"), Config()).trades
             if utc(2026, 8, 18) <= x.entry_t < utc(2026, 8, 20)]
        self.assertEqual([(x.side, x.kind) for x in t], [("LONG", "2MB")])
        self.assertAlmostEqual(t[0].entry, 1.35511, delta=0.0001)
        self.assertAlmostEqual(t[0].stop0, 1.35238, delta=0.0001)


@unittest.skipUnless((DATA / "GBPUSD_M1.npz").exists(), "GBPUSD M1 verisi yok")
class Review1(unittest.TestCase):
    """1. inceleme: 'MB'yi direkt tepeden almasi lazim' (17) ve 'erken islem' (18)."""

    @classmethod
    def setUpClass(cls):
        cls.trades = run(load("GBPUSD", "M1"), Config()).trades

    def near(self, a, b):
        return [t for t in self.trades if a <= t.entry_t < b]

    def test_mb_starts_at_touched_top(self):
        t = self.near(utc(2022, 12, 8), utc(2022, 12, 9))  # kirilimdan 16 mum sonra
        self.assertEqual([(x.kind, round(x.entry, 5)) for x in t], [("TREND", 1.22345)])

    def test_waits_for_line_break(self):
        self.assertFalse(self.near(utc(2019, 1, 31), utc(2019, 2, 1)))


if __name__ == "__main__":
    unittest.main()
