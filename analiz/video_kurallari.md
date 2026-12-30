# Video stratejileri (The Moving Average, "My Top 3 Trading Strategies"): test oncesi dondurulan kurallar (29.12.2026)

24 parite. Long; short tersi. Her biri iki halde: YALIN ve BIZIM (yalnizca 12s trend yonunde: son kapanis > EMA 100 ve > EMA 20, EMA 20 > EMA 100).

- FIB (1s ve 4s): onaylanmis tepe (iki yaninda 3 mum) gecilir. Hareketin dibi = o tepeden sonraki en dip. 0.618 geri cekilmede bekleyen emir,
  stop dipte, hedef o ana kadarki tepe. Tepe uzadikca emir tasinir. Hareket basina 1 islem, dip asilirsa iptal.
- RSI (4s ve 12s, RSI 14): fiyat daha dusuk dip, RSI daha yuksek dip; ilk RSI < 30, ikincisi 30-70. Ikinci dip onaylaninca (3 mum sonra) girilir,
  stop ikinci dipte. Video hedef vermiyor: 3R, en cok 45 gun.
- TOKYO: aralik New York 19:00-03:00. 03:00'te iki uca emir, stop aralik ortasi, hedef 2R, 09:00'da hepsi kapanir.
  DAR: aralik fiyatin %0.18-0.27'si (EURUSD'de 20-30 pip). HEPSI: %0.27'ye kadar.

Maliyet: spread; FIB ve RSI icin ayrica yilda %2 tasima. Ayni dakikada stop once sayilir. Hata payi aylik gruplarla.
Asama 1 (2023 oncesi): ortalama > 0 ve t > 2. Asama 2 (2023+): yalnizca gecenler, bir kez, ayni sart. Toplam 12 deneme.

## Duzeltme (29.12.2026, 2023 sonrasi ACILMADAN)
Ilk kosuda FIB "gecti" ama kod hataliydi: 20 gun dolmayan emirden sonra zamanda geri donup aradaki islemleri aliyordu (gelecek bilgisi).
Yonu rastgele yapilmis fiyatta da kar gosterdigi icin bulundu. Duzeltme: her tepe kirilimi ayri bir hareket sayilir ve kendi emrini bekler.

## Sonuc (2023 oncesi, 24 parite): hicbiri gecmedi, 2023 sonrasi acilmadi
Net R / islem (maliyetsiz): FIB 1s yalin -0.122 (-0.004), bizim -0.113 (+0.001); FIB 4s yalin -0.097 (-0.016), bizim -0.101 (-0.023);
RSI 4s -0.160 (-0.058); RSI 12s -0.229 (-0.118); TOKYO dar yalin -0.087 (+0.043), bizim -0.131 (-0.001); TOKYO hepsi -0.138 (+0.027), bizim -0.148 (+0.020).
RSI bizim filtreyle yalnizca 6 islem verdi, olculemedi.
