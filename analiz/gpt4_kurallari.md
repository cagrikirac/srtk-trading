# ChatGPT sartnamesi, 4 strateji: kosudan once dondurulan kurallar (29.12.2026)
EURUSD GBPUSD USDJPY AUDUSD. Sinyal tamamlanan mumda, giris sonraki mumun acilisinda. Parite basina tek pozisyon. Acikken gelen sinyal atlanir (A ve D ters sinyalde doner).
- A: kapanis SMA(n) ustu long, alti short, surekli piyasada. Asil: 150. Digerleri 100 120 180 200.
- B: onceki kapanis bandin disinda, bu kapanis icinde -> donus yonune gir. TP: sinyal anindaki orta bant (sabit). SL: sinyal mumunun ucu + 0.1 ATR(20). Asil: 20, 2.0, filtresiz. Ayri deney: SMA200 yonunde. Izgara 15 20 25 30 x 1.5 2.0 2.5.
- C: kapanis onceki N mumun tepesi/dibi disinda. Ilk stop k x ATR(20), takip: en iyi uc - k x ATR, mum kapaninca guncellenir. Asil: 20, 2.0. Izgara 10 20 30 55 x 1.5 2 2.5 3.
- D: kapanis, son en dusuk kapanistan %x yukselirse long, son en yuksekten %x duserse short; surekli piyasada. Asil (sartname secmemis, ben sectim): %1.00. Digerleri .25 .5 .75 1.5 2.
Boyut: islem basina %0.5 risk; A ve D'de stop olmadigi icin 1R = 2 x ATR(20).
Ayni mumda stop ve TP: once stop. Bosluk varsa stop acilistan dolar.
Maliyet: gercek_maliyet.cost (spread + komisyon) + gidis-donus 0.3 pip kayma + aracinin gecelik marji.
Donemler (D1, 60/20/20): gelistirme < 2019-04-15, dogrulama < 2023-02-20, son sinav sonrasi. H4 verisi 2017/2019'da basliyor; ayni son sinav siniri kullanilir, oncesi tek donem.
Gecme (asil ayar, 4 parite birlikte): D1'de gelistirme net > 0 VE dogrulama net > 0 VE ikisi birlikte aylik t > 2. H4'te net > 0 ve t > 2. Yalniz gecen, son sinavi bir kez gorur.
Once sahte fiyat (mumlarin yonu rastgele cevrilir), kesme testi ve yapay trend.

## Ek kontrol (sonuclar goruldukten SONRA, kosudan once yazildi)
A D1 asil sarti gecmedi (t 1.62). Ayni kural degistirilmeden USDCAD USDCHF NZDUSD XAUUSD XAGUSD'de, yine 2023-02 oncesi. Yalniz bilgi: son sinavi ACMAZ. Ayrica en iyi 5 islem cikinca ne kaldigi ve yillar.

## Sonuc: gecen yok, 2023-02 sonrasi acilmadi (ayrinti: gpt4_sonuc.txt)
En yakini A SMA150 D1: +0.223R, t 1.62, 5/5 ayar artida; ama 5 islem kazancin ~%90'i ve yeni 5 piyasada -0.002R.
EA'lar yazilmadi (gecen strateji yok), MT5 gercek tik testi yapilmadi.
