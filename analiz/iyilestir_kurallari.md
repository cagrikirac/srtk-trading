# Iki stratejiyi iyilestirme: kosudan once dondurulan plan (29.12.2026)
DUZELTME: denge testinde tahvil faizi gunlere yayilmisti; oysa fon fiyati ay icinde faizi zaten biriktirir ve ayin ilk is gunu duser. Son 5 gunde faiz iki kez sayilmis. Burada temettu yalniz ayin ilk is gunune eklenir (TLT %2.7, IEF %2.2). Hisse fonlari: yaklasik, yayili.
- Ayar yalniz 2007-02..2022-12. Olcut Sharpe (nakit ustu, alis+satis 10 bp).
- TLT izgarasi (12): son 3/5/7 gun x (her ay | yalniz tahvil ay icinde IWM'den gerideyse) x (sabit | oynaklik ayarli: son 20 gun oynakligi gecmis medyanin ustundeyse pozisyonu kucult, en cok 1).
- GERIDE KALAN izgarasi (36): 3/5/7 gun x tahvil IEF/TLT x (hepsi geride kalana | fark %1'den kucukse yari yari | farkla orantili, %2'de tam) x (sabit | oynaklik ayarli).
- Oynamanin ise yarayip yaramadigi ayrica yuruyen secimle olculur: her yil yalniz gecmis yillarin en iyisi kullanilir, temel kuralla karsilastirilir (2012-2022).
- Her strateji icin 2007-2022'de en yuksek Sharpe'li TEK ayar dondurulur ve sinava girer:
  SINAV 1: 2023-01..2026-11: net > 0 ve Sharpe temelden yuksek. (Temelin sonucunu gorduk, tam temiz degil.)
  SINAV 2 (GERIDE KALAN): hisse tarafinda bu fikirle hic bakilmamis EEM, EWJ, EWG, EWU, 2007-2026: 4'un en az 3'unde Sharpe temelden yuksek ve net > 0.
  Sinavi gecemeyen iyilestirme atilir, temel kural kalir.

## Dondurulan secimler (sinavdan once)
TLT: (5 gun, yalniz tahvil IWM'den gerideyse, sabit). GERIDE KALAN: (5 gun, IWM/TLT, fark %1'den kucukse yari yari, oynaklik ayarli).

## Sonuc: IKI IYILESTIRME DE SINAVI GECTI (iyilestir_sonuc.txt, iyilestir_sinav.txt, iyilestir_kontrol.txt)
| | 2007-2022 | 2023-01..2026-11 |
|---|---|---|
| TLT temel | %4.23, Sharpe 0.75 | %2.76, Sharpe 0.46 |
| TLT v2 | %3.91, Sharpe 0.96 | %3.91, Sharpe 0.93, t 1.84 |
| GERIDE temel (duzeltilmis) | %6.08, Sharpe 0.67 | %3.58, Sharpe 0.50 |
| GERIDE v2 | %6.23, Sharpe 1.02 | %6.52, Sharpe 0.96, t 1.90 |
SINAV 2: EEM, EWJ, EWG, EWU 4/4 iyilesti (EWJ ve EWU'da dusus buyudu). Ay ortasina kaydirilan ayni kural ~0: etki ay sonuna ozgu.
Zayif yanlar: 2023+ ikinci kez kullanildi; t < 2; v2-temel farki 2023+'da anlamli degil (t 0.54 / 1.62); GERIDE v2'de en iyi 3 ay cikinca 2023+ %2.64; iki strateji korelasyonu 0.5 ve ayni 5 gun; 4 ulke fonunda tahvil bacagi ortak, yani 4 ayri kanit degil; yuruyen secimde TLT kazanci kucuk (Sharpe 0.79'a 0.77).
v2 DONDURULDU. Baska ayar yok. Temiz kanit yalniz Ocak 2027'den itibaren gelecek aylar.
