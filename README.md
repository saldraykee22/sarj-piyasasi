# Türkiye Elektrikli Araç Şarj Piyasası: EPDK Verisi Ne Söylüyor?

*Turkish EV charging market, read from 29 monthly EPDK reports · English summary below*

**Tek sayfalık özet:** [ozet/ozet.pdf](ozet/ozet.pdf) · [PNG](ozet/ozet.png)

EPDK'nın Haziran 2024 – Ekim 2026 arasında yayımladığı 29 aylık şarj piyasası raporunu (PDF) makine okunur veriye çevirdim, kontrol ettim ve bir şarj ağı işletmecisinin (CPO) soracağı dört soruya baktım. Her sayı bu repodaki kodla yeniden üretilebilir.

## Dört bulgu

### 1. Araçlar soketlerden hızlı çoğalıyor

![Araç ve soket büyümesi](grafikler/1-buyume.png)

- Haziran 2024'ten Ekim 2026'ya elektrikli araç sayısı **123.977 → 506.372** (4,1 kat), ticari şarj soketi **20.065 → 49.703** (2,5 kat).
- Soket başına araç **6,2 → 10,2**. Araç başına kurulu şarj gücü **9,8 kW → 7,8 kW**.
- Son bir yılda (Ekim 2025 → Ekim 2026) araç 1,51 kat, soket 1,37 kat, DC soket 1,39 kat arttı. Fark kapanmıyor.

### 2. Enerjinin çoğu DC soketlerden geçiyor

![DC payı](grafikler/2-dc-payi.png)

- DC soketlerin toplam içindeki payı 2023 ortasında **%23** iken 2025 ortasında **%42**'ye çıktı, o günden beri **%43–44**'te sabit.
- Aynı dönemde verilen enerjinin **%79–88**'i DC soketlerden geçti (Ekim 2026: %81).

### 3. Bir DC soket, bir AC soketin 5–10 katı enerji veriyor

![Soket başına enerji](grafikler/3-soket-basina-enerji.png)

- Ekim 2026'da soket başına aylık enerji: **AC 0,57 MWh, DC 3,17 MWh**. 16 ay boyunca oran 4,9 ile 9,8 kat arasında.
- Soket başına enerji bir yılda arttı: **DC +%26** (2,52 → 3,17 MWh), **AC +%46** (0,39 → 0,57 MWh). Yani soketler daha yoğun kullanılıyor.
- DC'de yaz zirvesi belirgin: Temmuz 2026'da 3,73, Ağustos 2026'da 3,99 MWh/soket.
- Ortalama DC şarj Ekim 2026'da **29,3 kWh ve 36 dakika**. DC şarjın ortalama gücü 16 ayda **43 kW → 49 kW** yükseldi.

### 4. Soketler ayın yaklaşık %90'ında boş

![Doluluk](grafikler/4-doluluk.png)

- Bir soketin ayın kaçta kaçında araca bağlı olduğu: ortalama **AC %9,4, DC %8,9** (Ekim 2026: AC %10,5, DC %8,7).
- Bu bir Türkiye ortalaması. Otoyol ve şehir içi istasyonlar arasındaki fark bu veride görünmüyor.

### 5. Ultra hızlı soketler en hızlı büyüyen DC sınıfı

![151 kW üstü pay](grafikler/5-ultra-hizli.png)

- 2023 Ç4 – 2026 Ç3 arasında **151 kW üstü** soketler 1.230'dan 10.277'ye çıktı (**8,4 kat**). Aynı dönemde toplam soket 4,1 kat arttı.
- Toplam içindeki payları **%10,2 → %21,0**. Artık 51–150 kW sınıfıyla (%21,1) neredeyse eşitler.
- 23–50 kW sınıfı payı %2,4'ten %1,9'a düştü. Orta güçlü DC neredeyse kurulmuyor.
- AC tarafında 1–11 kW soketler de küçük bir tabandan 8,3 kat büyüdü (%6,7 → %13,7). Bu artışın ev/işyeri tipi düşük güçlü noktalardan mı geldiği bu veriden anlaşılmıyor.

### 6. Antalya: ülkenin 5.–6. büyük şarj pazarı, yazın daha da büyüyor

![Antalya payı](grafikler/6-antalya.png)

- Antalya, 16 ayın hepsinde tüketimde **ilk 10 il** içinde, 5. veya 6. sırada.
- Türkiye tüketimindeki payı Mart 2026'da **%3,3** iken Temmuz 2026'da **%4,8**'e çıkıyor (4.329 MWh). Turizm sezonu şarj talebine açıkça yansıyor.
- Isparta ve çevre iller bu listede yer almıyor. EPDK il düzeyinde yalnız ilk 10 ili yayımlıyor.

### 7. Soketin lideri başka, enerjinin lideri başka

![Markalar](grafikler/7-markalar.png)

- **Sokette lider Zes** (Ekim 2026: 2.861 AC + 2.726 DC soket, toplam soketlerin %11,2'si).
- **Enerjide lider Trugo** (%22,1). Trugo'nun soketlerinin %80'i DC (831 AC, 3.461 DC). Bulgu 2'nin marka düzeyindeki karşılığı bu: DC ağırlıklı ağ daha çok enerji satıyor.
- Pazar dağılıyor: en büyük 3 markanın soket payı **%33,5 → %25,5** (Haziran 2024 → Ekim 2026), tüketim payı **%53,9 → %43,5** (Temmuz 2025 → Ekim 2026).

## Bir şarj ağı işletmecisi için ne anlama gelebilir (yorum)

Aşağıdakiler veriden çıkan **yorumlar**, kanıtlanmış sonuçlar değil:

- **Gelir DC'de.** Enerjinin beşte dördü DC'den geçiyor ve DC soket başına enerji bir yılda %26 arttı. Yeni yatırımda DC'nin ağırlığı veriyle uyumlu.
- **Ortalamada darboğaz yok, ama sıkışma yaklaşıyor.** Doluluk %9–10 civarında ve araç/soket oranı her ay artıyor. Ortalama doluluk düşükken bile yoğun saatlerde ve yaz yolculuklarında kuyruk oluşabilir. Saatlik veri bu repoda henüz yok.
- **Yer seçimi kritik.** Ülke ortalaması %9 doluluk diyor, ama bu sayı iyi yerdeki istasyonla boş yerdekinin ortalaması. İstasyon bazında veri olmadan hangi yerin kazandırdığı bu analizden çıkmaz.
- **Yatırım ultra hızlıya kayıyor.** Yeni DC kurulumlarının ağırlığı 151 kW üstünde, 23–50 kW neredeyse hiç kurulmuyor. Rekabet bu sınıfta yoğunlaşacak.
- **Güney sahilinde mevsimsellik var.** Antalya'nın tüketimi yazın belirgin biçimde artıyor. Bu bölgede kapasite planı yaz zirvesine göre yapılmalı.

## Bir işletmecinin kendi verisiyle neler yapılabilir

Bu analiz kamuya açık, ülke ortalaması düzeyindeki veriyle sınırlı. Bir şarj ağı işletmecisinin kendi otomasyon sisteminde (OCPP oturum kayıtları) ise her şarjın istasyonu, soketi, başlangıç-bitiş zamanı ve enerjisi var. Aynı yöntemle o veriden şunlar çıkarılabilir:

| Soru | Ne gerekir | Çıktı |
|---|---|---|
| Hangi istasyon dolu, hangisi boş? | Oturum kayıtları (istasyon, soket, süre) | İstasyon bazında doluluk ve soket başına enerji sıralaması |
| Kuyruk hangi saatlerde oluşuyor? | Oturumların başlangıç-bitiş zamanları | Saat × gün ısı haritası, sıkışma riski olan istasyonlar |
| Yeni DC'yi nereye koymalı? | Mevcut istasyonların performansı + konum | Benzer konumlardaki istasyonların performansına dayalı yer skoru |
| Yaz zirvesine kapasite yeter mi? | Geçen yazın oturum verisi | İstasyon bazında yaz/kış oranı ve kapasite önerisi |
| Hangi tarife daha çok kazandırır? | Tarife değişiklikleri öncesi/sonrası oturumlar | Fiyat değişiminin şarj sayısına etkisi (kontrol grubuyla) |

Her çıktı bu repodaki gibi olur: tekrar üretilebilir kod, kaynağıyla karşılaştırılmış sayılar ve "neyi bilmiyoruz" bölümü.

## Neyi bilmiyoruz

- **İl ve istasyon bazında veri yok.** EPDK raporları il düzeyinde yalnızca tüketimde ilk 10 ili veriyor. TÜİK il bazında elektrikli araç sayısı yayımlamıyor (il × yakıt türü kırılımı yok; ayrıntı YONTEM.md'de). Haberlerdeki il bazlı elektrikli araç sayıları bu yüzden resmi kaynaktan doğrulanamıyor.
- **Doluluk, araç bağlı kalma süresi.** Şarj bittikten sonra bağlı kalan süre de buna dahil olabilir.
- **Enerji verisinin kapsamı.** Enerji, süre ve adet verileri işletmecilerin otomasyon sistemiyle EPDK'ya gönderdiği verilerdir. Her soketin eksiksiz raporlayıp raporlamadığını bilmiyoruz. Eksik raporlama varsa soket başına değerler olduğundan düşük görünür.
- **Araç sayısı tüm elektrikli araçları kapsar** (TÜİK). Evde şarj olanlar da dahil, soketler ise yalnızca ticari olanlar.

Ayrıntılar ve EPDK verisindeki tutarsızlıklar: [YONTEM.md](YONTEM.md)

## Yeniden üretmek

```bash
pip install -r requirements.txt
python indir.py              # 29 PDF'i EPDK'dan indirir (veri/ham/, ~27 MB)
python analiz/cikar.py       # PDF'lerden serileri çıkarır
python analiz/dogrula.py     # 17 kontrol; biri başarısızsa çıkış kodu 1
python analiz/cikar_il.py; python analiz/cikar_guc_satis.py; python analiz/cikar_marka.py
python analiz/cikar_il_ea.py # TÜİK açık veri servisinden il otomobil sayıları
python analiz/kontrol_il.py; python analiz/kontrol_guc_satis.py; python analiz/kontrol_marka.py; python analiz/kontrol_il_ea.py
python analiz/analiz.py      # grafikler + veri/sonuclar.json
python analiz/ozet.py        # tek sayfalık özet (ozet/)
```

## Nasıl yapıldı

Ana analizi (bulgu 1–4) tek elden kurdum. Ek veri kümeleri (bulgu 5–7, TÜİK) dört **DeepSeek** yapay zekâ ajanına paralel olarak dağıtıldı. Her ajan ayrı bir git worktree'sinde, yazılı bir görev tanımıyla çalıştı ve kendi kontrol betiğini yazdı. Ajanların raporları `ajan-raporlari/` klasöründe.

Ajan çıktısı doğrudan kabul edilmedi. Kontrol betiklerini bağımsız olarak çalıştırdım, kritik değerleri PDF'le elle karşılaştırdım:
- Güç sınıfı grafiğini görüntüye çevirip 60 değeri gözle eşleştirdim.
- Marka adlarını üç ayrı ayın grafiğiyle kontrol ettim.
- İl tüketimini kendi önceden okuduğum değerlerle karşılaştırdım.

| Dosya | İçerik |
|---|---|
| `veri/aylik.csv` | Haziran 2023 – Ekim 2026: araç, soket (toplam/AC/DC), kurulu güç |
| `veri/ac_dc.csv` | Temmuz 2025 – Ekim 2026: AC/DC enerji, süre, şarj adedi |
| `veri/seriler_ham.csv` | Her rapordan okunan her değer (rapor, metrik, ay) |
| `veri/tutarlilik.csv` | Aynı ay için raporlar arasında farklı çıkan değerler |
| `veri/kaynaklar.json` | Her PDF'in EPDK bağlantısı ve SHA-256 özeti |
| `veri/sonuclar.json` | README'deki her sayı |
| `veri/guc_sinifi.csv` | 2023 Ç4 – 2026 Ç3: beş güç sınıfında soket sayısı |
| `veri/il_tuketim.csv` | Temmuz 2025 – Ekim 2026: tüketimde ilk 10 il |
| `veri/marka_soket.csv`, `veri/marka_tuketim.csv`, `veri/yogunlasma.csv` | Marka bazında soket ve tüketim, CR1/CR3/CR5 |
| `veri/ea_satis.csv` | Haziran 2023 – Ekim 2026: aylık elektrikli araç satışı |
| `veri/il_ea.csv`, `veri/turkiye_ea_aylik.csv` | TÜİK: il bazında toplam otomobil (Ekim 2026), ülke elektrikli otomobil serisi |

---

## English summary

I converted 29 monthly EPDK (Turkish energy regulator) charging-market reports, June 2024 – October 2026, into machine-readable data, cross-checked them, and looked at four questions a charge point operator would ask.

1. **EVs outgrow sockets.** EVs ×4.1 (124k → 506k) vs. commercial sockets ×2.5 (20k → 50k). EVs per socket 6.2 → 10.2.
2. **DC carries the energy.** DC is 43–44% of sockets but 79–88% of energy delivered.
3. **A DC socket delivers 5–10× an AC socket.** October 2026: 3.17 vs 0.57 MWh per socket per month. DC per-socket energy +26% year over year.
4. **Sockets sit idle ~90% of the time.** Average occupancy: AC 9.4%, DC 8.9%. This is a national average with no site-level data.
5. **Ultra-fast (151 kW+) is the fastest-growing DC class:** ×8.4 since Q4 2023, now 21% of all sockets.
6. **Antalya** is the 5th–6th largest charging market and its share peaks in summer (3.3% → 4.8%).
7. **Zes leads in sockets, Trugo in energy** (22%). Trugo's network is 80% DC.

The extra datasets (5–7) were extracted by four DeepSeek agents working in parallel. Every output was independently re-checked against the PDFs before it was accepted.

Every number is reproducible from the code. Known data issues are documented in [YONTEM.md](YONTEM.md).

*Veri: [EPDK Şarj Hizmeti Piyasası İstatistikleri](https://www.epdk.gov.tr/Detay/Icerik/3-0-222/enerji-donusumusarj-hizmeti-piyasasi--istatistik) · Hazırlayan: Alper Yusuf Kesici*
