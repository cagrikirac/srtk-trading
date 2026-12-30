# Reddit "day trading strategies that actually work": kosudan once dondurulan kurallar (29.12.2026)
24 doviz+metal, M1, 2023 oncesi. Maliyet: gercek_maliyet.cost. Risk <= 3 x maliyet olan islem atlanir. 16:45-18:15 NY giris yok. Long yazildi, short aynasi. Giris sinyal mumundan SONRAKI dakikanin acilisi. Hedef 2R (ASIL), yan 1R ve 3R.
- EMA100: son kapanan 1 saatlik kapanis EMA100 ustunde. Giris BENIM EKLEMEM (yazida yok): 5 dk kapanis EMA20 altina iner, sonra ustunde kapanir. Stop altta kalinan surenin dibi. En cok 1 gun.
- PARABOL (short yazilisi): en az 5 yesil 1 dk mum, toplam yukselis >= son 60 dk ortalama mum boyunun 5 kati; hemen sonraki mum kirmizi ve govdesi oncekini yutar. Stop tepe. En cok 6 saat.
- RSI: 2 dk mumda RSI14 <= 10; sonraki ilk yesil 2 dk mum. Stop aradaki dip. En cok 6 saat. Yan: esik 15.
- COKUS (yorumdan): 2 saatlik tepeden dusus >= onceki 20 gunun 2 saatlik aralik medyaninin 4 kati (yan 3, 5); ilk yesil 5 dk mumda gir; hedef dususun yarisi geri; stop ayni uzaklik (BENIM EKLEMEM); en cok 1 gun; ayni yonde 1 gunde bir.
- FOMC: 14:00 NY sonrasi ilk 30 dk hareketinin tersine 14:30'da gir, 16:00'da cik. 1R = o hareket. FAIZ karari ve TUTANAK (karardan 21 gun sonra) ayri. Tarihler elle yazildi, 14:00'teki oynaklikla kontrol edilir.
Gecme (6 asil ayar): net > 0 VE aylik kumeli t > 2. Yalniz gecen 2023+ verisini bir kez gorur. 6 denemede birinin sansla gecme ihtimali ~%13, bu yuzden gecis tek basina kanit degil. Once sahte fiyat ve ileri bakma kontrolu.
Zaten denenenler: ORB, ilk saat yonu, onceki gun tepe/dip avi, kirilim-geri test. Verimiz olmadigi icin denenmeyenler: VWAP/hacim, premarket, emir defteri, dark pool, opsiyon, bilanco, birlesme, hisse bosluklari.

## Sonuc: gecen yok, 2023+ acilmadi (ayrinti: reddit_sonuc.txt)
Ileri bakma kontrolu 0 fark. FAIZ tarihleri 14:00 oynakligiyla dogrulandi (27/27 gun); birkac TUTANAK gunu kaymis olabilir.
Net: EMA100 -0.236R, PARABOL -0.210R, RSI -0.178R, COKUS -0.100R, FOMC FAIZ +0.058R (t 0.26), TUTANAK +0.169R (t 1.60). FOMC'de islem sayisi 24 parite ile sisik, bagimsiz olay yalnizca ~30-40 gun; haber anindaki spread de daha genis, yani gercek net daha dusuk.
