# ChatGPT'nin ikinci listesi, 3 strateji: kosudan once dondurulan kurallar (29.12.2026)
24 doviz+metal, M1 veri, 2023 oncesi. Endeks (US100/US500) dakikalik verisi yok, orada denenmedi. Maliyet: gercek_maliyet.cost. Risk < 3 x maliyet olan islem atlanir.
- ORB: Londra 08:00 (cikis 16:00 Londra) ve New York 09:30 (cikis 16:00 NY). Ilk X dakikanin tepesi/dibi; 5 dk kapanis disarida -> sonraki dakika gir. SL karsi uc. Gunde ilk islem, kapanistan 2 saat once giris biter. ASIL: 30 dk, 1 kapanis, 2R. Izgara: 5/15/30/60 dk, 1/2 kapanis, 1/1.5/2/3R. ATR'li stop denenmedi.
- SR (long; short aynasi), 15 dk mumlar: fiyat seviyenin ustundeyken altina sarkar, en gec 4 mum icinde ustune kapatir; SONRAKI mum o mumun tepesini gecerse tepeden gir. SL sarkmanin dibi. Cikis 2R (ASIL), 1R, 3R ya da 17:00 NY. Seviye basina gunde bir. Seviyeler: onceki gun dibi (ASIL), onceki hafta dibi, gunluk pivot, son onayli 1 saatlik dip, yuvarlak sayi; KONTROL: onceki gun dibinden gunluk araligin +-0.15-0.5 kati rastgele kaydirilmis seviye.
- IM: seansin ilk 30 dk getirisinin yonunde son 30 dk'da islem. Londra 08:00-08:30 -> 15:30-16:00; NY 09:30-10:00 -> 15:30-16:00. 1R = son 20 gunun son-30-dk mutlak hareket ortalamasi. Yan deney: yalniz ilk 30 dk hareketi son 60 gunun medyanindan buyukse.
Gecme (asil ayarlar; 24 piyasa birlikte ya da yalniz XAUUSD): net > 0 VE aylik kumeli t > 2. Yalniz gecen 2023+ verisini bir kez gorur. Once sahte fiyat.
Denenmeyenler: genetik kural arama ve gosterge oylamasi (450 kurallik taramamizin benzeri), volatilite filtresi (tek basina strateji degil).

## Sonuc: gecen yok, 2023+ acilmadi (ayrinti: gpt3_sonuc.txt)
Not: SR sahte fiyatta yaklasik +0.01R iyimser cikti (lehte sapma), sonucu degistirmiyor.
Maliyetsiz tek belirgin iz: Londra ORB +0.037R (32/32 ayar brut artida), ama maliyet ~0.09R. Onceki gun dibi (+0.005R) rastgele seviyeden (-0.026R) az iyi, maliyet ~0.14R.
