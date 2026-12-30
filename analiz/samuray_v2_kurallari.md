# Samuray v2: sinav paritelerine bakmadan dondurulan surum (27.12.2026)

v1 + uc filtre (14 eski paritedeki 2455 islemden cikti):
1. Gec kalma: 12s EMA 10 - EMA 20 farki <= 0.85 ATR ve EMA 20 - EMA 100 farki <= 2.5 ATR.
2. Uyuyan piyasaya girme: 12s ATR, kendi 100 mumluk ortalamasinin en az 0.95 kati.
3. Dar stopa girme: spread, stop mesafesinin en cok %4'u.
Hedef 3R, en uzun 45 gun. Maliyet: spread + yilda %2 tasima gideri.

Sinav (bu stratejiyle hic bakilmadi): GBPAUD GBPCAD EURAUD EURCAD CADJPY NZDJPY CHFJPY AUDNZD AUDCAD GBPCHF. Bir kez.
Spread varsayimi: GBPAUD 0.00025, GBPCAD 0.00025, EURAUD 0.0002, EURCAD 0.0002, CADJPY 0.018, NZDJPY 0.02, CHFJPY 0.022,
AUDNZD 0.0002, AUDCAD 0.00018, GBPCHF 0.0002.
Gecme: ortalama > 0 ve t > 2; ayni trendde rastgele giristen fark > 0 ve t > 2.
