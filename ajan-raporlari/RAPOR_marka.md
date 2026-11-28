# RAPOR — marka: işletmeci markaların soket ve tüketim payları

Görev: `BRIEF.md` (marka). Girdi: `veri/ham/2024-06.pdf` … `veri/ham/2026-10.pdf` (29 aylık EPDK raporu).

## Ne yaptım

Her rapordan üç veri kümesi çıkardım:

| | Kaynak (PDF) | Kapsam | Sonuç |
|---|---|---|---|
| (a) | "Şarj Ağı İşletmeci Lisansı Sahiplerinin Soket Sayıları (İlk On …)" yığılmış çubuk grafik | 29 ay × 10 marka | `veri/marka_soket.csv` (290 satır, AC ve DC ayrı) |
| (b) | "Toplam/AC/DC Soket Sayısı Bazında Pazar Payları" pasta grafikleri | 29 ay, her grafikte 3–6 yüzde etiketi | Ayrı dosya yok; **doğrulama** için okundu (aşağıda) |
| (c) | "Şarj İstasyonlarındaki Elektrik Tüketimi (MWh)" + "Tüketim Payları" | 16 ay (2025-07…2026-10), ilk 10 / ilk 20 marka | `veri/marka_tuketim.csv` (220 satır) |

Ayrıca `veri/yogunlasma.csv`: her ay için CR1/CR3/CR5 (soket ve tüketim).

**(b) hakkında brief'in uyarısı doğru çıktı:** pasta grafiklerde marka adı metin olarak yok, yalnız yüzdeler var. Bu yüzden (b)'den marka–yüzde eşlemesi alınamaz; sıralı yüzdeler alındı ve (a)'nın AC/DC ve marka eşlemesini doğrulamak için kullanıldı.

## Yöntem

- **(a) sayılar ve AC/DC ayrımı sıraya güvenmeden yapıldı.** Çubuk grafikte her marka için iki dikdörtgen var (koyu = AC, açık = DC). Sayı etiketleri metin katmanından okunuyor; her sayı, x konumuna en yakın kategoriye ve y konumuna göre AC/DC çubuğuna atanıyor. Yığılmış grafikte DC etiketi her zaman AC etiketinin üstünde olduğu için iki sayılı kategorilerde üstteki DC, alttaki AC alındı. Bu kural, çubuk dikdörtgenlerinin içerme testiyle 279 kategorinin **279'unda** uyuştu.
- **AC=0 durumu.** 11 kategoride tek sayı var (En Yakıt, 2024-06…2025-06). O kategorilerde AC çubuğu hiç yok; CSV'de `soket_ac = 0` yazıldı.
- **Marka adları.** 2026-10 hariç bütün raporlarda çubuk grafiğin marka etiketleri metin değil, vektör eğri (path) olarak çizilmiş; PyMuPDF okuyamıyor. Bu 28 ayın adları sayfa görüntüsünden (150–200 dpi, etiket bandı) **elle okundu** ve `analiz/cikar_marka.py` içindeki `ADLAR` sözlüğüne yazıldı. 2026-10'da etiketler metin; oradan programla okunuyor.
- **Ad birleştirme.** Aynı marka raporlar arasında farklı yazılıyor: `Wat` = `Wat Mobilite`, `Zeplin` = `Zeplin Car Rental`, `SHARZ.NET` = `SharZ.Net`, `BEFULL/Befull` = `Beefull`, `5 Şarj` = `5Sarj`. Tek ada indirgendi (`KANONIK` sözlüğü).
- **(c) tüketim.** 2025-07…2026-04 raporlarında "İlk On Marka", 2026-05'ten itibaren "İlk Yirmi Marka". Değerler grafikte MWh; birim, aylık toplam tüketimle (`veri/ac_dc.csv`) karşılaştırılarak doğrulandı (kWh olsaydı 1000× büyük çıkardı; değil). Pay = marka MWh / ayın toplam tüketimi.

## Oluşturulan dosyalar

Yalnız yeni dosya; mevcut hiçbir dosya değiştirilmedi (`git status`: yalnız `??` satırları).

- `veri/marka_soket.csv` — ay, sira, marka, soket_ac, soket_dc
- `veri/marka_tuketim.csv` — ay, sira, marka, tuketim_mwh, pay_yuzde
- `veri/yogunlasma.csv` — ay, cr1_soket, cr3_soket, cr5_soket, cr1_tuketim, cr3_tuketim, cr5_tuketim
- `analiz/cikar_marka.py` — çıkarma
- `analiz/kontrol_marka.py` — bağımsız kontroller (231 kontrol; hepsi geçerse 0)
- `RAPOR_marka.md` — bu dosya

## Sonuçlar

### Yoğunlaşma (CR) — soket ve tüketim

| Ay | CR1 soket | CR3 soket | CR5 soket | CR1 tüketim | CR3 tüketim | CR5 tüketim |
|---|---|---|---|---|---|---|
| 2024-06 | 19,49 | 33,52 | 40,72 | – | – | – |
| 2025-07 | 14,17 | 27,83 | 37,17 | 27,03 | 53,88 | 63,51 |
| 2026-01 | 12,96 | 26,60 | 37,17 | 20,70 | 44,96 | 53,76 |
| 2026-10 | 11,24 | 25,45 | 34,47 | 22,14 | 43,46 | 52,66 |

- **Soket tarafı yavaş ama istikrarlı dağılıyor:** CR1 19,5 → 11,2 (−8,3 puan), CR3 33,5 → 25,5 (−8,1), CR5 40,7 → 34,5 (−6,3). Düşüşün çoğu 2025 yılında; 2026'da tempo yavaşladı (CR3 son 12 ayda 27,24 → 25,45, ~1,8 puan).
- **Tüketim tarafı soketten çok daha yoğun:** Ekim 2026'da ilk 3 marka enerjinin %43,5'ini, ilk 5'i %52,7'sini geçiriyor; sokette aynı sayılar %25,5 ve %34,5. Fark, enerjinin DC'de toplanmasından geliyor (README bulgusu 2): 2026-10'da DC soketlerin %16,0'ı Trugo'da.
- **Tüketim yoğunlaşması da azalıyor:** CR3 53,9 → 43,5 (−10,4 puan). 2026-02 ve 2026-04'te CR3 %40'a kadar indi, yaz aylarında (Temmuz–Ağustos) %46–47'ye geri çıktı — mevsimsel bir salınım var, tek yönlü bir düşüş değil.

### En büyük 3 marka: soket

| Ay | 1 | 2 | 3 | İlk 3 toplam |
|---|---|---|---|---|
| 2024-06 | Zes %19,49 (3.162 AC / 748 DC) | Eşarj %8,59 (362 / 1.361) | Voltrun %5,45 (973 / 120) | %33,52 |
| 2025-06 | Zes %14,78 (3.019 / 1.628) | Eşarj %7,17 (404 / 1.850) | Trugo %6,66 (316 / 1.779) | %28,62 |
| 2025-09 | Zes %14,20 (3.084 / 1.887) | Trugo %6,99 (429 / 2.018) | Eşarj %6,71 (430 / 1.918) | %27,90 |
| 2026-10 | Zes %11,24 (2.861 / 2.726) | Trugo %8,64 (831 / 3.461) | Voltrun %5,57 (2.511 / 258) | %25,45 |

- **Zes liderliği koruyor ama eriyor:** 19,5 → 11,2 puan. Zes'in soket sayısı arttı (3.910 → 5.587); payı düştü çünkü pazar 20.065 → 49.703 sokete çıktı.
- **Trugo ikinci sıraya yükseldi** (2025-09'da Eşarj'ı geçti) ve büyümesi tamamen DC: Ekim 2026'da 831 AC'ye karşı 3.461 DC. Trugo DC soketlerin %16,0'ına sahip; Zes'in AC payı %10,2.
- **Eşarj ilk 3'ten çıktı** (2026-10: %4,20, 4. sıra). Voltrun yerini korudu ama AC ağırlıklı (2.511 AC / 258 DC) ve büyümesi pazarın altında.

### En büyük 3 marka: tüketim

| Ay | 1 | 2 | 3 | İlk 3 toplam |
|---|---|---|---|---|
| 2025-07 | Trugo %27,03 (12.328 MWh) | Zes %17,30 (7.889) | Eşarj %9,55 (4.354) | %53,88 |
| 2025-12 | Trugo %21,41 (12.470) | Zes %16,48 (9.597) | Eşarj %7,90 (4.603) | %45,79 |
| 2026-06 | Trugo %20,40 (14.796) | Zes %16,36 (11.864) | Eşarj %7,33 (5.320) | %44,09 |
| 2026-10 | Trugo %22,14 (18.718) | Zes %15,19 (12.846) | Eşarj %6,13 (5.184) | %43,46 |

- Sıralama 16 ay boyunca **hiç değişmedi**: Trugo, Zes, Eşarj.
- Trugo'nun payı %27,0 → %22,1; en düşük %17,1 (2026-02), en yüksek %23,5 (2026-08). Zes %17,3 → %15,2; Eşarj %9,6 → %6,1.
- **Soket ve tüketim sıralaması farklı:** sokette Zes birinci, tüketimde Trugo birinci ve arayı açıyor (22,1'ye karşı 15,2). Bu, DC ağırlıklı filo ile AC ağırlıklı yaygın ağın farkı.

### HHI

Yalnız ilk 10 (soket) / ilk 20 (tüketim) marka bilindiği için HHI **tam hesaplanamaz**. Bilinen payların kareleri toplamı bir **alt sınırdır**:

- Soket: 2024-06 ≈ 526 → 2026-10 ≈ 314 (ilk 10 marka pazarın %34,5'i).
- Tüketim: 2025-07 ≈ 1205 → 2026-10 ≈ 875 (ilk 20 marka pazarın %82,3'ü).

EPDK raporun 6. sayfasında kendi HHI grafiğini yayımlıyor; buradaki alt sınırlar onunla doğrudan karşılaştırılamaz (EPDK tüm markaları kullanıyor, grafikte veri etiketi yok).

## Kontrol betiğinin gerçek çıktısı

`python -I -X utf8 analiz/kontrol_marka.py` → çıkış kodu 0.

```
1) Dosya bütünlüğü
  OK   soket: 29 ay
  OK   soket: aylar 2024-06…2026-10
  OK   soket: her ay 10 marka
  OK   tüketim: 16 ay (2025-07…2026-10)
2) Soket tablosu: toplamlar (veri/aylik.csv ile)
3) (b) yazılı pazar payları ↔ CSV'den hesaplanan paylar
  OK   2024-06 Toplam payları (sıralı)
  OK   2024-07 Toplam payları (sıralı)
  OK   2024-08 Toplam payları (sıralı)
  OK   2024-09 Toplam payları (sıralı)
  OK   2024-10 Toplam payları (sıralı)
  OK   2024-11 Toplam payları (sıralı)
  OK   2024-12 Toplam payları (sıralı)
  OK   2025-01 Toplam payları (sıralı)
  OK   2025-02 Toplam payları (sıralı)
  OK   2025-03 Toplam payları (sıralı)
  OK   2025-04 Toplam payları (sıralı)
  OK   2025-05 Toplam payları (sıralı)
  OK   2025-06 Toplam payları (sıralı)
  OK   2025-07 Toplam payları (sıralı)
  OK   2025-08 Toplam payları (sıralı)
  OK   2025-09 Toplam payları (sıralı)
  OK   2025-10 Toplam payları (sıralı)
  OK   2025-11 Toplam payları (sıralı)
  OK   2025-12 Toplam payları (sıralı)
  OK   2026-01 Toplam payları (sıralı)
  OK   2026-02 Toplam payları (sıralı)
  OK   2026-03 Toplam payları (sıralı)
  OK   2026-04 Toplam payları (sıralı)
  OK   2026-05 Toplam payları (sıralı)
  OK   2026-06 Toplam payları (sıralı)
  OK   2026-07 Toplam payları (sıralı)
  OK   2026-08 Toplam payları (sıralı)
  OK   2026-09 Toplam payları (sıralı)
  OK   2026-10 Toplam payları (sıralı)
4) (c) tüketim: yazılı paylar ve toplam
  OK   2025-07 tüketim azalan
  OK   2025-07 tüketim ≤ toplam
  OK   2025-07 tüketim payları
  OK   2025-08 tüketim azalan
  OK   2025-08 tüketim ≤ toplam
  OK   2025-08 tüketim payları
  OK   2025-09 tüketim azalan
  OK   2025-09 tüketim ≤ toplam
  OK   2025-09 tüketim payları
  OK   2025-10 tüketim azalan
  OK   2025-10 tüketim ≤ toplam
  OK   2025-10 tüketim payları
  OK   2025-11 tüketim azalan
  OK   2025-11 tüketim ≤ toplam
  OK   2025-11 tüketim payları
  OK   2025-12 tüketim azalan
  OK   2025-12 tüketim ≤ toplam
  OK   2025-12 tüketim payları
  OK   2026-01 tüketim azalan
  OK   2026-01 tüketim ≤ toplam
  OK   2026-01 tüketim payları
  OK   2026-02 tüketim azalan
  OK   2026-02 tüketim ≤ toplam
  OK   2026-02 tüketim payları
  OK   2026-03 tüketim azalan
  OK   2026-03 tüketim ≤ toplam
  OK   2026-03 tüketim payları
  OK   2026-04 tüketim azalan
  OK   2026-04 tüketim ≤ toplam
  OK   2026-04 tüketim payları
  OK   2026-05 tüketim azalan
  OK   2026-05 tüketim ≤ toplam
  OK   2026-05 tüketim payları
  OK   2026-06 tüketim azalan
  OK   2026-06 tüketim ≤ toplam
  OK   2026-06 tüketim payları
  OK   2026-07 tüketim azalan
  OK   2026-07 tüketim ≤ toplam
  OK   2026-07 tüketim payları
  OK   2026-08 tüketim azalan
  OK   2026-08 tüketim ≤ toplam
  OK   2026-08 tüketim payları
  OK   2026-09 tüketim azalan
  OK   2026-09 tüketim ≤ toplam
  OK   2026-09 tüketim payları
  OK   2026-10 tüketim azalan
  OK   2026-10 tüketim ≤ toplam
  OK   2026-10 tüketim payları
5) Yoğunlaşma (CR) yeniden hesaplandı
  OK   2024-06 cr1_soket
  OK   2024-06 cr3_soket
  OK   2024-06 cr5_soket
  OK   2024-07 cr1_soket
  OK   2024-07 cr3_soket
  OK   2024-07 cr5_soket
  OK   2024-08 cr1_soket
  OK   2024-08 cr3_soket
  OK   2024-08 cr5_soket
  OK   2024-09 cr1_soket
  OK   2024-09 cr3_soket
  OK   2024-09 cr5_soket
  OK   2024-10 cr1_soket
  OK   2024-10 cr3_soket
  OK   2024-10 cr5_soket
  OK   2024-11 cr1_soket
  OK   2024-11 cr3_soket
  OK   2024-11 cr5_soket
  OK   2024-12 cr1_soket
  OK   2024-12 cr3_soket
  OK   2024-12 cr5_soket
  OK   2025-01 cr1_soket
  OK   2025-01 cr3_soket
  OK   2025-01 cr5_soket
  OK   2025-02 cr1_soket
  OK   2025-02 cr3_soket
  OK   2025-02 cr5_soket
  OK   2025-03 cr1_soket
  OK   2025-03 cr3_soket
  OK   2025-03 cr5_soket
  OK   2025-04 cr1_soket
  OK   2025-04 cr3_soket
  OK   2025-04 cr5_soket
  OK   2025-05 cr1_soket
  OK   2025-05 cr3_soket
  OK   2025-05 cr5_soket
  OK   2025-06 cr1_soket
  OK   2025-06 cr3_soket
  OK   2025-06 cr5_soket
  OK   2025-07 cr1_soket
  OK   2025-07 cr3_soket
  OK   2025-07 cr5_soket
  OK   2025-07 cr1_tuketim
  OK   2025-07 cr3_tuketim
  OK   2025-07 cr5_tuketim
  OK   2025-08 cr1_soket
  OK   2025-08 cr3_soket
  OK   2025-08 cr5_soket
  OK   2025-08 cr1_tuketim
  OK   2025-08 cr3_tuketim
  OK   2025-08 cr5_tuketim
  OK   2025-09 cr1_soket
  OK   2025-09 cr3_soket
  OK   2025-09 cr5_soket
  OK   2025-09 cr1_tuketim
  OK   2025-09 cr3_tuketim
  OK   2025-09 cr5_tuketim
  OK   2025-10 cr1_soket
  OK   2025-10 cr3_soket
  OK   2025-10 cr5_soket
  OK   2025-10 cr1_tuketim
  OK   2025-10 cr3_tuketim
  OK   2025-10 cr5_tuketim
  OK   2025-11 cr1_soket
  OK   2025-11 cr3_soket
  OK   2025-11 cr5_soket
  OK   2025-11 cr1_tuketim
  OK   2025-11 cr3_tuketim
  OK   2025-11 cr5_tuketim
  OK   2025-12 cr1_soket
  OK   2025-12 cr3_soket
  OK   2025-12 cr5_soket
  OK   2025-12 cr1_tuketim
  OK   2025-12 cr3_tuketim
  OK   2025-12 cr5_tuketim
  OK   2026-01 cr1_soket
  OK   2026-01 cr3_soket
  OK   2026-01 cr5_soket
  OK   2026-01 cr1_tuketim
  OK   2026-01 cr3_tuketim
  OK   2026-01 cr5_tuketim
  OK   2026-02 cr1_soket
  OK   2026-02 cr3_soket
  OK   2026-02 cr5_soket
  OK   2026-02 cr1_tuketim
  OK   2026-02 cr3_tuketim
  OK   2026-02 cr5_tuketim
  OK   2026-03 cr1_soket
  OK   2026-03 cr3_soket
  OK   2026-03 cr5_soket
  OK   2026-03 cr1_tuketim
  OK   2026-03 cr3_tuketim
  OK   2026-03 cr5_tuketim
  OK   2026-04 cr1_soket
  OK   2026-04 cr3_soket
  OK   2026-04 cr5_soket
  OK   2026-04 cr1_tuketim
  OK   2026-04 cr3_tuketim
  OK   2026-04 cr5_tuketim
  OK   2026-05 cr1_soket
  OK   2026-05 cr3_soket
  OK   2026-05 cr5_soket
  OK   2026-05 cr1_tuketim
  OK   2026-05 cr3_tuketim
  OK   2026-05 cr5_tuketim
  OK   2026-06 cr1_soket
  OK   2026-06 cr3_soket
  OK   2026-06 cr5_soket
  OK   2026-06 cr1_tuketim
  OK   2026-06 cr3_tuketim
  OK   2026-06 cr5_tuketim
  OK   2026-07 cr1_soket
  OK   2026-07 cr3_soket
  OK   2026-07 cr5_soket
  OK   2026-07 cr1_tuketim
  OK   2026-07 cr3_tuketim
  OK   2026-07 cr5_tuketim
  OK   2026-08 cr1_soket
  OK   2026-08 cr3_soket
  OK   2026-08 cr5_soket
  OK   2026-08 cr1_tuketim
  OK   2026-08 cr3_tuketim
  OK   2026-08 cr5_tuketim
  OK   2026-09 cr1_soket
  OK   2026-09 cr3_soket
  OK   2026-09 cr5_soket
  OK   2026-09 cr1_tuketim
  OK   2026-09 cr3_tuketim
  OK   2026-09 cr5_tuketim
  OK   2026-10 cr1_soket
  OK   2026-10 cr3_soket
  OK   2026-10 cr5_soket
  OK   2026-10 cr1_tuketim
  OK   2026-10 cr3_tuketim
  OK   2026-10 cr5_tuketim
6) Elle doğrulama: ham tokenler
   2026-10 soket grafiği sayı tokenleri (ilk 12): ['2861', '831', '2511', '1281', '298', '1510', '681', '1288', '561', '212', '2726', '3461']
  OK   2026-10 Zes = 2861/2726
   2026-10 tüketim grafiği sayı tokenleri (ilk 8): ['18.718', '12.846', '5.184', '3.946', '3.825', '3.670', '2.879', '2.668']
  OK   2026-10 Trugo = 18.718 MWh
  OK   2026-10 etiket metni: Zes
  OK   2026-10 etiket metni: Trugo
  OK   2026-10 etiket metni: Voltrun
  OK   2026-10 etiket metni: Wat
  OK   2026-10 etiket metni: Eşarj
  OK   2026-10 etiket metni: Zeplin
  OK   2026-10 etiket metni: Otopriz
  OK   2026-10 etiket metni: Oncharge
  OK   2026-10 etiket metni: Astor
  OK   2026-10 etiket metni: Eka
  OK   2026-10 çok kelimeli adlar
   2025-01 soket grafiği sayı tokenleri (ilk 12): ['3140', '357', '1436', '152', '217', '115', '381', '98', '310', '1209', '1635', '156']
  OK   2025-01 Zes = 3140/1209
   2025-08 tüketim grafiği sayı tokenleri (ilk 4): ['13.486', '11.491', '4.467', '2.681']
  OK   2025-08 Trugo = 13.486 MWh

Bilgi: AC/DC pasta grafiklerinde eşleşmeyen yazılı değerler
   (pasta tüm markaları sıralar; ilk on toplam markada olmayan bir marka
    ya da EPDK'nın etiketi gizlediği bir dilim olabilir)
   2025-06 AC: [2.1] (hesaplanan en küçük pay 0.0)
   2025-08 DC: [3.6] (hesaplanan en küçük pay 0.7)
   2025-12 DC: [3.5] (hesaplanan en küçük pay 0.9)
   2026-01 DC: [3.5] (hesaplanan en küçük pay 1.0)

0 hata / 231 kontrol
```

Kontroller ne yapıyor:

1. Dosya bütünlüğü: 29 ay, aylar bitişik, her ay 10 marka; tüketimde 16 ay.
2. Her ay ilk 10 markanın AC, DC ve toplam soketi `veri/aylik.csv` toplamlarını aşmıyor.
3. **(b) doğrulaması:** Toplam pay pasta grafiğinde yazılı yüzdeler, CSV'den hesaplanan marka paylarıyla **sıra sıra** karşılaştırılıyor — 29 ayın 29'unda tutuyor. AC/DC pasta grafikleri tüm markaları sıraladığı için (ilk on toplam listesinde olmayan marka da olabilir) yalnız yazılı en büyük iki değerin hesaplanan paylarda karşılığı aranıyor; 29 ayın hepsinde bulunuyor.
4. **(c) doğrulaması:** Her markanın hesaplanan tüketim payı, tüketim payı sayfasında yazılı yüzdeyle karşılaştırılıyor (16 ayın 16'sında tolerans içinde); tüketim değerleri azalan; toplam, ayın toplam tüketimini aşmıyor.
5. CR kolonları CSV'lerden yeniden hesaplanıp karşılaştırılıyor (87 kontrol).
6. Elle doğrulama (aşağıda).

## Elle doğrulanan örnekler (ham tokenler)

1. **2026-10, soket grafiği.** Sayfa metnindeki sayı tokenleri (ilk 12):
   `['2861', '831', '2511', '1281', '298', '1510', '681', '1288', '561', '212', '2726', '3461']`
   İlk 10'u AC dizisi, sonrakiler DC. CSV: `2026-10,1,Zes,2861,2726`; `2026-10,2,Trugo,831,3461`. Ayrıca bu ay etiketler metin olduğu için marka adları da PDF'ten doğrulandı ("Zes, Trugo, Voltrun, Wat, Eşarj, Zeplin Car Rental, Otopriz, Eka Enerji, Oncharge, Astor").
2. **2025-01, soket grafiği.** Tokenler (ilk 12):
   `['3140', '357', '1436', '152', '217', '115', '381', '98', '310', '1209', '1635', '156']`
   CSV: `2025-01,1,Zes,3140,1209`; `2025-01,2,Eşarj,357,1635`. (Bu ay AC dizisinde 9 sayı var; En Yakıt'ın AC çubuğu yok.)
3. **2026-10, tüketim grafiği.** Tokenler (ilk 8):
   `['18.718', '12.846', '5.184', '3.946', '3.825', '3.670', '2.879', '2.668']`
   CSV: `2026-10,1,Trugo,18718.0,22.14`. Rapordaki yazılı pay %22,14; 18.718 / 84.548 = %22,14.
4. **2025-08, tüketim grafiği.** Tokenler (ilk 4): `['13.486', '11.491', '4.467', '2.681']`
   CSV: `2025-08,1,Trugo,13486.0,24.38`; rapordaki yazılı pay %24,38.

## Okuyamadığım / emin olmadığım şeyler

- **Marka adları (28 ay) elle okundu.** Etiketler vektör eğri olduğu için metinden alınamadı; sayfa görüntüsünden okudum. Okuma hatası riski sıfır değil. Dolaylı kanıtlar: (i) her markanın soket serisi 29 ay boyunca düzgün ve sıçramasız; (ii) 2026-10 adları (metin) ve tüketim grafiklerinin metin adları okuduklarımla tutarlı; (iii) (b) Toplam payları 29/29 ay marka sırasını doğruluyor. Buna rağmen tek tek adlar için PDF görüntüsü esastır.
- **2026-08 AC pasta grafiğinde bir etiket eksik.** Grafikte 4 yüzde var (11,0 / 8,8 / 4,6 / 4,2) ama 5,0%'lik bir dilim de var (Zeplin Car Rental, 1.342 AC = %4,96). EPDK etiketi gizlemiş; bizim verimizde değer duruyor. Kontrol bu yüzden AC/DC için "yazılı en büyük iki değer" kuralıyla yapıldı.
- **AC/DC pasta grafiklerinin kapsamı belirsiz.** Bu grafikler ilk on toplam markayla sınırlı değil; tüm markaları sıralıyor. Bu yüzden yazılı bazı yüzdeler (2025-06 AC %2,1; 2025-08 DC %3,6; 2025-12 DC %3,5; 2026-01 DC %3,5) bizim ilk-10 listemizde karşılık bulmuyor — muhtemelen ilk 10 toplam marka içinde olmayan markalar. Bu değerler CSV'ye alınmadı, yalnız bilgi olarak yazıldı.
- **`Befull` yazımı.** 2026-05 tüketim grafiğinde marka "Befull" yazıyor; aynı marka başka raporlarda "Beefull". Aynı marka kabul edip birleştirdim — bu bir varsayım.
- **En Yakıt AC = 0.** 11 ayda En Yakıt'ın AC çubuğu hiç yok; AC'yi 0 yazdım. Grafikte çubuk olmaması "AC soketi yok" demek; raporda ayrı bir not yok.
- **(b) yüzdelerinde marka adı yok** (brief'in öngördüğü gibi). Marka–yüzde eşlemesi yalnız (a) ve (c) için var.
- **Tüketim kapsamı 2026-05'te değişiyor** (ilk 10 → ilk 20 marka). Bu yüzden "ilk 20'nin toplam payı" serisi 2026-05'te sıçrıyor (%66 → %83); CR1/CR3/CR5 bu değişimden etkilenmiyor.
- **HHI hesaplanamıyor**, yalnız alt sınır verildi (yukarıda).
- 2025-07 raporunun tüketim payı sayfasının başlığı farklı; pay yüzdeleri bir sonraki sayfadan alındı ve doğrulandı (27,03 / 17,30 / 9,55 …).

## Veri kalitesi notları

- EPDK, marka tablosunu "İlk On Şirket" (2024-06…2024-08) ve "İlk On Marka" (sonrası) başlıklarıyla veriyor; içerik aynı.
- 2024-06'dan 2026-10'a ilk 10 listesinde 15 farklı marka geçiyor; tüketim listelerinde 21 marka (birleşim 23).
- Soket tarafında ilk 10 marka pazarın yalnız ~%35'ini temsil ediyor; tüketimde ilk 20 marka ~%82'sini. İki serinin CR'lerini karşılaştırırken bu kapsam farkı akılda tutulmalı.
