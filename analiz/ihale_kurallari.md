# Hazine ihalesi sonrasi toparlanma, yalniz alis (Lou-Yan-Zhang 2013'ten; ETF hali Gemini eklemesi): veri inmeden once dondurulan kurallar (29.12.2026)
- ASIL 1: 30 yillik tahvil ihalesi gunu (T) kapanisinda TLT al, T+5 is gunu kapanisinda sat. ASIL 2: 10 yillik ihale gunu, IEF, ayni sure. Yeniden acilislar (reopening) dahil. TIPS/FRN haric.
- Nakit ustu, alis/satis basina 5 bp. Temettu ayin ilk is gunune eklenir (TLT %2.7, IEF %2.2 yillik).
- Yan: 3 ve 10 gun; ihaleden ONCEKI 5 gun (beklenen: eksi).
- 1. asama 2007-02..2022-12. TLT ay ortasini ay sonu testinde kismen gordugum icin sart SIKI: net > 0, t > 2.5 VE ayni ayin diger gunlerinden fark t > 2. Gecen 2023-01..2026-11'i BIR KEZ gorur (orada net > 0 ve diger gunlerden iyi).
- Makalenin orneklemi 1980-2008; 2009 sonrasi ayrica yazdirilir.

## Sonuc: gecen yok, 2023+ acilmadi (ihale_sonuc.txt)
Tarihler: data/hazine/hazine_ihale.csv (Fiscal Data, 45 KB, 606 ihale). 
- ASIL TLT +%0.053/ihale (t 0.36), IEF -%0.047 (t -0.66).
- Yan: ihaleden ONCEKI 5 gunde dusus gercek gorunuyor ve onceden yazilan yonde (TLT masrafsiz -%0.34, IEF -%0.11; diger gunlerden fark t -3.2 / -3.1). Ama aciga satisla masraf sonrasi TLT ~+%0.24 (t ~1.7, odunc maliyeti haric), IEF ~0: tek basina strateji degil.
- Yan: TLT 10 gun tutma +%0.35 (t 2.00); asil degil ve ay sonu penceresine yaklasiyor, gecti sayilmaz.
