"""veri/il_tuketim.csv için bağımsız kontroller.

Kontroller:
  (a) her ayda tam 10 il, sıra 1..10, il tekrarı yok, 16 ay eksiksiz
  (b) tüketim değerleri azalan sırada (eşitlik varsa uyarı olarak yazılır)
  (c) pay_yuzde ≈ 100 * tuketim_mwh / (o ayın AC+DC enerjisi) ± 0,15 puan
  (d) il adları 81 il listesinden
  (e) PDF'ten ikinci, farklı bir yolla (sayfa metni token sırası) okunan
      değerlerle CSV birebir aynı
  (f) birim kontrolü: her ilin tüketimi ayın toplam enerjisinden küçük,
      ilk 10 ilin toplamı da toplam enerjiyi aşmıyor (kWh/MWh karışması yakalanır)
  (g) CSM'de ANTALYA her ay var mı (rapor tablosu için)

Hepsi geçerse çıkış kodu 0, biri kalırsa 1.
"""
import csv
import pathlib
import re
import sys

import pymupdf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cikar import sayi, tokenler  # noqa: E402

KOK = pathlib.Path(__file__).resolve().parent.parent
CSV = KOK / "veri" / "il_tuketim.csv"
ACDC = KOK / "veri" / "ac_dc.csv"
HAM = KOK / "veri" / "ham"

AYLAR = [f"{y}-{m:02d}" for y, mm in [(2025, range(7, 13)), (2026, range(1, 11))] for m in mm]
TOLERANS = 0.15

IL_LISTESI = """ADANA ADIYAMAN AFYONKARAHİSAR AĞRI AKSARAY AMASYA ANKARA ANTALYA ARDAHAN
ARTVİN AYDIN BALIKESİR BARTIN BATMAN BAYBURT BİLECİK BİNGÖL BİTLİS BOLU BURDUR BURSA
ÇANAKKALE ÇANKIRI ÇORUM DENİZLİ DİYARBAKIR DÜZCE EDİRNE ELAZIĞ ERZİNCAN ERZURUM
ESKİŞEHİR GAZİANTEP GİRESUN GÜMÜŞHANE HAKKARİ HATAY IĞDIR ISPARTA İSTANBUL İZMİR
KAHRAMANMARAŞ KARABÜK KARAMAN KARS KASTAMONU KAYSERİ KIRIKKALE KIRKLARELİ KIRŞEHİR
KİLİS KOCAELİ KONYA KÜTAHYA MALATYA MANİSA MARDİN MERSİN MUĞLA MUŞ NEVŞEHİR NİĞDE
ORDU OSMANİYE RİZE SAKARYA SAMSUN SİİRT SİNOP SİVAS ŞANLIURFA ŞIRNAK TEKİRDAĞ TOKAT
TRABZON TUNCELİ UŞAK VAN YALOVA YOZGAT ZONGULDAK""".split()
assert len(IL_LISTESI) == 81 == len(set(IL_LISTESI))

hata = []


def kontrol(ad, kosul, mesaj=""):
    if kosul:
        print(f"PASS  {ad}")
    else:
        print(f"FAIL  {ad}  {mesaj}")
        hata.append(ad)


# ---- CSV oku
with open(CSV, encoding="utf-8") as f:
    satirlar = list(csv.DictReader(f))
alanlar = list(satirlar[0].keys())
kontrol("CSV sütunları", alanlar == ["ay", "sira", "il", "tuketim_mwh", "pay_yuzde"], str(alanlar))
for s in satirlar:
    s["sira"] = int(s["sira"])
    s["tuketim_mwh"] = float(s["tuketim_mwh"])
    s["pay_yuzde"] = float(s["pay_yuzde"])

ay_grup = {}
for s in satirlar:
    ay_grup.setdefault(s["ay"], []).append(s)

# ---- (a) 16 ay, her ay 10 il, sıra 1..10, tekrar yok
kontrol("(a) ay sayısı 16", len(ay_grup) == 16, f"{len(ay_grup)} ay")
kontrol("(a) aylar 2025-07…2026-10 eksiksiz", sorted(ay_grup) == AYLAR,
        str(sorted(set(AYLAR) - set(ay_grup))))
kontrol("(a) toplam satır 160", len(satirlar) == 160, f"{len(satirlar)} satır")
for ay in AYLAR:
    g = ay_grup.get(ay, [])
    kontrol(f"(a) {ay} 10 il", len(g) == 10, f"{len(g)} il")
    kontrol(f"(a) {ay} sıra 1..10", sorted(s["sira"] for s in g) == list(range(1, 11)))
    kontrol(f"(a) {ay} il tekrarı yok", len({s["il"] for s in g}) == len(g))

# ---- (d) 81 il listesi
bilinmeyen = sorted({s["il"] for s in satirlar} - set(IL_LISTESI))
kontrol("(d) tüm il adları 81 il listesinde", not bilinmeyen, str(bilinmeyen))
# büyük harf kontrolü
kontrol("(d) il adları büyük harf",
        all(s["il"] == s["il"].upper() for s in satirlar),
        str([s["il"] for s in satirlar if s["il"] != s["il"].upper()][:5]))

# ---- (b) azalan
esitlikler = []
for ay in AYLAR:
    g = sorted(ay_grup[ay], key=lambda s: s["sira"])
    for a, b in zip(g, g[1:]):
        if a["tuketim_mwh"] < b["tuketim_mwh"]:
            kontrol(f"(b) {ay} azalan sıra", False, f"{a['sira']}. {a['il']}={a['tuketim_mwh']} < {b['sira']}. {b['il']}={b['tuketim_mwh']}")
        if a["tuketim_mwh"] == b["tuketim_mwh"]:
            esitlikler.append((ay, a["sira"], b["sira"], a["tuketim_mwh"]))
kontrol("(b) tüm aylarda tüketim azalan", not any("azalan" in h for h in hata))
if esitlikler:
    print(f"NOT   eşit tüketimli komşu sıralar ({len(esitlikler)}): {esitlikler}")

# ---- (c) pay = 100 * t / toplam  (±0,15 puan)
with open(ACDC, encoding="utf-8") as f:
    toplam = {r["ay"]: float(r["enerji_ac_mwh"]) + float(r["enerji_dc_mwh"]) for r in csv.DictReader(f)}
kontrol("(c) her ay için toplam enerji var", all(ay in toplam for ay in AYLAR))
en_kotu = (0, None)
for s in satirlar:
    hesap = 100 * s["tuketim_mwh"] / toplam[s["ay"]]
    fark = abs(hesap - s["pay_yuzde"])
    if fark > en_kotu[0]:
        en_kotu = (fark, (s["ay"], s["il"], s["pay_yuzde"], round(hesap, 3)))
    if fark > TOLERANS:
        kontrol("(c) pay toleransı", False,
                f"{s['ay']} {s['il']}: rapor {s['pay_yuzde']} ≠ hesap {hesap:.3f}")
kontrol(f"(c) tüm paylar ±{TOLERANS} puan içinde", not any(h == "(c) pay toleransı" for h in hata))
print(f"      en büyük sapma {en_kotu[0]:.4f} puan {en_kotu[1]}")

# ---- (f) birim / büyüklük
for ay in AYLAR:
    g = ay_grup[ay]
    tek = max(s["tuketim_mwh"] for s in g)
    kontrol(f"(f) {ay} il tüketimi < ay toplamı", tek < toplam[ay],
            f"{tek} ≥ {toplam[ay]:.1f}")
    kontrol(f"(f) {ay} ilk 10 toplamı < ay toplamı",
            sum(s["tuketim_mwh"] for s in g) < toplam[ay],
            f"{sum(s['tuketim_mwh'] for s in g):.0f} ≥ {toplam[ay]:.1f}")

# ---- (e) PDF'ten ikinci yol: sayfa metnindeki token sırası
def pdf_oku(ay):
    doc = pymupdf.open(HAM / f"{ay}.pdf")
    p = next(p for p in doc if "İlk On İl" in p.get_text() and "Elektrik Tüketimi" in p.get_text())
    tok = tokenler(p)
    # değerler, ardından yüzdeler, ardından il adları sırayla gelir
    pct_i = [i for i, t in enumerate(tok) if re.fullmatch(r"\d+,\d+%", t)]
    assert len(pct_i) == 10, (ay, len(pct_i))
    bas = pct_i[0]
    degerler = []
    for t in tok[:bas]:
        v = sayi(t)
        if v is not None and v >= 100:
            degerler.append(v)
    degerler = degerler[-10:]
    yuzde = [sayi(t.rstrip("%")) for t in tok[bas:bas + 10]]
    iller = [t for t in tok[bas + 10:] if t in set(IL_LISTESI)][:10]
    assert len(degerler) == 10 and len(iller) == 10, (ay, degerler, iller)
    return degerler, yuzde, iller


for ay in AYLAR:
    d, y, i = pdf_oku(ay)
    g = sorted(ay_grup[ay], key=lambda s: s["sira"])
    ok_d = [s["tuketim_mwh"] for s in g] == [float(v) for v in d]
    ok_y = [s["pay_yuzde"] for s in g] == y
    ok_i = [s["il"] for s in g] == i
    kontrol(f"(e) {ay} PDF değerleri CSV ile aynı", ok_d, f"{d} vs {[s['tuketim_mwh'] for s in g]}")
    kontrol(f"(e) {ay} PDF yüzdeleri CSV ile aynı", ok_y, f"{y} vs {[s['pay_yuzde'] for s in g]}")
    kontrol(f"(e) {ay} PDF il adları CSV ile aynı", ok_i, f"{i} vs {[s['il'] for s in g]}")

# ---- (h) geometri: her il etiketi kendi çubuk sütununun (yüzde etiketinin) altında mı?
IL_SET = set(IL_LISTESI)
for ay in AYLAR:
    doc = pymupdf.open(HAM / f"{ay}.pdf")
    p = next(p for p in doc if "İlk On İl" in p.get_text() and "Elektrik Tüketimi" in p.get_text())
    sp = []
    for b in p.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            for s in l["spans"]:
                t = s["text"].strip()
                if t:
                    x0, y0, x1, _ = s["bbox"]
                    sp.append(((x0 + x1) / 2, y0, re.sub(r"\s+", "", t)))
    labs = sorted((x, t) for x, y, t in sp if t in IL_SET)
    pcts = sorted(x for x, y, t in sp if re.fullmatch(r"\d+,\d+%", t))
    assert len(labs) == len(pcts) == 10, (ay, len(labs), len(pcts))
    aralik = sorted(b - a for a, b in zip(pcts, pcts[1:]))[4]
    sapma = max(abs(x - c) for (x, _), c in zip(labs, pcts))
    kontrol(f"(h) {ay} il etiketi kendi sütununda", sapma < 0.5 * aralik,
            f"en büyük sapma {sapma:.1f} pt, sütun aralığı {aralik:.1f} pt")

# ---- (g) ANTALYA her ay
for ay in AYLAR:
    g = ay_grup[ay]
    if not any(s["il"] == "ANTALYA" for s in g):
        kontrol(f"(g) {ay} ANTALYA var", False)
kontrol("(g) ANTALYA her ay listede", all(any(s["il"] == "ANTALYA" for s in ay_grup[ay]) for ay in AYLAR))

print()
if hata:
    print(f"BAŞARISIZ: {len(hata)} kontrol kaldı")
    sys.exit(1)
print("TÜM KONTROLLER GEÇTİ")
sys.exit(0)
