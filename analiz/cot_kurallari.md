# COT stratejisi (Bernd Skorupinski, "My trading strategy is boring"): test oncesi dondurulan kurallar (29.12.2026)

Veri: CFTC legacy COT (yalniz vadeli) 2013-2026, MT5 gunluk fiyat. 9 piyasa: EUR GBP JPY AUD CAD CHF NZD altin gumus. JPY, CAD, CHF'de parite ters cevrilir.
Sinyal: net pozisyonun son N haftadaki yeri (0-100). Ticariler >= 90: long, <= 10: short. Kucuk yatirimci tam tersi.
Denenen 5 hal: TICARI 52h, TICARI 156h, KUCUK 52h, KUCUK 156h ve
TAM YONTEM: iki grup x 26/52/104/156 hafta; sinyalin ayni piyasa ve yonde gecmiste (yalniz o gune kadar sonuclanmis, 8 hafta arali) en az 6 ornegi,
en az %60 basarisi ve arti ortalamasi varsa islem; birden fazlaysa en yuksek basarili olan.
Islem: rapor gununden 7 gun sonraki ilk gunluk acilis (rapor cuma aciklanir, tatilde gecikir). Stop 3 x ATR(14 gun), hedef 2R, en cok 40 islem gunu, tasima yok.
Piyasa basina ayni anda 1 islem. Maliyet spread + yilda %2. ABD hukumeti kapaliyken gec aciklanan raporlar (12.2018-03.2019, 10-12.2025) kullanilmaz.
Test edilmeyen: fon uyumsuzlugu, mevsim (15 yillik veri yok) ve arz-talep bolgesi (videoda kesin tarif yok).
Kontrol: gunluk hareketlerin yonu rastgele yapilinca maliyetsiz ~0 olmali.
Asama 1 (2023 oncesi): ortalama > 0 ve t > 2.5 (ceyrek gruplu hata). Asama 2 (2023+): yalniz gecen, bir kez, t > 2.

## Sonuc: gecen yok, 2023 sonrasi acilmadi
Sahte fiyat (20 tekrar, maliyetsiz): +0.029, +0.041, +0.002, +0.020, -0.032 R (hata ~0.013-0.021), yani kod en fazla ~0.04R iyimser olabilir.
```
gercek TICARI 52        345 islem net -0.121 +-0.068 t=-1.79 | maliyetsiz -0.034 | kazanan %39
    metal                71 islem net  0.015 +-0.149 t= 0.10 | maliyetsiz  0.069 | kazanan %48
    doviz               274 islem net -0.156 +-0.072 t=-2.18 | maliyetsiz -0.061 | kazanan %36
    long                175 islem net -0.199 +-0.112 t=-1.77 | maliyetsiz -0.114 | kazanan %39
    short               170 islem net -0.041 +-0.135 t=-0.31 | maliyetsiz  0.048 | kazanan %39
gercek TICARI 156       146 islem net -0.025 +-0.105 t=-0.23 | maliyetsiz  0.061 | kazanan %40
    metal                35 islem net -0.070 +-0.227 t=-0.31 | maliyetsiz -0.015 | kazanan %37
    doviz               111 islem net -0.010 +-0.104 t=-0.10 | maliyetsiz  0.085 | kazanan %41
    long                 62 islem net -0.025 +-0.133 t=-0.19 | maliyetsiz  0.056 | kazanan %42
    short                84 islem net -0.024 +-0.179 t=-0.14 | maliyetsiz  0.065 | kazanan %39
gercek KUCUK 52         356 islem net -0.171 +-0.062 t=-2.77 | maliyetsiz -0.085 | kazanan %38
    metal                72 islem net  0.075 +-0.146 t= 0.52 | maliyetsiz  0.130 | kazanan %49
    doviz               284 islem net -0.233 +-0.076 t=-3.06 | maliyetsiz -0.140 | kazanan %35
    long                171 islem net -0.208 +-0.105 t=-1.99 | maliyetsiz -0.123 | kazanan %36
    short               185 islem net -0.136 +-0.107 t=-1.28 | maliyetsiz -0.050 | kazanan %39
gercek KUCUK 156        171 islem net -0.207 +-0.101 t=-2.05 | maliyetsiz -0.126 | kazanan %36
    metal                43 islem net -0.206 +-0.195 t=-1.06 | maliyetsiz -0.160 | kazanan %37
    doviz               128 islem net -0.207 +-0.107 t=-1.94 | maliyetsiz -0.115 | kazanan %36
    long                 56 islem net -0.137 +-0.141 t=-0.97 | maliyetsiz -0.063 | kazanan %36
    short               115 islem net -0.241 +-0.122 t=-1.97 | maliyetsiz -0.157 | kazanan %37
gercek TAM              164 islem net -0.067 +-0.090 t=-0.75 | maliyetsiz  0.008 | kazanan %40
    metal                86 islem net -0.100 +-0.118 t=-0.85 | maliyetsiz -0.047 | kazanan %40
    doviz                78 islem net -0.030 +-0.131 t=-0.23 | maliyetsiz  0.069 | kazanan %41
    long                 54 islem net -0.040 +-0.137 t=-0.29 | maliyetsiz  0.029 | kazanan %44
    short               110 islem net -0.080 +-0.118 t=-0.68 | maliyetsiz -0.003 | kazanan %38
```
