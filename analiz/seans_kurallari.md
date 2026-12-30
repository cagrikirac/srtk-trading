# Hafta sonu boslugu + altin/gumus seans momentumu (DeepSeek onerisi): kosudan once dondurulan kurallar (29.12.2026)
Iki kaynagin tam metni okunamadi (Dao-McGroarty-Urquhart 2016; Wei 2026 SSRN 7257240, varligi da dogrulanamadi). Saat, esik ve cikislar BENIM EKLEMEM.
- HAFTASONU (24 parite): bosluk = Pazar 18:15 NY fiyati / Cuma 16:45 fiyati. |bosluk| > onceki 52 bosluğun std'si ise tersine gir (18:15), 24 saat sonra (Pzt 16:45) cik. ASIL esik 1; yan 0 ve 2; yan cikis 4 saat, Cuma 16:45. Pazar 17:00-18:15 kullanilmaz: BID verisinde acilis spreadi sahte bosluk yapar. Maliyet 2 x cost (Pazar aksami spread genis). Birim: std.
- SEANS (XAUUSD, XAGUSD): NY saatiyle Asya 18:15-03:00, Avrupa 03:00-08:00, ABD 08:00-16:45. ASIL: onceki Asya seansi artidaysa bu Asya seansinda long, degilse nakit. Yan: diger 8 cift, short'lu hali. Maliyet cost. Birim: bp. Kiyas: her gun long.
- Gecme (3 asil: HAFTASONU, SEANS altin, SEANS gumus), 2023 oncesi: net > 0 VE aylik kumeli t > 2; SEANS ayrica sinyalsiz "her gun long"dan islem basina iyi. Yalniz gecen 2023+ verisini bir kez gorur.
- Wei'nin orneklemi 2024-07..2026-08 imis; 2023 oncesi onun icin temiz sinav.
- Gemini'nin ilk/son 30 dk onerisi zaten denendi (gpt3: -0.17/-0.37R).

## Sonuc: gecen yok, 2023+ acilmadi (seans_sonuc.txt)
HAFTASONU -0.35 std (t -1.11); altin Asya->Asya -3.8 bp (t -2.48), gumus -10.0 bp (t -3.98), ikisi de masrafsiz bile eksi. 
Yan iz: 2 std'den buyuk bosluk, Cuma'ya kadar tutunca +2.34 std (t 2.10), ama kazancin %80'i 3 hafta sonundan; cikinca t 0.77. Ayrica 5 gun tutuyor (day trade degil), swap eklenmedi.
Dikkat: gumusun maliyeti medyan fiyattan sabit, eski yillarda biraz fazla olabilir; brut da eksi oldugu icin sonuc degismiyor.
