# HalfTrend + Laguerre RSI (TradeProof, "Testing a 91% Win Rate Trading Strategy"): test oncesi dondurulan kurallar (29.12.2026)

Long; short tersi. 24 parite (videoda GBPJPY).
1. 1s: HalfTrend (genlik 5) yukari ve kapanis cizginin ustunde. Laguerre RSI 20'yi yukari keser (kapanan mumda).
2. 5dk: hareket = RSI'nin 20 altinda kaldigi bolumun en dibinden o ana kadarki tepeye. Hareket en az 1 ATR (1s, 14).
   Sinyalden sonraki 24 saatte 5dk mumu 0.5 geri cekilmeye deger ve ustunde kapatirsa sonraki dakika girilir. Dip asilirsa iptal. Sinyal basina 1 islem.
3. Stop dipte. Hedef Fibonacci uzantisi.
Videoda soylenmeyen, benim sectigim: Laguerre gamma 0.5 / 0.8 ve hedef 1.272 / 1.618 (4 hal), 0.5 seviyesi, 24 saat, 1 ATR sarti.
Maliyet: spread + yilda %2 tasima. En cok 45 gun.
Kontrol: yonu rastgele yapilmis fiyatta maliyetsiz sonuc ~0 olmali.
Asama 1 (2023 oncesi, 24 parite): ortalama > 0 ve t > 2.5 (4 hal denendigi icin). Asama 2 (2023+): yalnizca gecen, bir kez.
Videonun iddiasi: 100 islemde %44 kazanma, ortalama 2.88R, +%102 (2022-2023, GBPJPY).

## Sonuc: gecen yok, 2023 sonrasi acilmadi
```
sahte gamma 0.5 hedef 1.272 24 parite    10405 islem net -0.105 +-0.014 t=-7.68 | maliyetsiz -0.005 | kazanan %44 | hedef ort 1.28R
sahte gamma 0.5 hedef 1.618 24 parite    10420 islem net -0.097 +-0.016 t=-6.05 | maliyetsiz  0.007 | kazanan %35 | hedef ort 1.90R
sahte gamma 0.8 hedef 1.272 24 parite     5287 islem net -0.070 +-0.019 t=-3.75 | maliyetsiz  0.000 | kazanan %43 | hedef ort 1.36R
sahte gamma 0.8 hedef 1.618 24 parite     5290 islem net -0.086 +-0.022 t=-3.93 | maliyetsiz -0.010 | kazanan %33 | hedef ort 2.00R
gercek gamma 0.5 hedef 1.272 24 parite    11735 islem net -0.129 +-0.012 t=-10.34 | maliyetsiz -0.015 | kazanan %44 | hedef ort 1.26R
gercek gamma 0.5 hedef 1.272 GBPJPY         711 islem net -0.098 +-0.045 t=-2.19 | maliyetsiz  0.002 | kazanan %45 | hedef ort 1.26R
gercek gamma 0.5 hedef 1.272 GBPJPY 2022    112 islem net -0.011 +-0.116 t=-0.10 | maliyetsiz  0.067 | kazanan %48 | hedef ort 1.25R
gercek gamma 0.5 hedef 1.618 24 parite    11747 islem net -0.140 +-0.016 t=-8.97 | maliyetsiz -0.021 | kazanan %35 | hedef ort 1.87R
gercek gamma 0.5 hedef 1.618 GBPJPY         712 islem net -0.056 +-0.053 t=-1.05 | maliyetsiz  0.047 | kazanan %37 | hedef ort 1.87R
gercek gamma 0.5 hedef 1.618 GBPJPY 2022    112 islem net -0.059 +-0.116 t=-0.51 | maliyetsiz  0.025 | kazanan %37 | hedef ort 1.87R
gercek gamma 0.8 hedef 1.272 24 parite     4331 islem net -0.018 +-0.018 t=-0.99 | maliyetsiz  0.064 | kazanan %46 | hedef ort 1.34R
gercek gamma 0.8 hedef 1.272 GBPJPY         264 islem net  0.063 +-0.068 t= 0.92 | maliyetsiz  0.130 | kazanan %48 | hedef ort 1.39R
gercek gamma 0.8 hedef 1.272 GBPJPY 2022     44 islem net -0.030 +-0.130 t=-0.23 | maliyetsiz  0.022 | kazanan %43 | hedef ort 1.38R
gercek gamma 0.8 hedef 1.618 24 parite     4336 islem net -0.015 +-0.024 t=-0.64 | maliyetsiz  0.075 | kazanan %37 | hedef ort 1.97R
gercek gamma 0.8 hedef 1.618 GBPJPY         264 islem net  0.081 +-0.088 t= 0.92 | maliyetsiz  0.154 | kazanan %38 | hedef ort 2.04R
gercek gamma 0.8 hedef 1.618 GBPJPY 2022     44 islem net -0.039 +-0.186 t=-0.21 | maliyetsiz  0.022 | kazanan %34 | hedef ort 2.02R
```
