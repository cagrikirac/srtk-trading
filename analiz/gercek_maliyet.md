# Maliyet duzeltmesi (29.12.2026)
Eski varsayim demodaki spread'in 2-11 kati, tasima gideri yilda %2 idi. Yeni:
- spread = MT5'teki son 7000 dakikanin medyani ile %90'liginin ortalamasi
- komisyon = islem tutarinin %0.007'si (gidis-donus, tipik 100 binde 7 dolar; varsayim)
- tasima = aracinin payi: -(swap long + swap short) / 2, bugunku degerlerden. Faiz farkinin kendisi dahil degil.
Kurallar aynen. Video, HalfTrend, COT yalniz 2023 oncesi; bot ve Samuray v2 daha once gorulen butun yillar.
Bu bir yeni sinav degil: ayni veri, yalniz maliyet degisti. Gecen olursa 2023+ bir kez acilir (video, HalfTrend, COT).

## Sonuc
Pozitif kontrol (pozitif_kontrol.py): eklenen 0 / 0.1 / 0.2 / 0.4R itme -> olculen -0.010 / +0.078 / +0.166 / +0.345R (+-0.019). Makine gercek kari yakaliyor.
Net R (maliyetsiz): COT -0.064 (-0.034), +0.029 (+0.061), -0.117 (-0.085), -0.156 (-0.126), TAM -0.027 (+0.008);
FIB 1s -0.096/-0.087, 4s -0.067/-0.070 (~0); RSI -0.112/-0.175; TOKYO -0.063..-0.111 (~+0.02);
HalfTrend gamma 0.5 -0.101/-0.110, gamma 0.8 +0.005/+0.014 +-0.02 (+0.063/+0.074); BOT 24 parite 1701 islem -0.120 +-0.038 (-0.062).
SAMURAY v2: 24 parite +0.132 +-0.077 ama 14 paritede kurallar o veriden secildi; 10 sinav paritesi 407 islem -0.017 +-0.104 (+0.049). v1 sinav -0.157.
Hicbiri gecme sartini saglamadi; 2023+ acilmadi.
