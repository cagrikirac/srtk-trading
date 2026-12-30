# Market maker fikri: test oncesi dondurulan kurallar (27.12.2026)

Varsayim: buyuk oyuncu sert hareketle pozisyon alir, fiyat onun ortalama maliyetine donunce savunur. (Long; short tersi.)

- Trend: 12s kapanis > EMA 100 ve EMA 20 > EMA 100.
- Sert hareket: yukselen 12s mum, boyu >= 1.5 x ATR, fitil EMA 10 ve 20 ustunde. Yeni sert mum yeni baslangictir.
- Maliyet: sert mumun basindan beri 1 saatlik (tepe+dip+kapanis)/3 ortalamasi. Gercek hacim yok, zaman ortalamasi kullanilir.
- 1 saatlik kapanis sert mumun dibinin altina inerse kurulum biter.
- A (savunma): geri cekilmede son 3 mumdan biri maliyete deger, yukselen 1s mum maliyetin ustunde kapanir.
- B (stop avi): onceki 1s dip (iki yaninda 3 mum) gecilir, en cok 3 mum icinde fiyat o dibin ustunde kapanir.
- C: B olur ve avin dibi maliyetin altindadir.
- Giris 1s kapanista, stop geri cekilmenin dibi (en az 0.15 x ATR12). Kurulum basina 1 islem. 17:00-18:00 New York giris yok.
- Hedef: 2R ve 3R (ayri ayri). Toplam 6 deneme. Sure siniri 45 gun.

Asama 1 (2023 oncesi): ortalama > 0 VE rastgele girisle fark hata payinin 2 katindan buyuk olan gecer.
Asama 2 (2023 ve sonrasi): yalnizca gecenler, bir kez, ayni sart.
