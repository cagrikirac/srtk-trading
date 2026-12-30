# Cok piyasali trend takibi (Moskowitz, Ooi, Pedersen 2012): kosudan once dondurulan kurallar (29.12.2026)
20 piyasa, gunluk: IWM EFA EEM EWJ EWG EWU | TLT IEF | DBC DBB USO XAUUSD XAGUSD | EURUSD GBPUSD USDJPY AUDUSD USDCAD USDCHF NZDUSD. (SLV gumusun kopyasi, disarida. Endeksler kisa.)
- Ay sonu kapanisinda: son 12 ayin nakit ustu getirisi (temettu/faiz dahil) + ise long, - ise short. Pozisyon ertesi gunun kapanisinda alinir, ay boyu tutulur.
- Her piyasa esit risk: agirlik = %40 / yillik oynaklik (ustel, agirlik merkezi 60 gun), piyasa sayisina bolunur. 12 aylik gecmisi olan piyasa katilir.
- Bolunmeler (EEM EWJ EWU USO) oranla duzeltilir. Temettu yaklasik sabit: IWM 1.3 EFA 3 EEM 2 EWJ 1.5 EWG 2.5 EWU 3.8 TLT 2.8 IEF 2.3, emtia 0.
- Finansman: fonlarda nakit ustu getiri (BIS ABD faizi), short'ta yilda %1 odunc; dovizde faiz farki + aracinin marji (gercek_maliyet), altin/gumus long ABD faizini oder. Islem: fon %0.1 tek yon, doviz/metal gercek_maliyet yarim spread.
- ASIL: 12 ay. Yan: 1, 3, 6 ay, ve 1/3/12 ortalamasi; siniflara esit risk.
Gecme (2008 - 2023-02): net > 0 ve aylik t > 2, VE rastgele isaretli gecmislerin (gun getirileri butun piyasalarda ayni anda rastgele cevrilir, 500 kez) %95'inden iyi. Gecerse 2023-02 sonrasi BIR kez acilir.

## Sonuc: gecmedi, 2023-02 sonrasi acilmadi (trend20_sonuc.txt)
ASIL 12 ay: Sharpe 0.06, t 0.23, %10 oynaklikta yilda %0.6, dusus %24; rastgele gecmislerin %60'indan iyi. Yan ayarlarin en iyisi 6 ay (Sharpe 0.17). 15/20 piyasa brut artida ama kucuk.
Sinirlar: 20 piyasanin 6'si birbirine benzeyen borsa, yalniz 2 tahvil; makalede 58 vadeli piyasa var. Vadeli yerine fon, yaklasik temettu.
