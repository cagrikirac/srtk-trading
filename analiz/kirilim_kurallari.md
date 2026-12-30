# Kirilim ve geri test (Jdub Trades, "The Best Day Trading Strategy To Use In 2027"): test oncesi dondurulan kurallar (29.12.2026)
Videoda ABD hisseleri; burada 24 doviz/metal (uyarlama). Saatler New York. Long; short tersi.
Seviyeler: ACILIS = 09:30-09:35 tepesi; ONCEKI GUN = onceki 09:30-16:00 tepesi; ON SEANS = 04:00-09:30 tepesi.
1. 09:35'ten sonra 5dk mumu seviyenin ustunde kapanir (bir onceki kapanis seviyenin ustunde degilken).
2. Sonra fiyat seviyeye geri deger ve bir 1dk mumu ustunde kapanir: sonraki dakikanin acilisinda girilir. Once bir 5dk mumu altta kapanirsa o kirilim iptal, yenisi beklenir.
3. Stop geri testin dibinde, hedef 2R, 16:00'da kapanir. Son giris 15:00. Seviye ve yon basina gunde 1 islem. Stop mesafesi maliyetin 3 katindan azsa girilmez.
Maliyet: gercek_maliyet.cost. Kontrol: sahte fiyatta maliyetsiz ~0.
Asama 1 (2023 oncesi): 3 kurulum ayri; net > 0 ve t > 2.4. Asama 2 (2023+): yalniz gecen, bir kez, t > 2. Donus (reversal) kurulumu kesin tarif edilmedigi icin yok.

## Sonuc: gecen yok, 2023+ acilmadi
Sahte (maliyetsiz): -0.010, +0.028, +0.017. Gercek net (maliyetsiz), 24 piyasa: ACILIS -0.266 (-0.036) 7340 islem, ONCEKI GUN -0.272 (-0.045) 2152, ON SEANS -0.287 (-0.059) 3646.

## Kutu hali (ayni kanal, "The 1D Pattern"; kosudan once yazildi)
Yalniz ONCEKI GUN. Kutu = tepeyi yapan 15dk mumunun govde ustu ile fitil ucu arasi. 5dk kapanis kutunun ustunde; geri test kutuya deger, 1dk mumu tepenin ustunde kapanir; stop kutunun ve geri test dibinin altinda; hedef 2R. Gerisi ayni. Sart: 2023 oncesi net > 0 ve t > 2.4.
sahte 24 piyasa     7354 islem net -0.175 +-0.016 t=-10.61 maliyetsiz 0.017 kazanan %36
sahte altin gumus    542 islem net -0.224 +-0.053 t=-4.22 maliyetsiz -0.035 kazanan %34
gercek 24 piyasa     8021 islem net -0.192 +-0.015 t=-12.59 maliyetsiz -0.005 kazanan %36
gercek altin gumus    577 islem net -0.137 +-0.058 t=-2.33 maliyetsiz 0.049 kazanan %38
