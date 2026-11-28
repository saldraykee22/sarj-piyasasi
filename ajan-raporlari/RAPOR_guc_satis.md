# RAPOR — güç sınıfına göre soket dağılımı ve aylık EA satışı

Tarih: 2026-11-28 · Worktree: `C:\sarj-wt-guc-satis`

## Ne yaptım

- **Amaç 1.** 2026-10 raporunun 6. sayfasındaki ("s.5" indeksli) *Güçlerine Göre Şarj Noktası
  Dağılımı* grafiğini okudum: 2023 Ç4 – 2026 Ç3, 12 çeyrek × 5 sınıf = 60 değer.
- **Amaç 2.** 2026-10 raporunun 4. sayfasındaki ("s.3" indeksli) *Aylık EA Satış Adedi* grafiğini
  okudum: 2023-06 – 2026-10, 41 ay.
- Güç grafiği 26 raporda var (2024-09 … 2026-10); 2024-06, 2024-07 ve 2024-08 raporlarında bu
  grafik yok. EA satış grafiği de aynı 26 raporda var. İkisini de raporlar arasında çapraz
  kontrol ettim.

### Sınıf atamasını neye dayandırdım

Sayfa 5'teki sayı etiketlerinin metin sırası seri sırasına göre değil, PDF'in çizim sırasına
göre geliyor (2026-10'da ilk 24 sayı 1-11 ve 12-22 serileri bitişik). Bu yüzden sıraya
güvenmedim; üç bağımsız işaret kullandım:

1. **Renk.** Lejanttaki beş renk karesi soldan sağa okunur; sıra sınıf sırasıdır. 2026-10'da
   lejant metinleri de bu sırayı doğruluyor: `1kW-11kW, 12kW-22kW, 23kW-50kW, 51kW-150kW, 151kW+`.
2. **Katman.** Grafikteki beş dolu alan katmanı bbox'larının alt kenarına göre alttan üste
   sıralanır; renk eşleşmesi her katmanın sınıfını verir. 26 raporun **26'sında** lejant renk
   sırası ile katman sırası birebir aynı çıktı (kontrol betiği).
3. **Geometri.** Her çeyreğin beş etiketi y konumuna göre alttan üste dizilir; sonra eksen
   kalibrasyonuyla her etiketin y'si, kendi sınıfının kümülatif bant merkeziyle karşılaştırılır.
   26 raporda en büyük sapma **0,69 piksel**; yani etiketler gerçekten o katmanların içinde.

Bunlara ek olarak toplam ve AC/DC kısıtları aşağıda ayrıca raporlanıyor. Sınıf ataması bu
kısıtlara değil renk + geometriye dayanıyor; kısıtlar yalnızca çapraz kanıt olarak kullanıldı.

### EA satışını neye dayandırdım

Grafikteki sayı etiketleri soldan sağa aylara karşılık geliyor; son etiket rapor ayı. 2026-10'da
x ekseninde 41 ay etiketi var (06 … 10, yıllar 2023–2026) ve 41 veri etiketi okundu. Etiketlerin
y konumu değerle doğrusal: doğru uydurmasının artığı **0,032 piksel**. Yani değerler ile
konumları tutarlı.

## Oluşturduğum dosyalar

| Dosya | İçerik |
|---|---|
| `analiz/cikar_guc_satis.py` | İki grafiği 2026-10 PDF'inden okur, iki CSV yazar |
| `analiz/kontrol_guc_satis.py` | 29 kontrol; biri kalırsa çıkış kodu 1 |
| `veri/guc_sinifi.csv` | 60 satır: `ceyrek,sinif,soket` (2023-Q4 … 2026-Q3) |
| `veri/ea_satis.csv` | 41 satır: `ay,satis` (2023-06 … 2026-10) |
| `RAPOR_guc_satis.md` | Bu rapor |

Var olan hiçbir dosya değiştirilmedi (`git status`: yalnız yeni dosyalar). Çeyrek etiketi
`2023-Q4` biçiminde; PDF'te `2023 Ç4` yazıyor. Sınıf adları lejanttaki metnin aynısı.

## Hangi kısıt tutuyor, hangisi tutmuyor

Beş sınıfın toplamı ile `veri/aylik.csv` soket_toplam (çeyrek sonu ayı) karşılaştırması:

| Çeyrek | Sınıf toplamı | soket_toplam | Fark | AC (1+2) | soket_ac | Fark | DC (3+4+5) | soket_dc | Fark |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023-Q4 | 12.034 | 11.812 | **+222** | 8.441 | 8.320 | **+121** | 3.593 | 3.492 | **+101** |
| 2024-Q1 | 16.436 | 16.540 | **−104** | 11.011 | 11.086 | **−75** | 5.425 | 5.454 | **−29** |
| 2024-Q2 | 19.700 | 20.065 | **−365** | 12.592 | 12.755 | **−163** | 7.108 | 7.310 | **−202** |
| 2024-Q3 | 24.023 | 23.377 | **+646** | 15.186 | 14.543 | **+643** | 8.837 | 8.834 | **+3** |
| 2024-Q4 | 26.043 | 26.046 | −3 | 15.694 | 15.714 | −20 | 10.349 | 10.332 | +17 |
| 2025-Q1 | 28.717 | 28.717 | **0** | 16.881 | 16.900 | −19 | 11.836 | 11.817 | +19 |
| 2025-Q2 | 31.433 | 31.433 | **0** | 18.129 | 18.143 | −14 | 13.304 | 13.290 | +14 |
| 2025-Q3 | 35.001 | 35.002 | −1 | 19.981 | 19.992 | −11 | 15.020 | 15.010 | +10 |
| 2025-Q4 | 38.808 | 38.808 | **0** | 21.989 | 22.095 | **−106** | 16.819 | 16.713 | **+106** |
| 2026-Q1 | 41.938 | 41.938 | **0** | 23.777 | 23.900 | **−123** | 18.161 | 18.038 | **+123** |
| 2026-Q2 | 45.141 | 45.097 | **+44** | 25.302 | 25.434 | **−132** | 19.839 | 19.663 | **+176** |
| 2026-Q3 | 49.015 | 48.971 | **+44** | 27.498 | 27.664 | **−166** | 21.517 | 21.307 | **+210** |

**Sonuç, dürüst haliyle:**

- **Toplam kısıtı 12 çeyreğin yalnız 4'ünde birebir tutuyor** (2025-Q1, Q2, Q4, 2026-Q1).
  İki çeyrekte fark ±3 veya daha az (2024-Q4, 2025-Q3). Altı çeyrekte fark −365 … +646
  (toplamın −1,8 … +2,8'i). Yani EPDK'nın kendi grafiği kendi soket toplamıyla 12 çeyreğin
  6'sında uyuşmuyor; hiçbir değer zorla eşitlenmedi.
- **AC/DC kısıtı birebir hiçbir çeyrekte tutmuyor.** 2025-Q4 ve 2026-Q1'de toplam tam
  tutarken AC −106/−123, DC +106/+123: aynı toplam, sınıf grafiğinde farklı AC/DC ayrımıyla
  dağıtılmış. 2026-Q3'te AC 166 eksik, DC 210 fazla (toplam +44). Sınıf sınırı (22/23 kW) ile
  AC/DC tanımı aynı şeyi kastetmiyor olabilir; raporlarda bunun açıklaması yok.

Sınıf ataması bu kısıtlara dayanmadığı için yukarıdaki uyuşmazlıklar çıkarımı bozmuyor:
renk ve geometri kanıtı her raporda tutarlı, etiketler kendi bantlarının içinde.

## Raporlar arası çapraz kontrol: veri revizyonları

Aynı çeyrek birden fazla raporda geçiyor (grafik 12 çeyrek geriye bakıyor). 26 raporun tamamı
okundu. İki güç serisi revizyonu ve bir EA revizyonu bulundu; CSV'de **her zaman en güncel
raporun (2026-10) değeri** kullanıldı.

**1) 12–22 kW serisi, 2023-Q3 … 2024-Q3.** 2024-09, 2024-10 ve 2024-11 raporları eski değerleri
gösteriyor; 2024-12 raporunda seri revize edilmiş. Ham kanıt: 2024-09 s.5 etiketleri
`622 812 1.538 1.998 2.883 5.754 6.997 9.036 …`, 2024-12 s.5 etiketleri
`622 812 1.538 1.998 2.883 3.009 5.671 7.629 9.473 …`.

| Çeyrek | Eski (2024-09…11) | Yeni (2024-12'den sonra) | Fark |
|---|---:|---:|---:|
| 2023-Q3 | 5.754 | 5.671 | −83 |
| 2023-Q4 | 6.997 | 7.629 | +632 |
| 2024-Q1 | 9.036 | 9.473 | +437 |
| 2024-Q2 | 10.375 | 10.594 | +219 |
| 2024-Q3 | 11.723 | 12.303 | +580 |

**2) 2026-Q2, üç sınıf.** 2026-06, 2026-07 ve 2026-08 raporlarında eski; 2026-09'da revize:

| Sınıf | Eski (2026-06…08) | Yeni (2026-09, 2026-10) | Fark |
|---|---:|---:|---:|
| 1kW-11kW | 5.823 | 5.826 | +3 |
| 12kW-22kW | 19.456 | 19.476 | +20 |
| 151kW+ | 9.327 | 9.348 | +21 |

Diğer üç sınıf (23-50, 51-150) ve diğer tüm çeyrekler 26 raporda birebir aynı.

**3) EA satışı, 2025-08.** 2025-08 raporu Ağustos 2025 için **18.993** diyor; 2025-09 ve sonraki
raporlar **18.908** diyor. CSV'de 18.908 var. Bunun dışında 26 raporun rakam akışı birebir aynı
(bitişik yazılmış etiketler dahil; akış karşılaştırması karakter karakter yapıldı).

**Not — 2023-Q3:** Yalnız 2024-09 … 2025-11 raporlarında görünüyor (622 / 5.671 / 262 / 1.324 /
719; 12-22 kW eski raporlarda 5.754). 2026-10 grafiği 2023-Q4'te başladığı için CSV'ye alınmadı.

## EA satışı ile stok farkı

`veri/aylik.csv` sütunu `ea_sayisi` ay sonu stoktur; farkı satışla aynı şey değildir (kayıt,
silme, geçmiş revizyonu). Yine de yan yana:

| Ay | Satış | EA stoğu | Stok farkı | Satış − fark |
|---|---:|---:|---:|---:|
| 2023-06 | 2.999 | 27.476 | – | – |
| 2023-07 | 5.355 | 32.776 | 5.300 | +55 |
| 2023-08 | 8.658 | 41.393 | 8.617 | +41 |
| 2023-09 | 9.889 | 51.219 | 9.826 | +63 |
| 2023-10 | 8.412 | 60.216 | 8.997 | **−585** |
| 2023-11 | 10.449 | 70.650 | 10.434 | +15 |
| 2023-12 | 10.181 | 80.826 | 10.176 | +5 |
| 2024-01 | 8.026 | 88.844 | 8.018 | +8 |
| 2024-02 | 5.136 | 93.973 | 5.129 | +7 |
| 2024-03 | 6.843 | 100.809 | 6.836 | +7 |
| 2024-04 | 5.921 | 106.736 | 5.927 | −6 |
| 2024-05 | 8.700 | 115.431 | 8.695 | +5 |
| 2024-06 | 8.551 | 123.977 | 8.546 | +5 |
| 2024-07 | 8.653 | 132.600 | 8.623 | +30 |
| 2024-08 | 5.844 | 138.429 | 5.829 | +15 |
| 2024-09 | 8.548 | 146.965 | 8.536 | +12 |
| 2024-10 | 8.363 | 155.319 | 8.354 | +9 |
| 2024-11 | 12.214 | 167.519 | 12.200 | +14 |
| 2024-12 | 18.010 | 185.513 | 17.994 | +16 |
| 2025-01 | 12.496 | 198.002 | 12.489 | +7 |
| 2025-02 | 9.997 | 207.989 | 9.987 | +10 |
| 2025-03 | 12.274 | 220.258 | 12.269 | +5 |
| 2025-04 | 11.230 | 231.474 | 11.216 | +14 |
| 2025-05 | 15.884 | 247.344 | 15.870 | +14 |
| 2025-06 | 20.729 | 268.057 | 20.713 | +16 |
| 2025-07 | 23.752 | 291.775 | 23.718 | +34 |
| 2025-08 | 18.908 | 310.668 | 18.893 | +15 |
| 2025-09 | 11.053 | 321.710 | 11.042 | +11 |
| 2025-10 | 13.049 | 334.768 | 13.058 | −9 |
| 2025-11 | 17.088 | 351.836 | 17.068 | +20 |
| 2025-12 | 21.898 | 373.733 | 21.897 | +1 |
| 2026-01 | 15.415 | 389.134 | 15.401 | +14 |
| 2026-02 | 11.082 | 399.043 | 9.909 | **+1.173** |
| 2026-03 | 14.654 | 411.796 | 12.753 | **+1.901** |
| 2026-04 | 16.600 | 427.486 | 15.690 | **+910** |
| 2026-05 | 13.458 | 440.327 | 12.841 | **+617** |
| 2026-06 | 10.863 | 450.038 | 9.711 | **+1.152** |
| 2026-07 | 15.497 | 464.873 | 14.835 | **+662** |
| 2026-08 | 12.613 | 476.934 | 12.061 | **+552** |
| 2026-09 | 15.319 | 491.492 | 14.558 | **+761** |
| 2026-10 | 15.484 | 506.372 | 14.880 | **+604** |

Gözlem: Ocak 2026'ya kadar satış ile stok farkı çoğu ayda ±65 içinde (tek istisna 2023-10:
−585). **Şubat 2026'dan itibaren stok, bildirilen satıştan ayda 550–1.900 fazla artıyor.** Bu
veride neden olduğu yazmıyor; satış tanımı, stok kaynağı veya geçmiş revizyonu olabilir —
kanıtım yok, yorum yapmıyorum. (YONTEM.md, Mayıs 2026'dan itibaren EPDK'nın TÜİK MEDAS
veritabanını kullandığını not ediyor; kırılma Şubat'ta başlıyor, birebir örtüşmüyor.)

## Elle doğrulama (ham tokenler)

**1) 2026-10 s.5, `51kW-150kW` serisi = 2.069 … 10.320; son değer 2026-Q3 = 10.320.**
PDF metninden ham etiket dizisi (ilk 12 ve 13–24):

```
812 1.538 1.998 2.883 3.009 3.400 3.748 4.139 4.644 5.352 5.826 6.717      <- 1kW-11kW
2.069 3.040 4.008 4.913 5.743 6.297 6.950 7.808 8.605 9.133 9.675 10.320   <- 51kW-150kW
```

CSV satırı: `2026-Q3,51kW-150kW,10320`. Etiketin y konumu da 2026-Q3'ün dördüncü katmanının
band merkezinde (geometri kontrolü).

**2) 2026-10 s.3, son dört ay: 2026-07 … 2026-10 = 15.497 / 12.613 / 15.319 / 15.484.**
Ham etiket dizisinin sonu:

```
... 15497 12613 15319 15484
```

CSV satırları: `2026-07,15497`, `2026-08,12613`, `2026-09,15319`, `2026-10,15484`.

Ek olarak 2023-Q4 12–22 kW = 7.629 değerini 2024-12 ve 2026-10 raporlarının ham etiketlerinde
(`... 5.671 7.629 9.473 ...`) gördüm; 2024-09'daki eski değer 6.997.

## Okuyamadığım, emin olmadığım, açıklayamadığım

- **2024-06, 2024-07, 2024-08 raporlarında iki grafik de yok**; bu üç rapor çapraz kontrole
  giremedi.
- **EPDK grafiğinin kendi toplamıyla uyuşmazlığı** (yukarıdaki tablo) açıklanmıyor. Özellikle
  2024-Q3'te +646 ve 2023-Q4'te +222 büyük; 2025-Q4/2026-Q1'de toplam tam ama AC/DC ayrımı
  ±106/±123 kaymış. Hangi tarafın "doğru" olduğu kaynaktan anlaşılmıyor; iki seri de olduğu
  gibi raporlandı.
- **2026-Q2 revizyonu** yalnız 2026-09 raporunda ortaya çıkıyor; revizyonun nedeni yazmıyor.
- **2023-Q3** değerleri yalnız eski raporlarda; 12–22 kW için iki farklı değer (5.754 / 5.671)
  var ve en güncel rapor bu çeyreği göstermediği için "son söz" belirlenemedi. CSV kapsamına
  alınmadı.
- **EA satışı 2025-08 revizyonu** (18.993 → 18.908): hangisinin doğru olduğu bilinmiyor; en
  güncel raporunki kullanıldı.
- **Şubat 2026 sonrası satış–stok farkı** yukarıda; nedeni veride yok.
- 2025-08 raporunun EA x ekseninde ay etiketleri seyreltilmiş (iki ayda bir: Haziran, Ağustos…);
  değer akışı ve ay sayısı yine de 27 ayla tutarlı. Bu raporda ay eşlemesi akış+sayı kontrolüyle
  yapıldı, eksen etiketi sayısıyla değil.
- EA grafiğinin adı "satış" diyor; stok farkıyla birebir eşitlenmemesi normal kabul edildi
  (brief de bunu istiyor). Satışın kayıt mı, tescil mi, sıfır araç mı olduğu raporlarda
  tanımlanmıyor.

## Yeniden üretmek

```bash
python -I -X utf8 analiz/cikar_guc_satis.py    # iki CSV'yi 2026-10 PDF'inden yazar
python -I -X utf8 analiz/kontrol_guc_satis.py  # 29 kontrol; hepsi geçerse 0
```

## Kontrol betiğinin gerçek çıktısı

`python -I -X utf8 analiz/kontrol_guc_satis.py` → çıkış kodu **0**:

```
GEÇTİ güç CSV: 60 satır  (60)
GEÇTİ güç CSV: 12 çeyrek (2023-Q4 … 2026-Q3)  (['2023-Q4', '2024-Q1', '2024-Q2', '2024-Q3', '2024-Q4', '2025-Q1', '2025-Q2', '2025-Q3', '2025-Q4', '2026-Q1', '2026-Q2', '2026-Q3'])
GEÇTİ güç CSV: her çeyrekte 5 sınıf
GEÇTİ güç CSV: tüm değerler pozitif tam sayı
GEÇTİ EA CSV: 41 ay (2023-06 … 2026-10)  (41 ay)
GEÇTİ EA CSV: tüm değerler pozitif tam sayı
GEÇTİ 2026-10 s.5 metin sırası = CSV
GEÇTİ 2026-10 s.3 EA rakam akışı = CSV
GEÇTİ 2026-10 EA x ekseni 41 ay (06 … 10)  (41 etiket, ilk 06, son 10)
GEÇTİ 26 raporda lejant renk sırası = katman sırası  (26/26)
GEÇTİ 2026-10 lejant metni = sınıf sırası  (['1kW-11kW', '12kW-22kW', '23kW-50kW', '51kW-150kW', '151kW+'])
GEÇTİ 26 raporda etiket y = kümülatif bant merkezi (< 1,5 px)  (en büyük artık 0.69 px)

çeyrek      sınıf_t   soket_t   fark |  AC(1+2)  soket_ac   fark |  DC(3+4+5) soket_dc   fark
2023-Q4    12034    11812   +222 |     8441      8320    +121 |      3593     3492   +101
GEÇTİ 2023-Q4 toplam/AC/DC farkı belgelenenle aynı  ((222, 121, 101) / (222, 121, 101))
2024-Q1    16436    16540   -104 |    11011     11086     -75 |      5425     5454    -29
GEÇTİ 2024-Q1 toplam/AC/DC farkı belgelenenle aynı  ((-104, -75, -29) / (-104, -75, -29))
2024-Q2    19700    20065   -365 |    12592     12755    -163 |      7108     7310   -202
GEÇTİ 2024-Q2 toplam/AC/DC farkı belgelenenle aynı  ((-365, -163, -202) / (-365, -163, -202))
2024-Q3    24023    23377   +646 |    15186     14543    +643 |      8837     8834     +3
GEÇTİ 2024-Q3 toplam/AC/DC farkı belgelenenle aynı  ((646, 643, 3) / (646, 643, 3))
2024-Q4    26043    26046     -3 |    15694     15714     -20 |     10349    10332    +17
GEÇTİ 2024-Q4 toplam/AC/DC farkı belgelenenle aynı  ((-3, -20, 17) / (-3, -20, 17))
2025-Q1    28717    28717     +0 |    16881     16900     -19 |     11836    11817    +19
GEÇTİ 2025-Q1 toplam/AC/DC farkı belgelenenle aynı  ((0, -19, 19) / (0, -19, 19))
2025-Q2    31433    31433     +0 |    18129     18143     -14 |     13304    13290    +14
GEÇTİ 2025-Q2 toplam/AC/DC farkı belgelenenle aynı  ((0, -14, 14) / (0, -14, 14))
2025-Q3    35001    35002     -1 |    19981     19992     -11 |     15020    15010    +10
GEÇTİ 2025-Q3 toplam/AC/DC farkı belgelenenle aynı  ((-1, -11, 10) / (-1, -11, 10))
2025-Q4    38808    38808     +0 |    21989     22095    -106 |     16819    16713   +106
GEÇTİ 2025-Q4 toplam/AC/DC farkı belgelenenle aynı  ((0, -106, 106) / (0, -106, 106))
2026-Q1    41938    41938     +0 |    23777     23900    -123 |     18161    18038   +123
GEÇTİ 2026-Q1 toplam/AC/DC farkı belgelenenle aynı  ((0, -123, 123) / (0, -123, 123))
2026-Q2    45141    45097    +44 |    25302     25434    -132 |     19839    19663   +176
GEÇTİ 2026-Q2 toplam/AC/DC farkı belgelenenle aynı  ((44, -132, 176) / (44, -132, 176))
2026-Q3    49015    48971    +44 |    27498     27664    -166 |     21517    21307   +210
GEÇTİ 2026-Q3 toplam/AC/DC farkı belgelenenle aynı  ((44, -166, 210) / (44, -166, 210))
toplam kısıtı birebir tutan çeyrekler: ['2025-Q1', '2025-Q2', '2025-Q4', '2026-Q1'] (4/12)
GEÇTİ toplam kısıtı en az 4 çeyrekte birebir  (4/12)
GEÇTİ 26 rapor güç serisi CSV ile uyumlu (2 belgelenen revizyon hariç)
GEÇTİ 26 rapor EA akışı CSV ile uyumlu (1 belgelenen revizyon hariç)
GEÇTİ 2026-10 EA etiketleri değerle doğrusal (artık < 0,5 px)  (0.032 px, eğim -0.01454)
GEÇTİ 2026-10 EA: 41 etiket  (41)

ay       satış   ea_sayisi  stok_farkı   satış-stok
2023-06     2999      27476          -           -
2023-07     5355      32776       5300         +55
2023-08     8658      41393       8617         +41
2023-09     9889      51219       9826         +63
2023-10     8412      60216       8997        -585
2023-11    10449      70650      10434         +15
2023-12    10181      80826      10176          +5
2024-01     8026      88844       8018          +8
2024-02     5136      93973       5129          +7
2024-03     6843     100809       6836          +7
2024-04     5921     106736       5927          -6
2024-05     8700     115431       8695          +5
2024-06     8551     123977       8546          +5
2024-07     8653     132600       8623         +30
2024-08     5844     138429       5829         +15
2024-09     8548     146965       8536         +12
2024-10     8363     155319       8354          +9
2024-11    12214     167519      12200         +14
2024-12    18010     185513      17994         +16
2025-01    12496     198002      12489          +7
2025-02     9997     207989       9987         +10
2025-03    12274     220258      12269          +5
2025-04    11230     231474      11216         +14
2025-05    15884     247344      15870         +14
2025-06    20729     268057      20713         +16
2025-07    23752     291775      23718         +34
2025-08    18908     310668      18893         +15
2025-09    11053     321710      11042         +11
2025-10    13049     334768      13058          -9
2025-11    17088     351836      17068         +20
2025-12    21898     373733      21897          +1
2026-01    15415     389134      15401         +14
2026-02    11082     399043       9909       +1173
2026-03    14654     411796      12753       +1901
2026-04    16600     427486      15690        +910
2026-05    13458     440327      12841        +617
2026-06    10863     450038       9711       +1152
2026-07    15497     464873      14835        +662
2026-08    12613     476934      12061        +552
2026-09    15319     491492      14558        +761
2026-10    15484     506372      14880        +604

ELLE DOĞRULAMA 1 — 2026-10 s.5, metin sırasıyla ham sayı etiketleri:
  812 1.538 1.998 2.883 3.009 3.400 3.748 4.139 4.644 5.352 5.826 6.717
  2.069 3.040 4.008 4.913 5.743 6.297 6.950 7.808 8.605 9.133 9.675 10.320  <- 51kW-150kW serisi; son değer 10.320 = 2026-Q3
  CSV: 10320

ELLE DOĞRULAMA 2 — 2026-10 s.3, metin sırasıyla ham sayı etiketleri:
  2999 5355 8658 9889 8412 10449 10181 8026 5136 6843 ... 15497 12613 15319 15484
  son 4 değer 2026-07 … 2026-10; CSV: [15497, 12613, 15319, 15484]

SONUÇ: TÜM KONTROLLER GEÇTİ
```
