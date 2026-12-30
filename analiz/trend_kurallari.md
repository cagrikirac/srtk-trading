# Basit trend sistemi: test oncesi dondurulan kurallar (27.12.2026)

- Grafik: 12 saatlik. Short, long'un tersi.
- Giris: kapanis EMA 100'un ustunde ve son 40 mumun en yuksek kapanisi. Sonraki mumun acilisinda girilir.
- Ilk stop: giris - 3 x ATR(14). Risk = 1R.
- Cikis: kapanis, girisden sonraki en yuksek kapanis - 3 x ATR altina inerse sonraki acilista. Ilk stop mum icinde calisir.
- Kar hedefi yok. Piyasa basina ayni anda tek islem.
- Maliyet: spread + pozisyon buyuklugunun yilda %3'u (long ve short icin ayni, temkinli varsayim).

Hic bakilmamis piyasalar (asil sinav): XPTUSD XPDUSD EURJPY GBPJPY AUDJPY NZDUSD EURGBP EURCHF USDMXN USDNOK USDSEK
Daha once bakilanlar (yalnizca bilgi): XAUUSD XAGUSD GBPUSD EURUSD USDJPY AUDUSD USDCAD USDCHF
USDTRY bilerek yok (swap cok yuksek). Endeks ve petrol: MT5 demosu gecmis vermedi.

Gecme sarti: bakilmamis piyasalarda islem basina ortalama > 0 ve hata payinin 2 katindan buyuk;
hem 2021 oncesinde hem sonrasinda arti.

Spread varsayimlari (sonuctan once): XPT 2.5, XPD 5, XAU 0.3, XAG 0.02, EURJPY 0.015, GBPJPY 0.025, AUDJPY 0.018,
NZDUSD 0.00015, EURGBP 0.00012, EURCHF 0.00018, USDMXN/USDNOK/USDSEK 0.005, USDJPY 0.01, diger dolar pariteleri 0.0001.
