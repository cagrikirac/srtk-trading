"""MB (long) = bir tepe, ardindan dip, sonra o tepenin fitille gecilmesi.

Leg     : bir baslangictan sonraki en yuksek tepeyi izler; tepe gecilince MB verir.
Scanner : once herhangi bir MB1 bulur, sonra onun dibini kirmadan gelen MB2'yi arar.
Her sey dakika dakika ilerler, gelecekteki veriye bakilmaz.
"""
from dataclasses import dataclass


@dataclass
class MB:
    high: float
    low: float
    top_i: int    # tepenin yapildigi dakika
    break_i: int  # tepenin gecildigi dakika


class Leg:
    def __init__(self, i, high, idx):
        self.idx = idx
        self._new_top(i, high)

    def _new_top(self, i, high):
        self.top, self.top_i = high, i
        self.low = float("inf")

    def step(self, i, hi, lo):
        self.low = min(self.low, lo)
        if hi <= self.top:
            return None
        mb = None
        # Tepe mumundan sonra en az bir mum, tepeyi gecmeden kapanmis olmali.
        if self.idx[i] > self.idx[self.top_i] + 1:
            mb = MB(self.top, self.low, self.top_i, i)
        self._new_top(i, hi)
        return mb


class Pair:
    """Tamamlanmis bir MB1 ve ondan sonra beklenen MB2."""

    def __init__(self, mb1, i, hi, idx):
        self.mb1, self.leg, self.done = mb1, Leg(i, hi, idx), False


class Scanner:
    def __init__(self, frame, minutes, start_i, body_rule=False, single=False, mb1_at_low=False):
        self.f, self.m = frame, minutes
        self.idx = frame.idx
        self.start_i = start_i
        self.start_bar = int(frame.idx[start_i])
        self.bar = self.start_bar
        self.pivots = []  # [tepe, dip, tepe_dakikasi], yuksekten alcaga
        self.pairs = []
        self.body_rule = body_rule
        # single (1 saatlik): MB1'den hemen sonraki MB2 izlenir, icteki kucuk MB'ler yeni MB1 sayilmaz.
        # mb1_at_low: MB1 geri cekilmenin en dip noktasini icermeli.
        self.mb1_at_low = mb1_at_low
        self.single = single
        self.last_mb1 = None  # son bulunan MB2'nin MB1'i (grafikte gostermek icin)
        self.box_low, self.box_low_i = float("inf"), start_i
        self.last_bear = None
        self.used_bear = None

    def _close_bar(self, i):
        """i dakikasinda yeni mum acildi: kapanan mum onceki mumu tepe yapti mi?"""
        q = int(self.idx[i]) - 1
        self.bar = q + 1
        p = q - 1
        f = self.f
        if f.c[q] < f.o[q] and q > self.start_bar:
            self.last_bear = q
        if p > self.start_bar and f.h[p] > f.h[q] and f.h[p] >= f.h[p - 1]:
            a, b = self.idx.searchsorted([p, p + 1])
            top_i = int(a + self.m.h[a:b].argmax())
            high = float(f.h[p])
            while self.pivots and self.pivots[-1][0] <= high:
                self.pivots.pop()
            low = float(self.m.l[top_i + 1:i].min())
            self.pivots.append([high, low, top_i])

    def _body_break(self, i, hi):
        """Ikinci MB turu: son dusus mumundan 2 onceki mumun govdesinin ustu gecilir."""
        k = self.last_bear
        if k is None or k == self.used_bear or k - 2 < self.start_bar:
            return None
        ref = k - 2
        level = max(self.f.o[ref], self.f.c[ref])
        if hi <= level or self.idx[self.box_low_i] < ref:
            return None
        self.used_bear = k
        return MB(float(level), self.box_low, int(self.idx.searchsorted(ref)), i)

    def step(self, i, hi, lo):
        """MB2 tamamlandiysa onu dondurur."""
        if self.idx[i] != self.bar:
            self._close_bar(i)
        if lo < self.box_low:
            self.box_low, self.box_low_i = lo, i
        # MB1 dibi gecilirse o MB1 gecersizdir.
        self.pairs = [p for p in self.pairs if lo >= p.mb1.low]
        found = None
        for p in self.pairs:
            mb = p.leg.step(i, hi, lo)
            if mb and mb.low > p.mb1.low:
                p.done = True
                self.last_mb1 = p.mb1
                if self.single:
                    p.mb1 = mb  # tamamlanan MB2, siradaki MB icin MB1 olur
                if found is None or mb.high > found.high:
                    found = mb
        new = None
        for pv in self.pivots:
            pv[1] = min(pv[1], lo)
        while self.pivots and hi > self.pivots[-1][0]:
            high, low, top_i = self.pivots.pop()
            new = MB(high, low, top_i, i)
            if not self.single:
                self.pairs.append(Pair(new, i, hi, self.idx))
        if self.single and new and not self.pairs and (
                not self.mb1_at_low or new.low <= self.box_low):
            self.pairs.append(Pair(new, i, hi, self.idx))
        if self.body_rule and new is None:
            new = self._body_break(i, hi)
            if new:
                self.pairs.append(Pair(new, i, hi, self.idx))
        return found


def has_two_mb(frame10, m, top_i, end_i):
    """1 saatlik kutunun icinde (tepeden kirilima kadar) 10 dakikalikta 2 MB var mi?"""
    s = Scanner(frame10, m, top_i, body_rule=True)
    hs, ls = m.h[top_i + 1:end_i + 1].tolist(), m.l[top_i + 1:end_i + 1].tolist()
    for n, (hi, lo) in enumerate(zip(hs, ls)):
        s.step(top_i + 1 + n, hi, lo)
    return any(p.done for p in s.pairs)
