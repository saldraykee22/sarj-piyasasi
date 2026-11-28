"""Çıkarılan verinin bağımsız kontrolleri. Herhangi biri başarısızsa çıkış kodu 1.

1. soket_toplam = soket_ac + soket_dc (her ay)
2. AC+DC enerji / süre / şarj adedi = Ekim 2026 raporundaki "Aylara Göre" tablosu (Ocak-Ekim 2026)
3. Elle okunmuş örnek değerler (rapor sayfasından gözle kontrol edildi)
"""
import csv, pathlib, re, sys
import pymupdf
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from cikar import tokenler, sayi, sayfa_bul

KOK = pathlib.Path(__file__).resolve().parent.parent
hata = 0


def kontrol(ad, kosul, detay=""):
    global hata
    print(("GEÇTİ " if kosul else "KALDI ") + ad + (f"  ({detay})" if detay else ""))
    if not kosul:
        hata += 1


aylik = {r["ay"]: r for r in csv.DictReader(open(KOK / "veri" / "aylik.csv", encoding="utf-8"))}
acdc = {r["ay"]: r for r in csv.DictReader(open(KOK / "veri" / "ac_dc.csv", encoding="utf-8"))}

# 1
bozuk = [a for a, r in aylik.items() if r["soket_ac"] and int(r["soket_ac"]) + int(r["soket_dc"]) != int(r["soket_toplam"])]
kontrol("soket_toplam = AC + DC", not bozuk, f"{len(aylik)} ay, bozuk: {bozuk}")

# 2
doc = pymupdf.open(KOK / "veri" / "ham" / "2026-10.pdf")
tok = tokenler(sayfa_bul(doc, "Aylara Göre Şarj Hizmeti Verileri"))
i = tok.index("Eki.26") + 1
nums = []
for t in tok[i:]:
    v = sayi(t)
    if v is None:
        break
    nums.append(v)
enerji, sure, adet = nums[0:10], nums[10:20], nums[20:30]
# EPDK'nın kendi tablosundaki bilinen tutarsızlıklar (YONTEM.md, "Bilinen tutarsızlıklar"):
BILINEN = {
    # Şubat ve Mart 2026 raporlarının tablosu 2.045.509 yazar; Haziran 2026'dan sonra tabloda
    # Haziran'ın değeri (2.713.335) tekrarlanır. Bizim değer ilk yayımlanan değerle aynıdır.
    "2026-02": 2_045_509,
    # Ağustos 2026 raporunun AC/DC blokları kendi yüzdeleriyle tutarlı (DC %80,00) toplam 3.577.070 verir;
    # sonraki raporların tablosu 3.527.070 der. Hangisinin doğru olduğu bilinmiyor.
    "2026-08": 3_577_070,
}
for k in range(10):
    a = f"2026-{k + 1:02d}"; r = acdc[a]
    e = float(r["enerji_ac_mwh"]) + float(r["enerji_dc_mwh"])
    s = float(r["sure_ac_saat"]) + float(r["sure_dc_saat"])
    n = int(r["sarj_ac"]) + int(r["sarj_dc"])
    adet_ok = n == adet[k] or BILINEN.get(a) == n
    not_ = " [bilinen EPDK tablo tutarsızlığı]" if n != adet[k] and adet_ok else ""
    kontrol(f"{a} AC+DC = aylık tablo{not_}", abs(e - enerji[k]) <= 1.5 and abs(s - sure[k]) <= 2 and adet_ok,
            f"enerji {e:.0f}/{enerji[k]}, süre {s:.0f}/{sure[k]}, adet {n}/{adet[k]}")

# 3 Elle okunan değerler (Ekim 2026 raporu s.5 ve s.10; Haziran 2024 raporu s.4)
elle = [("2026-10", "soket_toplam", 49703), ("2026-10", "soket_dc", 21628), ("2026-10", "ea_sayisi", 506372),
        ("2024-06", "soket_toplam", 20065), ("2024-06", "soket_dc", 7310), ("2024-06", "ea_sayisi", 123977)]
for a, m, v in elle:
    kontrol(f"{a} {m} = {v} (elle)", int(aylik[a][m]) == v, aylik[a][m])

sys.exit(1 if hata else 0)
