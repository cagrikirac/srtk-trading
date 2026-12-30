# Gemini'nin iki stratejisi: kosudan once dondurulan kurallar (29.12.2026)
Veri: MT5 gunluk fon fiyatlari 2007-02 / 2023-02 (sonrasi yuklenmez). Fiyatlar temettusuz: yillik sabit yaklasik temettu eklenir (IWM %1.3, EFA %3.0, IEF %2.3, DBC %0). Nakit: BIS ABD politika faizi.
S&P fonu 2024 oncesinde yok: yerine IWM. GYO fonu yok: GTAA 5 yerine 4 varlik.
Karar ay sonu kapanisinda, islem yeni ayin ilk acilisinda. Maliyet: el degistiren tutarin %0.1'i (tek yon).
- GTAA: IWM, EFA, IEF, DBC, her biri %25; ay sonu > son 10 ay sonu ortalamasi ise tut, degilse o dilim nakit. Yan: 6, 8, 12 ay.
- GEM: IWM ve EFA'dan 12 aylik getirisi yuksek olan, nakdin 12 aylik getirisini geciyorsa o; degilse IEF. Yan: 6, 9 ay.
Karsilastirma: ayni varliklari al-tut (GTAA: esit agirlik aylik denge; GEM: %50 IWM %50 EFA). Sans kontrolu: ayni pozisyon dizisi zamanda kaydirilir (tum kaydirmalar >= 12 ay).
Gecme: nakit ustu net getiri > 0, t > 2, Sharpe al-tuttan yuksek VE kaydirmalarin %95'inden iyi Sharpe. Yalniz gecen 2023+ gorur.

## Sonuc: gecen yok, 2023+ acilmadi (fon_sonuc.txt)
GTAA 10 ay: yillik %3.5 (al-tut %3.9), Sharpe 0.42 (0.30), dusus %15 (%40), t 1.61, kaydirmalarin %83'unden iyi: sarti gecmedi, dusus azaltma belirgin.
GEM 12 ay: yillik %3.4 (al-tut %5.7), Sharpe 0.26 (0.35), t 1.02: gecmedi.
