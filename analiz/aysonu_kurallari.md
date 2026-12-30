# S&P 500 ay sonu ters donusu (Graziani 2024): veri indirilmeden once dondurulan kurallar (29.12.2026)
Sinyal: ayin 4. cumasinin kapanisindan (tatilse onceki kapanis) ayin son kapanisina S&P getirisi. < 0: sonraki ay long; > 0: sonraki ay short. Son kapanista islem (makaledeki gibi).
Getiri: fiyat + yilda %1.5 yaklasik temettu - nakit (BIS ABD faizi). Maliyet: el degistiren tutarin %0.05'i tek yon (yon degisimi %0.1).
ASIL: long+short, Ocak 2020 - Kasim 2026 aylari (makale 2019'da bitiyor). Yan: yalniz long; al-tut; 2017-2019 (makalenin icinde, hesap kontrolu); sinyal 1 gun gec uygulanirsa.
Karar: net ort > 0 ve t > 2 -> GECTI. Net ort > 0, al-tuta gore alfa > 0 ve sans kontrolunde (sinyal sirasi 10000 kez karistirilir) %90'dan iyi -> ADAY (canlida izlenir). Digeri -> ELENDI.
Bilinen sinir: ~83 ay; makaledeki Sharpe 0.40 gercek olsa bile beklenen t yaklasik 1.

## Sonuc: ELENDI (aysonu_sonuc.txt)
2020-01 / 2026-11, 83 ay: yillik net %0.67, Sharpe 0.04, t 0.11, dusus %45, alfa -%0.23; al-tut yillik %11.9, dusus %26. Karistirmalarin %66'sindan iyi (sart %90).
Not: 2020-2026 S&P'nin ay sonu kurali icin artik acildi.
