# Yöntem

## Kaynak

[EPDK Şarj Hizmeti Piyasası İstatistikler](https://www.epdk.gov.tr/Detay/Icerik/3-0-222/enerji-donusumusarj-hizmeti-piyasasi--istatistik) sayfasındaki 29 aylık rapor (Haziran 2024 – Ekim 2026). `indir.py` sayfadaki bağlantıları okur, PDF'leri `veri/ham/YYYY-AA.pdf` olarak kaydeder ve her dosyanın SHA-256 özetini `veri/kaynaklar.json`'a yazar. İndirme tarihi: 28 Kasım 2026.

Temmuz 2025 raporunun bağlantı başlığında ay yazmıyor. Ay, listedeki sıradan çıkarıldı ve PDF'in kapak sayfasındaki "Temmuz 2025" yazısıyla doğrulandı. 29 PDF'in hepsinde kapaktaki ay ile dosya adı eşleşiyor.

## Çıkarma

Raporlar grafik ağırlıklı PDF'ler. Grafiklerdeki veri etiketleri metin olarak okunabiliyor (PyMuPDF). `analiz/cikar.py`:

- **Grafik serileri.** Her rapor araç sayısı, soket sayısı (toplam/AC/DC) ve kurulu güç için son 13 ayı gösteriyor. Bir grafiğin veri etiketleri, eksen işaretlerinden (0'dan başlayan dizi) önce gelen sayı dizisi olarak okunur. Son değer raporun ayına, öncekiler geriye doğru aylara atanır.
- **AC/DC soket eşleştirmesi.** Grafik sırası raporlar arasında değiştiği için AC ve DC serileri sıraya göre değil, her ay için `toplam = AC + DC` eşitliğiyle eşlenir. Büyük olan seri AC kabul edilir (incelenen dönemin her ayında AC > DC). 12 raporda (2024-06 – 2025-07 arası) iki seriden biri temiz okunamadı. Bu raporlarda eksik seri `toplam − diğer` olarak türetildi ve `veri/seriler_ham.csv`'de `_turetilmis_acdc` satırıyla işaretlendi. Türetilen değerler, aynı ayı gösteren diğer raporlardaki doğrudan okunan değerlerle tutarlı (bkz. tutarlılık).
- **AC/DC şarj hizmeti verisi.** Temmuz 2025'ten itibaren her rapor, kendi ayı için AC ve DC enerji, süre ve şarj adedini ve paylarını veriyor. "Yeşil şarj istasyonu" payı bloğu aynı biçimde olduğu için ayrıca tanınıp dışarıda bırakılır.
- **Birimler.** Enerji Mayıs 2026 raporu dahil kWh, Haziran 2026'dan itibaren MWh. Süre Temmuz 2026'ya kadar dakika, sonra saat. Haziran ve Temmuz 2026 raporlarında süre biriminin sayfa etiketinden anlaşılması zor; dakika olduğu, toplam tabloyla karşılaştırılarak doğrulandı (Haziran 2026: 113,9 + 72,5 milyon dakika = 3,106 milyon saat, tablodaki değerle aynı). Bu yüzden birimler etikete göre değil büyüklüğe göre belirlenir: AC+DC enerji 1 milyondan büyükse kWh, süre 20 milyondan büyükse dakika.
- **Öz-kontrol.** Her raporda, değerlerden hesaplanan DC payı ile raporun yazdığı DC payı karşılaştırılır (tolerans 0,06 puan).

## Tutarlılık ve kontroller

Her ay, 13 aylık pencereler sayesinde ortalama altı rapordan fazlasında geçiyor. 217 (metrik, ay) çiftinin 193'ü birden fazla raporda okundu. **Yalnız 2 uyuşmazlık var** (`veri/tutarlilik.csv`): Nisan 2024'te AC/DC dağılımı ilk raporlarda 11.723/6.197, sonrakilerde 11.726/6.194. Toplam aynı, EPDK sonradan 3 soketi yeniden sınıflandırmış. Analizde her ay için en güncel raporun değeri kullanılır.

`analiz/dogrula.py` 17 kontrol çalıştırır:

1. 41 ayın hepsinde `toplam = AC + DC`.
2. Ocak–Ekim 2026'nın her ayında, AC+DC enerji, süre ve şarj adedi = Ekim 2026 raporundaki "Aylara Göre Şarj Hizmeti Verileri" tablosu.
3. Altı değer rapor sayfasından elle okunup karşılaştırıldı.

### Bilinen tutarsızlıklar (EPDK verisinde)

- **Şubat 2026 şarj adedi.** Şubat ve Mart 2026 raporlarının tablosu 2.045.509 diyor. Haziran 2026'dan sonraki raporların tablosunda bu hücrede Haziran'ın değeri (2.713.335) tekrarlanıyor. Biz ilk yayımlanan ve AC/DC bloklarıyla tutarlı olan 2.045.509'u kullanıyoruz.
- **Ağustos 2026 şarj adedi.** Ağustos raporunun AC/DC blokları toplam 3.577.070 veriyor ve kendi yüzdeleriyle tutarlı (DC %80,00). Sonraki raporların tablosu 3.527.070 diyor. Hangisinin doğru olduğu bilinmiyor. Bu fark yalnız şarj adedini etkiler, enerji ve süreyi etkilemez.
- **Aralık 2025'te AC şarj adedinde kırılma.** AC şarj adedi Kasım 2025'te 834 bin iken Aralık 2025'te 567 bine düşüyor, AC enerjisi ise artıyor. Şarj başına AC enerji ~10 kWh'den ~20 kWh'ye sıçrıyor. Bu bir tanım/sayım değişikliği gibi görünüyor. Bu yüzden şarj başına AC değerleri bulgularda kullanılmadı. DC tarafında böyle bir kırılma yok.

## Tanımlar

| Ölçü | Tanım |
|---|---|
| Soket başına enerji | Ayın AC (DC) enerjisi / ay sonu AC (DC) soket sayısı |
| Doluluk | Ayın toplam şarj süresi / (soket sayısı × ayın saat sayısı) |
| Ortalama DC şarj gücü | DC enerji / DC şarj süresi |
| Araç başına kurulu güç | Kurulu güç (kW) / elektrikli araç sayısı |

Soket sayısı ay sonu stokudur. Ay içinde açılan soketler tüm ay boyunca varmış gibi sayılır, bu da soket başına değerleri hafifçe düşük gösterir.

## Ek veri kümeleri (ajanlarla çıkarıldı)

Ayrıntılı yöntem ve kontrol çıktıları `ajan-raporlari/` altında. Her biri şefçe bağımsız kontrol edildi.

- **Güç sınıfı dağılımı** (`cikar_guc_satis.py`). Yığılmış çubuk grafikte etiket sırası seri sırası değil. Sınıf ataması, lejant rengi ile vektör katmanlarının eşleştirilmesi ve etiketlerin y konumu ile yapıldı. 26 raporda tutarlı. 2025'in dört çeyreğinde beş sınıfın toplamı toplam soket sayısına birebir eşit. 2023 Ç4 – 2024 Ç3'te sınıf toplamı ile aylık toplam soket arasında 104–646, 2026 Ç2–Ç3'te 44 soketlik farklar var; EPDK'nın iki grafiği farklı kesim tarihleri kullanıyor olabilir. AC (1–22 kW) / DC (23 kW+) ayrımı ile AC/DC soket sayıları arasındaki fark 2024 Ç4'ten beri en çok 210 sokete kadar; 2024 Ç3'te AC'de 643'e çıkıyor. 60 değer, grafiğin görüntüsüyle elle karşılaştırıldı.
- **Tüketimde ilk 10 il** (`cikar_il.py`). Her il payı, aylık toplam enerjiden hesaplanan payla en çok 0,02 puan farklı.
- **Marka verisi** (`cikar_marka.py`). 2026-10 dışındaki raporlarda çubuk grafiğin marka adları metin değil vektör çizim. Adlar sayfa görüntüsünden okundu ve kodda sabit olarak duruyor. 2024-06, 2025-01 ve 2025-09 aylarının adları görüntüyle elle karşılaştırıldı, hepsi doğru. Aynı markanın farklı yazımları tek ada indirildi (Wat = Wat Mobilite, Zeplin = Zeplin Car Rental vb.). Pasta grafiklerinde marka adı yok; yüzdeler yalnız doğrulama için kullanıldı. Yalnız ilk 10/20 marka bilindiği için HHI hesaplanmadı, CR1/CR3/CR5 hesaplandı.
- **TÜİK il verisi** (`cikar_il_ea.py`). TÜİK'in açık JSON servisi (`databrowser2.tuik.gov.tr`, girişsiz) kullanıldı. Sonuç olumsuz: **TÜİK il × yakıt türü kırılımı yayımlamıyor.** Yakıt veri setinde yalnız Türkiye var, il veri setinde yakıt boyutu yok. Bu yüzden il bazında elektrikli araç sayısı resmi kaynaktan alınamadı. Alınanlar: il bazında toplam otomobil (Ekim 2026) ve ülke geneli elektrikli otomobil serisi (2005–2026). Ekim 2026'da TÜİK elektrikli otomobil sayısı 501.005, EPDK raporundaki elektrikli araç sayısı 506.372 (%1,07 fark; EPDK sayısı otomobil dışı araçları da kapsıyor olabilir).

- **EPİAŞ elektrik fiyatı (PTF): eklenmedi.** Şeffaflık Platformu'nun veri servisi kimlik doğrulaması (TGT) istiyor ve girişsiz istekler 401 dönüyor. Kural gereği hesap açılmadı, giriş yapılmadı. Saatlik fiyatla şarj talebini karşılaştırmak için ücretsiz bir EPİAŞ hesabıyla `cikar_ptf` adımı ileride eklenebilir.

## Sınırlar

- İl, ilçe ve istasyon bazında veri yok. Konum hakkında hiçbir şey söylenemez.
- Enerji/süre/adet verisi Temmuz 2025'ten önce yok (16 ay).
- Doluluk, araç bağlı kalma süresini ölçer, aktif şarj süresini değil.
- Araç sayısı TÜİK'ten (EPDK raporundaki grafik). EPDK, Mayıs 2026'dan itibaren TÜİK'in MEDAS veritabanını kullandığını belirtiyor. Seride görünür bir kırılma yok, ama kaynak değişikliği not edilmeli.
