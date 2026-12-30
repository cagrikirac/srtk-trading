# Gunluk EMA trend stratejisi: test oncesi dondurulan kurallar (27.12.2026)

Short, long'un tersi. Butun sinyaller bir onceki gunun bilgisiyle hesaplanir.
- Yon: EMA 50 > EMA 200 ise sadece long, altindaysa sadece short.
- Geri cekilme: once en az bir gun fiyatin tamami EMA 20'nin ustunde olur, sonra bir gunun fitili EMA 20'ye deger (fitil yeter).
- Giris: degmeden sonraki gunlerde, yon bozulmadan fiyat bir onceki gunun tepesini gecince. Bosluklu acilista acilis fiyati.
- Ilk stop: giris - 3 x ATR(14). Bu mesafe 1R. Giris gunu stopa da degerse zarar sayilir.
- Takip eden stop: her kapanista max(eski stop, girisden beri en yuksek kapanis - 3 x ATR). Ertesi gunden itibaren gun icinde calisir.
- Kar hedefi yok. Piyasa basina tek islem. Yeni islem icin yeni geri cekilme gerekir.
- Risk %0,5 (yalnizca portfoy hesabinda).

ASIL SINAV (ETF, hic bakilmadi, likiditeye gore secildi):
 hisse SPY QQQ IWM EFA EEM EWJ EWG EWU EWZ FXI | tahvil TLT IEF LQD TIP | emtia USO UNG DBA DBB | emlak VNQ
Yalnizca bilgi: GLD SLV ve MT5'teki 19 doviz/metal (gecmisleri daha once kullanildi).

Veri: Yahoo gunluk, temettu ve bolunme duzeltmeli, 2000'den itibaren.
Maliyet: ETF gidis-donus %0,10; long yillik hazine bonosu faizi + %1, short yillik %1 oder.
Doviz/metal: trend_test.py'deki spread + yilda %3.

Gecme sarti (hepsi): maliyet sonrasi islem ortalamasi > 0 ve hata payinin 2 katindan buyuk
(hata payi, ayni ceyrekte acilan islemler bir grup sayilarak hesaplanir); 2016 oncesi ve sonrasi ayri ayri arti.
Ayri soru, geri cekilme ise yariyor mu: ayni cikisla
 (H) yon varken beklemeden ertesi acilista girmek ve (R) ayni piyasa ve yonde rastgele bir gun girmek ile karsilastirilir.
Test bir kez calisir; sonuc kotuyse sayilar degistirilmez.
