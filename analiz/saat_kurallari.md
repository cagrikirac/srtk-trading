# EUR/USD saat etkisi (Breedon & Ranaldo, SNB WP 2011-04): kosudan once dondurulan kurallar (29.12.2026)
- SABAH: Londra 07:00'de EUR/USD sat, New York 08:00'de kapat.
- OGLEDEN SONRA: New York 08:00'de EUR/USD al, 16:00'da kapat.
Her hafta ici gun, stop yok, geceye pozisyon kalmaz, tatil ayiklanmaz. Yaz saatleri iki sehir icin ayri. Fiyat: o dakikanin acilisi.
Maliyet: gercek_maliyet.cost, bacak basina bir gidis-donus. Makalenin verisi 1999-2007; bizimki 2019-2026, yani tamami makaleden sonra: tek sinav.
Sart: iki bacak toplami yillik net > 0 ve t > 2. Yan bilgi (karar icin degil): GBPUSD ve USDCHF (CHF tarafi) ayni saatlerle, yillar, basa bas maliyet.
Not: onceki 450 kural taramasinda benzer saat kurallari vardi; bu yuzden veri tamamen el degmemis sayilmaz.

## Sonuc: gecmedi
```
EURUSD 2019-06-10 2026-12-23
  SABAH sat                1948 gun net yilda %  0.97 t= 0.65 | maliyetsiz %  3.27 t= 2.19 | kazanan gun %51 | basa bas maliyet 1.26 baz puan (varsayilan 0.89)
  OGLEDEN SONRA al         1948 gun net yilda % -1.51 t=-0.76 | maliyetsiz %  0.80 t= 0.41 | kazanan gun %48 | basa bas maliyet 0.31 baz puan (varsayilan 0.89)
  TOPLAM                   1948 gun net yilda % -0.54 t=-0.22 | maliyetsiz %  4.07 t= 1.64 | kazanan gun %49 | basa bas maliyet 0.78 baz puan (varsayilan 0.89)
    2019                    144 gun net yilda % -0.20 t=-0.03 | maliyetsiz %  4.42 t= 0.65 | kazanan gun %50 | basa bas maliyet 0.85 baz puan (varsayilan 0.89)
    2020                    259 gun net yilda %  0.45 t= 0.06 | maliyetsiz %  5.06 t= 0.71 | kazanan gun %47 | basa bas maliyet 0.97 baz puan (varsayilan 0.89)
    2021                    259 gun net yilda %  0.80 t= 0.16 | maliyetsiz %  5.42 t= 1.06 | kazanan gun %49 | basa bas maliyet 1.04 baz puan (varsayilan 0.89)
    2022                    260 gun net yilda %  4.84 t= 0.48 | maliyetsiz %  9.46 t= 0.94 | kazanan gun %50 | basa bas maliyet 1.82 baz puan (varsayilan 0.89)
    2023                    258 gun net yilda %  4.21 t= 0.56 | maliyetsiz %  8.83 t= 1.18 | kazanan gun %51 | basa bas maliyet 1.70 baz puan (varsayilan 0.89)
    2024                    259 gun net yilda % -3.46 t=-0.63 | maliyetsiz %  1.15 t= 0.21 | kazanan gun %50 | basa bas maliyet 0.22 baz puan (varsayilan 0.89)
    2025                    257 gun net yilda % -1.33 t=-0.19 | maliyetsiz %  3.29 t= 0.47 | kazanan gun %48 | basa bas maliyet 0.63 baz puan (varsayilan 0.89)
    2026                    252 gun net yilda % -9.76 t=-1.90 | maliyetsiz % -5.15 t=-1.00 | kazanan gun %44 | basa bas maliyet -0.99 baz puan (varsayilan 0.89)
  en buyuk dusus %16.4
  ornek gun 2019-10-28 ['07:00 UTC 1.10911', '12:00 UTC 1.10966', '20:00 UTC 1.11027']
  ornek gun 2023-04-20 ['06:00 UTC 1.09620', '12:00 UTC 1.09549', '20:00 UTC 1.09635']
GBPUSD 2017-02-20 2026-12-23
  SABAH sat                2543 gun net yilda %  0.34 t= 0.20 | maliyetsiz %  2.77 t= 1.69 | kazanan gun %49 | basa bas maliyet 1.06 baz puan (varsayilan 0.93)
  OGLEDEN SONRA al         2543 gun net yilda % -0.11 t=-0.06 | maliyetsiz %  2.32 t= 1.20 | kazanan gun %48 | basa bas maliyet 0.89 baz puan (varsayilan 0.93)
  TOPLAM                   2543 gun net yilda %  0.23 t= 0.09 | maliyetsiz %  5.09 t= 2.03 | kazanan gun %49 | basa bas maliyet 0.98 baz puan (varsayilan 0.93)
USDCHF 2019-06-10 2026-12-23
  SABAH sat                1948 gun net yilda % -2.03 t=-1.26 | maliyetsiz %  0.69 t= 0.43 | kazanan gun %50 | basa bas maliyet 0.27 baz puan (varsayilan 1.05)
  OGLEDEN SONRA al         1948 gun net yilda % -0.89 t=-0.43 | maliyetsiz %  1.83 t= 0.89 | kazanan gun %49 | basa bas maliyet 0.70 baz puan (varsayilan 1.05)
  TOPLAM                   1948 gun net yilda % -2.92 t=-1.15 | maliyetsiz %  2.52 t= 0.99 | kazanan gun %50 | basa bas maliyet 0.48 baz puan (varsayilan 1.05)
```
