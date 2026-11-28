# RAPOR — il-tüketim (tüketimde ilk 10 il serisi)

## Ne yaptım

EPDK'nın 2025-07 … 2026-10 arasındaki **16 aylık raporunun** her birinde bulunan
"Şarj İstasyonlarındaki Elektrik Tüketimi (MWh) ve Payları … (İlk On İl)" grafiğinden
il adı, tüketim ve yüzde payını çıkardım. 16 × 10 = **160 satır**, boş veya okunamayan
değer yok.

Grafik dikey sütun grafiği: çubuklar soldan sağa azalan sırada. Sayfada üç ayrı metin
bandı var — çubuk tepesindeki tüketim etiketleri (değişken y, çubukla hizalı x),
çubuk altındaki yüzdeler ve eksen altındaki il adları. Eşleştirmeyi "metin sırası" varsayımına
bırakmadım: her sayfada il etiketleri ve yüzdeler **x koordinatına göre** sıralanıp
sütun sütun eşleştirildi, tüketim etiketi de x merkezi en yakın sütuna atandı. Atama tekil
değilse veya bir sütun boş kalırsa betik hata verip duruyor (sessizce yanlış eşleşme yok).

**Birim:** 16 raporun hepsinde başlık "(MWh)" diyor ve büyüklükler MWh ile tutarlı
(ör. Temmuz 2025 İstanbul 10.863 MWh; o ay ülke toplamı ≈45.606 MWh). kWh → MWh çevrimi
gerekmedi. Yine de betik birimi başlıktan okuyor; başlıkta kWh görürse 1000'e bölüyor.

## Oluşturulan dosyalar (yalnız yeni dosya, var olan hiçbir dosya değişmedi)

| Dosya | İçerik |
|---|---|
| `analiz/cikar_il.py` | PDF → `veri/il_tuketim.csv` (ay, sira, il, tuketim_mwh, pay_yuzde) |
| `veri/il_tuketim.csv` | 160 satır veri |
| `analiz/kontrol_il.py` | Bağımsız kontroller; hepsi geçerse exit 0 |
| `RAPOR_il.md` | Bu rapor |

`git status` yalnız bu dosyaları (ve zaten var olan `BRIEF.md`'yi) "untracked" gösteriyor;
README, YONTEM, `analiz/cikar.py`, `analiz/dogrula.py`, `veri/*.csv` dosyalarına dokunulmadı.

## Kontroller (`python -I -X utf8 analiz/kontrol_il.py` → exit 0)

- **(a)** 16 ay eksiksiz, her ayda tam 10 il, sıra 1..10, ay içinde il tekrarı yok, toplam 160 satır.
- **(b)** Her ayda tüketim azalan sırada (eşitlik yok).
- **(c)** `pay_yuzde` = 100 × `tuketim_mwh` / (o ayın `enerji_ac_mwh` + `enerji_dc_mwh`), tolerans ±0,15 puan.
  **En büyük sapma 0,0193 puan** (2025-07 İstanbul). Toplam enerji `veri/ac_dc.csv`den,
  yani ilk on il sayfasından tamamen bağımsız bir sayfadan geliyor.
- **(d)** Bütün il adları 81 il listesinde, büyük harf Türkçe yazımla.
- **(e)** Her ay için değerler, yüzdeler ve il adları PDF'ten **ikinci bir yolla** (sayfa
  metnindeki token sırası) yeniden okunup CSV ile birebir karşılaştırıldı.
- **(f)** Birim/büyüklük: her ilin tüketimi ve ilk on ilin toplamı, o ayın ülke toplam
  enerjisinden küçük (kWh/MWh karışması burada yakalanır).
- **(g)** ANTALYA her ay listede.
- **(h)** Geometri: her il etiketi kendi sütununun (yüzde etiketinin) altında. En büyük
  yatay sapma 10,8 pt, sütun aralığı 49,7–71,8 pt, yani en yakın komşuya atlama payı yok.

Gerçek çıktı:

```
PASS  CSV sütunları
PASS  (a) ay sayısı 16
PASS  (a) aylar 2025-07…2026-10 eksiksiz
PASS  (a) toplam satır 160
PASS  (a) 2025-07 10 il
PASS  (a) 2025-07 sıra 1..10
PASS  (a) 2025-07 il tekrarı yok
PASS  (a) 2025-08 10 il
PASS  (a) 2025-08 sıra 1..10
PASS  (a) 2025-08 il tekrarı yok
PASS  (a) 2025-09 10 il
PASS  (a) 2025-09 sıra 1..10
PASS  (a) 2025-09 il tekrarı yok
PASS  (a) 2025-10 10 il
PASS  (a) 2025-10 sıra 1..10
PASS  (a) 2025-10 il tekrarı yok
PASS  (a) 2025-11 10 il
PASS  (a) 2025-11 sıra 1..10
PASS  (a) 2025-11 il tekrarı yok
PASS  (a) 2025-12 10 il
PASS  (a) 2025-12 sıra 1..10
PASS  (a) 2025-12 il tekrarı yok
PASS  (a) 2026-01 10 il
PASS  (a) 2026-01 sıra 1..10
PASS  (a) 2026-01 il tekrarı yok
PASS  (a) 2026-02 10 il
PASS  (a) 2026-02 sıra 1..10
PASS  (a) 2026-02 il tekrarı yok
PASS  (a) 2026-03 10 il
PASS  (a) 2026-03 sıra 1..10
PASS  (a) 2026-03 il tekrarı yok
PASS  (a) 2026-04 10 il
PASS  (a) 2026-04 sıra 1..10
PASS  (a) 2026-04 il tekrarı yok
PASS  (a) 2026-05 10 il
PASS  (a) 2026-05 sıra 1..10
PASS  (a) 2026-05 il tekrarı yok
PASS  (a) 2026-06 10 il
PASS  (a) 2026-06 sıra 1..10
PASS  (a) 2026-06 il tekrarı yok
PASS  (a) 2026-07 10 il
PASS  (a) 2026-07 sıra 1..10
PASS  (a) 2026-07 il tekrarı yok
PASS  (a) 2026-08 10 il
PASS  (a) 2026-08 sıra 1..10
PASS  (a) 2026-08 il tekrarı yok
PASS  (a) 2026-09 10 il
PASS  (a) 2026-09 sıra 1..10
PASS  (a) 2026-09 il tekrarı yok
PASS  (a) 2026-10 10 il
PASS  (a) 2026-10 sıra 1..10
PASS  (a) 2026-10 il tekrarı yok
PASS  (d) tüm il adları 81 il listesinde
PASS  (d) il adları büyük harf
PASS  (b) tüm aylarda tüketim azalan
PASS  (c) her ay için toplam enerji var
PASS  (c) tüm paylar ±0.15 puan içinde
      en büyük sapma 0.0193 puan ('2025-07', 'İSTANBUL', 23.8, 23.819)
PASS  (f) 2025-07 il tüketimi < ay toplamı
PASS  (f) 2025-07 ilk 10 toplamı < ay toplamı
PASS  (f) 2025-08 il tüketimi < ay toplamı
PASS  (f) 2025-08 ilk 10 toplamı < ay toplamı
PASS  (f) 2025-09 il tüketimi < ay toplamı
PASS  (f) 2025-09 ilk 10 toplamı < ay toplamı
PASS  (f) 2025-10 il tüketimi < ay toplamı
PASS  (f) 2025-10 ilk 10 toplamı < ay toplamı
PASS  (f) 2025-11 il tüketimi < ay toplamı
PASS  (f) 2025-11 ilk 10 toplamı < ay toplamı
PASS  (f) 2025-12 il tüketimi < ay toplamı
PASS  (f) 2025-12 ilk 10 toplamı < ay toplamı
PASS  (f) 2026-01 il tüketimi < ay toplamı
PASS  (f) 2026-01 ilk 10 toplamı < ay toplamı
PASS  (f) 2026-02 il tüketimi < ay toplamı
PASS  (f) 2026-02 ilk 10 toplamı < ay toplamı
PASS  (f) 2026-03 il tüketimi < ay toplamı
PASS  (f) 2026-03 ilk 10 toplamı < ay toplamı
PASS  (f) 2026-04 il tüketimi < ay toplamı
PASS  (f) 2026-04 ilk 10 toplamı < ay toplamı
PASS  (f) 2026-05 il tüketimi < ay toplamı
PASS  (f) 2026-05 ilk 10 toplamı < ay toplamı
PASS  (f) 2026-06 il tüketimi < ay toplamı
PASS  (f) 2026-06 ilk 10 toplamı < ay toplamı
PASS  (f) 2026-07 il tüketimi < ay toplamı
PASS  (f) 2026-07 ilk 10 toplamı < ay toplamı
PASS  (f) 2026-08 il tüketimi < ay toplamı
PASS  (f) 2026-08 ilk 10 toplamı < ay toplamı
PASS  (f) 2026-09 il tüketimi < ay toplamı
PASS  (f) 2026-09 ilk 10 toplamı < ay toplamı
PASS  (f) 2026-10 il tüketimi < ay toplamı
PASS  (f) 2026-10 ilk 10 toplamı < ay toplamı
PASS  (e) 2025-07 PDF değerleri CSV ile aynı
PASS  (e) 2025-07 PDF yüzdeleri CSV ile aynı
PASS  (e) 2025-07 PDF il adları CSV ile aynı
PASS  (e) 2025-08 PDF değerleri CSV ile aynı
PASS  (e) 2025-08 PDF yüzdeleri CSV ile aynı
PASS  (e) 2025-08 PDF il adları CSV ile aynı
PASS  (e) 2025-09 PDF değerleri CSV ile aynı
PASS  (e) 2025-09 PDF yüzdeleri CSV ile aynı
PASS  (e) 2025-09 PDF il adları CSV ile aynı
PASS  (e) 2025-10 PDF değerleri CSV ile aynı
PASS  (e) 2025-10 PDF yüzdeleri CSV ile aynı
PASS  (e) 2025-10 PDF il adları CSV ile aynı
PASS  (e) 2025-11 PDF değerleri CSV ile aynı
PASS  (e) 2025-11 PDF yüzdeleri CSV ile aynı
PASS  (e) 2025-11 PDF il adları CSV ile aynı
PASS  (e) 2025-12 PDF değerleri CSV ile aynı
PASS  (e) 2025-12 PDF yüzdeleri CSV ile aynı
PASS  (e) 2025-12 PDF il adları CSV ile aynı
PASS  (e) 2026-01 PDF değerleri CSV ile aynı
PASS  (e) 2026-01 PDF yüzdeleri CSV ile aynı
PASS  (e) 2026-01 PDF il adları CSV ile aynı
PASS  (e) 2026-02 PDF değerleri CSV ile aynı
PASS  (e) 2026-02 PDF yüzdeleri CSV ile aynı
PASS  (e) 2026-02 PDF il adları CSV ile aynı
PASS  (e) 2026-03 PDF değerleri CSV ile aynı
PASS  (e) 2026-03 PDF yüzdeleri CSV ile aynı
PASS  (e) 2026-03 PDF il adları CSV ile aynı
PASS  (e) 2026-04 PDF değerleri CSV ile aynı
PASS  (e) 2026-04 PDF yüzdeleri CSV ile aynı
PASS  (e) 2026-04 PDF il adları CSV ile aynı
PASS  (e) 2026-05 PDF değerleri CSV ile aynı
PASS  (e) 2026-05 PDF yüzdeleri CSV ile aynı
PASS  (e) 2026-05 PDF il adları CSV ile aynı
PASS  (e) 2026-06 PDF değerleri CSV ile aynı
PASS  (e) 2026-06 PDF yüzdeleri CSV ile aynı
PASS  (e) 2026-06 PDF il adları CSV ile aynı
PASS  (e) 2026-07 PDF değerleri CSV ile aynı
PASS  (e) 2026-07 PDF yüzdeleri CSV ile aynı
PASS  (e) 2026-07 PDF il adları CSV ile aynı
PASS  (e) 2026-08 PDF değerleri CSV ile aynı
PASS  (e) 2026-08 PDF yüzdeleri CSV ile aynı
PASS  (e) 2026-08 PDF il adları CSV ile aynı
PASS  (e) 2026-09 PDF değerleri CSV ile aynı
PASS  (e) 2026-09 PDF yüzdeleri CSV ile aynı
PASS  (e) 2026-09 PDF il adları CSV ile aynı
PASS  (e) 2026-10 PDF değerleri CSV ile aynı
PASS  (e) 2026-10 PDF yüzdeleri CSV ile aynı
PASS  (e) 2026-10 PDF il adları CSV ile aynı
PASS  (h) 2025-07 il etiketi kendi sütununda
PASS  (h) 2025-08 il etiketi kendi sütununda
PASS  (h) 2025-09 il etiketi kendi sütununda
PASS  (h) 2025-10 il etiketi kendi sütununda
PASS  (h) 2025-11 il etiketi kendi sütununda
PASS  (h) 2025-12 il etiketi kendi sütununda
PASS  (h) 2026-01 il etiketi kendi sütununda
PASS  (h) 2026-02 il etiketi kendi sütununda
PASS  (h) 2026-03 il etiketi kendi sütununda
PASS  (h) 2026-04 il etiketi kendi sütununda
PASS  (h) 2026-05 il etiketi kendi sütununda
PASS  (h) 2026-06 il etiketi kendi sütununda
PASS  (h) 2026-07 il etiketi kendi sütununda
PASS  (h) 2026-08 il etiketi kendi sütununda
PASS  (h) 2026-09 il etiketi kendi sütununda
PASS  (h) 2026-10 il etiketi kendi sütununda
PASS  (g) ANTALYA her ay listede

TÜM KONTROLLER GEÇTİ
```

Yukarıdaki blok, `python -I -X utf8 analiz/kontrol_il.py` komutunun stdout'unun birebir kopyasıdır.

## PDF metninden elle doğrulama (ham tokenler)

`tokenler()` çıktısı, üç ayrı raporda, değerler → yüzdeler → il adları sırasıyla:

```
2025-07 (s. 13): ['10.863','4.630','3.121','2.532','1.833','1.676','1.521','1.344','1.170','1.094',
                  '23,80%','10,14%','6,84%','5,55%','4,02%','3,67%','3,33%','2,95%','2,56%','2,40%',
                  '0','2.000',…,'12.000',
                  'İSTANBUL','ANKARA','İZMİR','BURSA','ANTALYA','BALIKESİR','MUĞLA','KOCAELİ','BOLU','KONYA']
2025-11 (s. 13): ['14.816','7.716','2.600','2.577','1.728','1.711','1.202','1.156','990','738',
                  '29,47%','15,35%','5,17%','5,13%','3,44%','3,40%','2,39%','2,30%','1,97%','1,47%',
                  '0','2.000',…,'16.000',
                  'İSTANBUL','ANKARA','İZMİR','BURSA','ANTALYA','KOCAELİ','BOLU','BALIKESİR','KONYA','AFYONKARAHİSAR']
2026-10 (s. 16): ['24.654','12.833','4.838','4.239','3.341','2.948','1.847','1.825','1.628','1.336',
                  '29,16%','15,18%','5,72%','5,01%','3,95%','3,49%','2,18%','2,16%','1,93%','1,58%',
                  '0','5.000',…,'25.000',
                  'İSTANBUL','ANKARA','İZMİR','BURSA','ANTALYA','KOCAELİ','BALIKESİR','BOLU','KONYA','KAYSERİ']
```

Elle karşılaştırdığım üç değer (CSV'de de aynı):

| Ay | 5. sıra il | Ham token | CSV `tuketim_mwh` | Ham pay | CSV `pay_yuzde` | Hesap 100×t/toplam |
|---|---|---|---|---|---|---|
| 2025-07 | ANTALYA | `1.833` | 1833 | `4,02%` | 4,02 | 1833 / 45.605,809 = 4,019 |
| 2025-11 | ANTALYA | `1.728` | 1728 | `3,44%` | 3,44 | 1728 / 50.280,930 = 3,437 |
| 2026-10 | ANTALYA | `3.341` | 3341 | `3,95%` | 3,95 | 3341 / 84.547,000 = 3,952 |

Ek olarak 2025-11'de 10. sıra `738` / `1,47%` / `AFYONKARAHİSAR` üçlüsünü ve
2026-10'da 3. sıra `4.838` / `5,72%` / `İZMİR` üçlüsünü gözle doğruladım.

## ANTALYA — her ay sırası, tüketimi ve payı

| Ay | Sıra | Tüketim (MWh) | Pay (%) |
|---:|---:|---:|---:|
| 2025-07 | 5 | 1.833 | 4,02 |
| 2025-08 | 6 | 2.383 | 4,31 |
| 2025-09 | 5 | 1.980 | 4,22 |
| 2025-10 | 5 | 1.754 | 3,70 |
| 2025-11 | 5 | 1.728 | 3,44 |
| 2025-12 | 6 | 1.989 | 3,42 |
| 2026-01 | 5 | 2.166 | 3,60 |
| 2026-02 | 6 | 1.764 | 3,30 |
| 2026-03 | 6 | 2.202 | 3,26 |
| 2026-04 | 5 | 2.210 | 3,59 |
| 2026-05 | 5 | 2.867 | 3,72 |
| 2026-06 | 5 | 3.028 | 4,18 |
| 2026-07 | 5 | 4.329 | 4,81 |
| 2026-08 | 5 | 4.552 | 4,67 |
| 2026-09 | 5 | 3.699 | 4,44 |
| 2026-10 | 5 | 3.341 | 3,95 |

Antalya 16 ayın 12'sinde 5., 4'ünde 6. sırada. En düşük tüketim 1.728 MWh (2025-11),
en yüksek 4.552 MWh (2026-08) — 2,6 kat. Pay aralığı %3,26 (2026-03) – %4,81 (2026-07).
6. sıraya düştüğü dört ayda önüne geçen il: 2025-08 BALIKESİR, 2025-12/2026-02/2026-03 KOCAELİ.

## Veriden çıkan diğer gözlemler (hesaplanmış, yorum değil)

- İlk dört sıra 16 ayın hepsinde aynı: İSTANBUL, ANKARA, İZMİR, BURSA. 5–10. sıralar dönüyor.
- 16 ayda listede toplam 14 il göründü. Her ay bulunanlar: İSTANBUL, ANKARA, İZMİR, BURSA,
  ANTALYA, BALIKESİR, KOCAELİ, BOLU, KONYA. Dönüşümlü girenler: MUĞLA (8 ay),
  KAYSERİ (5), MERSİN / AFYONKARAHİSAR / SAKARYA (birer kez, hep 10. sırada).
- İlk on ilin ülke enerjisindeki toplam payı: %64,25 (2026-08) – %74,70 (2026-02).
- İstanbul'un payı %21,97 (2026-08) – %33,97 (2026-02). Düşüş İstanbul'un tüketimi azaldığı
  için değil, ülke toplamının yaz aylarında hızlı büyümesinden: Temmuz 2026'da İstanbul
  20.602 MWh (Haziran 20.902) ama ülke toplamı 72.530 → 89.946 MWh.

## Notlar, şüpheler, sınırlar

- **Birim:** 16 raporun hepsinde başlık MWh. Brief'teki "bazı raporlarda kWh olabilir" uyarısı
  bu sayfalar için geçerli değil; kWh dönüşümü hiç çalışmadı (betikte var, tetiklenmedi).
- **Yuvarlama eşitliği:** 2025-12'de 5. ve 6. sıranın payı ikisi de %3,42 (İzmir 1.992 MWh,
  Kocaeli 1.989 MWh). Tüketim sırası bozulmuyor, eşitlik yalnız iki ondalıkta. Bu yüzden
  kontrol betiği (b)'de "azalan"ı "eşitliğe izin veren azalan" olarak uyguluyor; tüketimde
  hiç eşitlik yok (kontrol çıktısında NOT satırı yok).
- **Sayfa numarası:** 2025-07 … 2026-07 raporlarında grafik 13. sayfada, 2026-08'den itibaren
  16. sayfada (raporlara sayfa eklenmiş). Betik sayfayı başlıktan buluyor, numaraya bağlı değil.
- **(e) kontrolünün sınırı:** token sırası ile x koordinatı sırası bu grafiklerde aynı; yani (e)
  eşleştirme hatasını tek başına yakalamaz. Eşleştirmeyi asıl garanti eden (h) geometri kontrolü
  ve (c)'nin bağımsız toplam enerjiyle uyuşması. (c) değer↔yüzde hizasını, (b) sıra
  monotonluğunu, (h) etiket↔sütun hizasını ayrı ayrı doğruluyor.
- **Okunamayan değer yok.** Hiçbir hücre boş bırakılmadı, hiçbir değer tahmin edilmedi.
- **Bilinen veri sorunları bu sayfayı etkilemiyor:** YONTEM.md'deki şarj adedi tutarsızlıkları
  (Şubat/Ağustos 2026) ve AC şarj adedi kırılması tüketim/pay verisinde görünmüyor; burada
  kullanılan iki kaynak (ilk on il sayfası ve AC/DC enerji toplamı) her ay birbirini tutuyor.
