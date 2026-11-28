# RAPOR — İl bazında elektrikli otomobil sayısı (TÜİK)

**Tarih:** 28 Kasım 2026 · **Kaynak:** yalnız TÜİK resmî sistemleri · **Giriş/CAPTCHA:** yok, kullanılmadı

## 1. En önemli sonuç (dürüst özet)

**TÜİK, il × yakıt türü kırılımını yayımlamıyor.** Bu yüzden *il bazında elektrikli otomobil sayısı* resmî TÜİK kaynağından **elde edilemedi**. Hiçbir sayı tahmin edilmedi, üçüncü taraftan alınmadı; `veri/il_ea.csv` içinde il satırlarının `elektrikli_otomobil` sütunu bu nedenle **bilinçli olarak boş**.

Elde edilebilen resmî veriler eksiksiz alındı:

| Ne | Kapsam | Dönem |
|---|---|---|
| Trafiğe kayıtlı **otomobil** sayısı, il bazında | 81 il + Türkiye | 2026-10 (kaynak veri seti 2005-01'den aylık) |
| Trafiğe kayıtlı **elektrikli otomobil**, ülke toplamı | Türkiye | 2026-10 (kaynak veri seti 2011-01'den aylık) |

Türkiye, 2026-10: **18.191.090 otomobil**, bunun **501.005'i elektrikli** (501.005 / 18.191.090 = **%2,75**; TÜİK'in tablosundaki yuvarlanmış oran da %2,75).

## 2. İstenen iller (2026-10)

| İl | Toplam otomobil | Elektrikli otomobil |
|---|---:|---|
| ISPARTA | 110.845 | — (TÜİK yayımlamıyor) |
| ANTALYA | 794.199 | — (TÜİK yayımlamıyor) |
| KÜTAHYA | 133.957 | — (TÜİK yayımlamıyor) |
| BURDUR | 72.153 | — (TÜİK yayımlamıyor) |
| AFYONKARAHİSAR | 124.651 | — (TÜİK yayımlamıyor) |

## 3. Kullanılan tam URL'ler ve erişim yöntemi

TÜİK'in veri portalı (`data.tuik.gov.tr`) bir SPA; `https://veriportali.tuik.gov.tr/` adresine yönleniyor. Tablo/veri setleri `databrowser2.tuik.gov.tr` üzerindeki açık JSON servisinden geliyor. Bu servisin tabanı sayfanın kendi yapılandırmasında yazılı:

| Amaç | İstek | Sonuç |
|---|---|---|
| API tabanı | `GET https://databrowser2.tuik.gov.tr/config/config.json` | `"baseURL": "/api/core/"` |
| Düğüm | `GET https://databrowser2.tuik.gov.tr/api/core/nodes` | nodeId 1, kod `TUIK` |
| İl veri seti yapısı | `GET .../api/core/nodes/1/datasets/TR,DF_MOTORLU_KARA_TASIT_ILLER_V3,1.0/structure` | boyutlar: REF_AREA, FREQ, INDICATOR, AY, UNIT_MEASURE, TIME_PERIOD |
| İl verisi | `POST .../nodes/1/datasets/TR,DF_MOTORLU_KARA_TASIT_ILLER_V3,1.0/data?lastNObservations=1`, gövde `[]` | 3.690.993 bayt; ek boyut **ARAC_TUR** (9 taşıt türü); REF_AREA 82 (81 il + TR) |
| Yakıt veri seti yapısı | `GET .../nodes/1/datasets/TR,DF_MOTORLU_KARA_TASIT_YAKIT_CINSI_V4,1.0/structure` | aynı çekirdek boyutlar |
| Yakıt verisi | `POST .../nodes/1/datasets/TR,DF_MOTORLU_KARA_TASIT_YAKIT_CINSI_V4,1.0/data`, gövde `[]` | 63.064 bayt; ek boyut **YAKIT_TUR** (7); **REF_AREA boyutu = 1 (yalnız TR)** |
| Bülten (elle doğrulama) | `GET https://veriportali.tuik.gov.tr/api/tr/press/58049` | "Motorlu Kara Taşıtları, Ekim 2026"; ek xls tablolarının bağlantıları |
| Portal araması | `POST https://veriportali.tuik.gov.tr/api/tr/data/search`, gövde `{"text":"...","page":1,"typeIds":[2]}` | veri seti/tablo dizini |

İstek başlıkları: sıradan bir tarayıcı `User-Agent` + `Referer`. Çerez, oturum, üyelik, anahtar yok. Her isteğin URL'si, gövdesi, HTTP durumu, bayt sayısı ve SHA-256 özeti `veri/kaynak_il_ea.json` içinde kayıtlı.

### Denenip kullanılmayan yollar
- `https://nsiws.tuik.gov.tr/rest/...` (SDMX): **401 Unauthorized** — kimlik doğrulama istiyor. Kural gereği zorlanmadı, kullanılmadı.
- `https://biruni.tuik.gov.tr/medas/?kn=89&locale=tr` (MEDAS): ZK/JavaScript arayüzü. Sayfanın ilk yüklemesindeki gösterge listesi okunabildi (6 gösterge: *Motorlu Kara Taşıt Sayısı, Trafiğe Kaydı Yapılan …, Devri Yapılan …, Bin Kişi Başına Otomobil, ortalama yaşlar*); tıklama gerektiren sorgu ekranı sürücüsüz çalıştırılamadı. MEDAS verisi zaten yukarıdaki SDMX veri setlerine taşınmış durumda.

## 4. "İl × elektrik yok" tespitinin kanıtı

1. `TR,DF_MOTORLU_KARA_TASIT_YAKIT_CINSI_V4` veri gövdesindeki boyutlar: `REF_AREA, FREQ, INDICATOR, AY, YAKIT_TUR, UNIT_MEASURE, TIME_PERIOD`, büyüklükleri `[1, 1, 1, 12, 7, 2, 261]`. Yani **yalnız Türkiye**.
2. Aynı veri setine il filtresi verildi: `[{"id":"REF_AREA","filterValues":["TR212"]}]` (Edirne) → **boş küme**. `["TR","TR212"]` → REF_AREA boyutu yine 1.
3. `TR,DF_MOTORLU_KARA_TASIT_ILLER_V3` veri gövdesinde **YAKIT_TUR boyutu yok**; 9 taşıt türü var (Toplam, Otomobil, Minibüs, Otobüs, Kamyonet, Kamyon, Motosiklet, Özel amaçlı, Traktör).
4. Portal kataloğu (535 veri seti) tarandı: ulaştırma kategorisindeki 37 taşıt/kaza veri setinin hiçbirinde il + yakıt birlikte yok.
5. Bülten ekleri (10 xls) indirildi: "İllere göre motorlu kara taşıtları sayısı" il × taşıt türü; "Trafiğe kayıtlı otomobillerin yakıt cinsine göre dağılımı" ise **yıl × yakıt, ülke toplamı**. Kesişim tablosu yok.

## 5. Oluşturulan dosyalar

| Dosya | İçerik |
|---|---|
| `analiz/cikar_il_ea.py` | İndirir + işler; `veri/il_ea.csv`, `veri/turkiye_ea_aylik.csv`, `veri/kaynak_il_ea.json` üretir |
| `analiz/kontrol_il_ea.py` | 24 bağımsız kontrol; biri kalırsa çıkış kodu 1 |
| `veri/il_ea.csv` | 81 il + Türkiye satırı, 2026-10 (`donem, il, elektrikli_otomobil, toplam_otomobil`) |
| `veri/turkiye_ea_aylik.csv` | 261 ay (2005-01 … 2026-10), ülke elektrikli/toplam otomobil |
| `veri/kaynak_il_ea.json` | Tam URL'ler, istek gövdeleri, SHA-256, erişim zamanı, boyut bilgisi |
| `RAPOR_il_ea.md` | Bu rapor |

**Mevcut hiçbir dosya değiştirilmedi/silinmedi; git işlemi yapılmadı.**

## 6. Elle doğrulama (ham tokenler)

**a) Kütahya = 133.957.** İl verisi gövdesindeki düz (flat) anahtar `"722595"` → değer `"133957"`. Anahtar, boyut indekslerinden hesaplanır: REF_AREA=`TR333`, ARAC_TUR=`1` (Otomobil), UNIT_MEASURE=`PN`, AY=`M10`, TIME_PERIOD=`2026-10`.
Bülten tablosu "İllere göre motorlu kara taşıtları sayısı"ndaki aynı hücre (Otomobil sütunu): **133.957**. Ayrıca bültenin elle okunan diğer hücreleri: Antalya **794.199**, Isparta **110.845**, Burdur **72.153**, Afyonkarahisar **124.651**, toplam **18.191.090** — hepsi API ile birebir aynı.

**b) Türkiye elektrikli = 501.005.** Yakıt verisi gövdesindeki düz anahtar `"36017"` → değer `"501005"` (REF_AREA=`TR`, YAKIT_TUR=`5`/Electric, UNIT_MEASURE=`PN`, AY=`M10`, TIME_PERIOD=`2026-10`). Aynı gövdede `"33407"` → `"18191090"` (YAKIT_TUR=`_T`). Elle okunan bülten değeri de **501.005** ve toplam **18.191.090**.

Doğrulamada kullanılan ham gövdenin SHA-256 özeti, `veri/kaynak_il_ea.json`'daki kayıtla aynı: il verisi `d2254e72…`, yakıt verisi `7ae6b1c0…`.

## 7. Kontrol betiğinin GERÇEK çıktısı

Komut: `python -I -X utf8 analiz/kontrol_il_ea.py` (çıkış kodu **0**)

```
[PASS] veri/il_ea.csv var
[PASS] veri/turkiye_ea_aylik.csv var
[PASS] il_ea.csv başlığı — ['donem', 'il', 'elektrikli_otomobil', 'toplam_otomobil']
[PASS] turkiye_ea_aylik.csv başlığı — ['ay', 'elektrikli_otomobil', 'toplam_otomobil']
[PASS] 81 il satırı — 81 il
[PASS] tek 'Türkiye' satırı — 1 satır
[PASS] il adları boş değil ve tekil — 81 tekil ad
[PASS] her ilin toplam_otomobil değeri pozitif tam sayı — 81/81
[PASS] il satırlarında elektrikli_otomobil boş (TÜİK bu kırılımı yayımlamıyor) — hepsi boş
[PASS] Türkiye satırında elektrikli ve toplam dolu — elektrikli=501005 toplam=18191090
[PASS] il toplamları = Türkiye toplam otomobil — 18.191.090 vs 18.191.090
[PASS] canlı kaynak dönemi = CSV dönemi — 2026-10 / 2026-10
[PASS] 81 ilin toplam_otomobil değeri canlı TÜİK verisiyle aynı — 81/81
[PASS] Türkiye toplam otomobil canlı TÜİK verisiyle aynı — 18.191.090
[PASS] Türkiye elektrikli otomobil (il_ea) = canlı yakıt serisi — 501005 vs 501005
[PASS] iki bağımsız TÜİK veri seti aynı Türkiye otomobil toplamını veriyor — yakıt=18.191.090 il=18.191.090
[PASS] yakıt veri setinde yalnız Türkiye var (REF_AREA=1) — REF_AREA boyutu 1
[PASS] il veri setinde yakıt boyutu yok — REF_AREA,FREQ,INDICATOR,AY,ARAC_TUR,UNIT_MEASURE,TIME_PERIOD
[PASS] aylık serinin son satırı il_ea Türkiye satırıyla aynı — ['2026-10', '501005', '18191090']
[PASS] son 12 ay kesintisiz — 2025-11 … 2026-10
[PASS] elektrikli otomobil stoku 2013-01'den beri azalmıyor — 0 azalma
[PASS] elle okunan değer: Kütahya = 133.957 — CSV: 133957
[PASS] elle okunan değer: Antalya = 794.199 — CSV: 794199
       EPDK/aylik.csv ea_sayisi 2026-10: 506.372
       TÜİK elektrikli otomobil 2026-10: 501.005
       fark: +5.367 (+1.07%)
[PASS] EPDK ea_sayisi ile TÜİK elektrikli otomobil arasındaki fark %5 içinde — +1.07%

24 kontrol, 24 geçti, 0 kaldı
```

## 8. EPDK verisiyle karşılaştırma

| Dönem | `veri/aylik.csv` ea_sayisi (EPDK) | TÜİK elektrikli otomobil | Fark |
|---|---:|---:|---:|
| 2026-10 | 506.372 | 501.005 | +5.367 (+1,07%) |
| 2025-10 | 334.768 | 332.010 | +2.758 (+0,83%) |

EPDK serisi TÜİK'ten istikrarlı biçimde ~%1 yüksek. En olası açıklama kapsam farkı: EPDK'nın "elektrikli araç" sayısı otomobil dışındaki elektrikli taşıtları da içeriyor olabilir; TÜİK'in yakıt kırılımı ise yalnız otomobil için yayımlanıyor. **Bunu doğrulayamadım** — 2026 için "tüm taşıtlar × elektrik" resmî aylık verisi yok (`DF_MOTORLU_KARA_TASIT_YAKIT_TURU_V3` yıllık ve 2025'te bitiyor).

## 9. Emin olmadıklarım / sınırlar

- **İl × elektrik kesinlikle yok mu?** Portalın 535 veri setlik kataloğu ve bülten tabloları bunu gösteriyor. MEDAS'ın tıklamalı sorgu ekranı JS gerektirdiği için satır satır doğrulanmadı; ancak portal veri setleri MEDAS göstergelerinin SDMX karşılığı ve orada da yakıt boyutu il ile birlikte geçmiyor. Yine de "TÜİK hiçbir yerde yayımlamıyor" iddiam bu iki sisteme dayanıyor, üçüncü bir gizli tablo ihtimali elenmedi.
- **EPDK–TÜİK farkının nedeni** doğrulanmadı (yukarıda).
- **Ay tanımı:** TÜİK değerleri ay sonu stokudur; EPDK raporundaki araç sayısı da ay sonu. Yine de iki serinin aynı gün snapshot'ı olduğu varsayılmadı, fark olduğu gibi raporlandı.
- **Bülten xls indirmeleri** 5 saniyelik hız sınırına tabi; bağlantılardaki `p=` jetonları tek kullanımlık/süreli. Bu yüzden betikler xls'e değil, kalıcı JSON uç noktalarına dayanıyor; xls yalnız elle doğrulama için kullanıldı.
- Veri setinde 2009-11 ayı yok (TIME_PERIOD dizisi 2005-01 … 2026-10 arasında 261 ay). Kontrol bu yüzden "son 12 ay kesintisiz" biçiminde yazıldı; tüm seri sürekliliği iddia edilmiyor.

## 10. Yeniden üretmek

```bash
python -I -X utf8 analiz/cikar_il_ea.py     # indirir, CSV + kaynak kaydı üretir
python -I -X utf8 analiz/kontrol_il_ea.py   # 24 kontrol; biri kalırsa çıkış kodu 1
```

İl bazında **aylık toplam otomobil** serisi de aynı uç noktadan gelebilir: `.../data` isteğinde `?lastNObservations=1` kaldırılırsa 2005-01 … 2026-10 arası 81 il × 262 ay döner. Bu görevde istenen tek dönem olduğu için `il_ea.csv` yalnız 2026-10 taşıyor; tam seri istenirse betikteki `lastNObservations=1` kaldırılıp dönem filtresi değiştirilir.
