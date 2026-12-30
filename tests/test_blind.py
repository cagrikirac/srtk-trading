import json
import unittest

import numpy as np

from srtk.bars import Minutes
from srtk.blind import DATA, ROOT, parse, simulate
from srtk.mt5_data import load


def path(*prices, step=30):
    p = np.concatenate([np.linspace(a, b, step, endpoint=False) for a, b in zip(prices, prices[1:])])
    t = 1700006400 + 60 * np.arange(len(p))
    return Minutes(t, p, p + .001, p - .001, p)


class Blind(unittest.TestCase):
    def test_target_stop_and_half(self):
        m = path(100, 100, 104, 98)
        self.assertAlmostEqual(simulate(m, 5, "LONG", 0, 99, target=103), 3, 2)
        self.assertAlmostEqual(simulate(m, 5, "SHORT", 0, 101, target=90), -1, delta=.14)  # fiyat stopu atlarsa daha kotu dolar
        self.assertAlmostEqual(simulate(m, 5, "LONG", 0, 99, half=102, target=110), 1, 2)  # yarisi +2R, kalani basa bas

    def test_pending_order(self):
        m = path(100, 100, 104, 98)
        self.assertIsNone(simulate(m, 5, "LONG", 0, 80, entry=90, target=110))
        self.assertAlmostEqual(simulate(m, 5, "SHORT", 0, 105, entry=103, target=99), 2, 2)

    def test_parse(self):
        a = parse("1) LONG | giriş ŞİMDİ | stop 99.120 | yarı YOK | hedef MB | not: stop 5 olsun\n2) GİRMEM\n3) SHORT | giriş 100.200 | stop 101.000 | yarı 99.000 | hedef 97.500\n4) CEVAP YOK")
        self.assertEqual(a[1], {"side": "LONG", "entry": None, "stop": 99.12, "half": None, "target": None})
        self.assertEqual((a[2]["side"], a[3]["entry"], a[3]["target"], len(a)), ("GİRMEM", 100.2, 97.5, 3))

    @unittest.skipUnless((ROOT / "kapali_test.html").exists() and (DATA / "kapali_key.json").exists(), "sayfa yok")
    def test_page_shows_no_future(self):
        html = (ROOT / "kapali_test.html").read_text(encoding="utf8")
        page = json.loads(html.split("const D=")[1].split(";\n")[0])
        keys = json.loads((DATA / "kapali_key.json").read_text(encoding="utf8"))
        self.assertEqual(len(page), len(keys))
        for v, k in list(zip(page, keys))[:6]:
            m = load(k["sym"], "M1")
            i = int(m.t.searchsorted(k["t"]))
            for f, size in (("h12", 720), ("h1", 60), ("m10", 10)):
                o, h, l, c = v[f]["b"][-1]
                self.assertEqual(c, 100)
                past = slice(max(i - size, 0), i + 1)
                self.assertLessEqual(h, m.h[past].max() * k["scale"] + .001)
                self.assertGreaterEqual(l, m.l[past].min() * k["scale"] - .001)
                self.assertLessEqual(max(v[f]["t"]), 0)


if __name__ == "__main__":
    unittest.main()
