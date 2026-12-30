# Faiz farki (carry): test oncesi dondurulan kurallar (29.12.2026)
Veri: BIS merkez bankasi faizleri (gunluk), MT5 gunluk fiyat 2007-10'dan beri. 8 para: USD EUR GBP JPY AUD CAD CHF NZD.
Her ayin ilk islem gunu, 2 gun onceki faize gore sirala; o gunun kapanisinda gecilir, sonraki ay baskasina kadar tutulur. Kaldirac yok.
A) STANDART: en yuksek faizli 3 parayi al, en dusuk 3'unu sat (her biri 1/3).
B) TRENDLI: A'daki bacak yalnizca paranin son 12 aylik fiyat hareketi (8 paranin ortalamasina gore) ayni yondeyse acilir; degilse bos kalir.
Kazanc = fiyat degisimi + faiz farki/365 x gun - aracinin payi. Araci payi ve spread+komisyon: gercek_maliyet.cost (USD paritesi uzerinden; USD bacagi ucretsiz).
Kontroller: (1) yonu rastgele fiyatta fiyat kismi ~0; (2) faiz kismi ayri raporlanir; (3) rastgele 3 al 3 sat ile karsilastirma.
Asama 1 (2008-2022): yillik net > 0 ve t > 2.24 (2 hal). Asama 2 (2023+): yalniz gecen, bir kez, net > 0 (4 yil t icin cok kisa).

Duzeltme (2023+ acilmadan): ilk kosuda A da 12 ay bekliyordu ve 2008 cokusunun basini atliyordu; A artik 2008 basindan islem yapar. B trend icin 12 ay veri ister, Ekim 2008'de baslar.

## Sonuc: gecen yok, 2023+ acilmadi
AUDJPY ayri veriyle dogrulandi (2008: -0.442 / -0.444; 2010-14 ve 2015-22 ayni).
```
2007-09-28 2026-12-28 4997 gun
A                        yillik net %-0.94 t=-0.40 | fiyat %-1.79 faiz % 2.10 maliyet %-1.24 | oynaklik %10.1 en buyuk dusus %37.9
   2008-2009             yillik net %-5.92 t=-0.51 | fiyat %-7.99 faiz % 3.52 maliyet %-1.44 | oynaklik %18.3 en buyuk dusus %37.9
   2010-2014             yillik net % 0.56 t= 0.14 | fiyat %-0.37 faiz % 2.33 maliyet %-1.40 | oynaklik %9.2 en buyuk dusus %14.1
   2015-2019             yillik net %-2.28 t=-0.70 | fiyat %-2.97 faiz % 1.93 maliyet %-1.24 | oynaklik %7.8 en buyuk dusus %16.9
   2020-2022             yillik net % 2.13 t= 0.65 | fiyat % 1.95 faiz % 1.06 maliyet %-0.88 | oynaklik %6.9 en buyuk dusus %8.5
   ortalama yon: {'USD': -0.09, 'EUR': -0.41, 'GBP': 0.04, 'JPY': -1.0, 'AUD': 0.73, 'CAD': 0.63, 'CHF': -0.9, 'NZD': 1.0}
   sahte fiyatta fiyat kismi: yilda %-0.60 +-0.27 | rastgele 3 al 3 sat: ort %-1.43, en iyi %5 siniri %1.25
B                        yillik net % 0.99 t= 0.66 | fiyat % 0.59 faiz % 1.00 maliyet %-0.60 | oynaklik %5.7 en buyuk dusus %13.2
   2008-2009             yillik net % 1.33 t= 0.33 | fiyat % 1.19 faiz % 0.35 maliyet %-0.20 | oynaklik %5.2 en buyuk dusus %7.3
   2010-2014             yillik net % 2.52 t= 0.85 | fiyat % 1.74 faiz % 1.78 maliyet %-0.99 | oynaklik %7.6 en buyuk dusus %13.2
   2015-2019             yillik net %-0.25 t=-0.16 | fiyat %-0.54 faiz % 0.77 maliyet %-0.48 | oynaklik %4.3 en buyuk dusus %6.7
   2020-2022             yillik net % 0.29 t= 0.12 | fiyat % 0.15 faiz % 0.55 maliyet %-0.41 | oynaklik %4.5 en buyuk dusus %6.6
   ortalama yon: {'USD': -0.02, 'EUR': -0.31, 'GBP': 0.01, 'JPY': -0.53, 'AUD': 0.37, 'CAD': 0.3, 'CHF': -0.25, 'NZD': 0.54}
   sahte fiyatta fiyat kismi: yilda %-0.19 +-0.16 | rastgele 3 al 3 sat: ort %-0.52, en iyi %5 siniri %0.82
```
