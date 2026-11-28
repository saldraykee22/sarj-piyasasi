"""Güç sınıfı ve EA satışı çıkarımının bağımsız kontrolleri.
Herhangi biri başarısızsa çıkış kodu 1.

1. CSV yapısı: 12 çeyrek x 5 sınıf; 41 ay; eksiksiz ve sayısal.
2. 2026-10 raporu, sayfa 5: metin sırasıyla 5x12 etiket -> CSV ile aynı.
3. Lejant renk sırası = yığın katman sırası (26 raporun hepsinde).
4. Geometri: her etiketin y'si, kendi sınıfının kümülatif bant merkezinde (artık < 1,5 px).
5. Toplam kısıtı: beş sınıfın toplamı ile soket_toplam arasındaki fark, belgelenen
   değerlerle birebir aynı (EPDK grafiği 12 çeyreğin 6'sında toplamla tutmuyor).
6. AC/DC kısıtı: (1-11)+(12-22) ile soket_ac, kalan üç sınıf ile soket_dc farkı,
   belgelenen değerlerle aynı.
7. Raporlar arası güç serisi: her rapordaki değer CSV ile aynı; tek istisna
   belgelenen iki revizyon (2024-11'e kadar 12-22 kW serisi; 2026-06..08 2026-Q2).
8. EA satışı: 26 raporun rakam akışı CSV ile aynı; tek istisna 2025-08 raporundaki
   2025-08 değeri (18.993 -> sonraki raporlarda 18.908).
9. Elle doğrulama: iki değerin ham PDF etiketleri yazdırılır.
"""
import csv
import collections
import pathlib
import re
import sys

import pymupdf

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from cikar import ay_geri, sayi, seriler, tokenler  # noqa: E402

KOK = pathlib.Path(__file__).resolve().parent.parent
HAM = KOK / "veri" / "ham"
SON_RAPOR = "2026-10"
SINIFLAR = ["1kW-11kW", "12kW-22kW", "23kW-50kW", "51kW-150kW", "151kW+"]
SAYI = re.compile(r"\d{1,3}(\.\d{3})*")
CEYREK = re.compile(r"Ç([1-4])")
YIL = re.compile(r"\d{4}")
hata = 0


def kontrol(ad, kosul, detay=""):
    global hata
    print(("GEÇTİ " if kosul else "KALDI ") + ad + (f"  ({detay})" if detay else ""))
    if not kosul:
        hata += 1


def sayfa_bul(doc, anahtar):
    for p in doc:
        if anahtar in p.get_text():
            return p
    return None


def dogru(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    egim = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return egim, my - egim * mx


def ceyrek_etiketleri(pg):
    """('YYYY-Qn' listesi soldan sağa, çeyrek etiketi merkezleri)."""
    kelimeler = pg.get_text("words")
    etiket = []
    for w in kelimeler:
        if not CEYREK.fullmatch(w[4]):
            continue
        yillar = [u for u in kelimeler
                  if YIL.fullmatch(u[4]) and abs(u[1] - w[1]) < 2 and u[0] < w[0]]
        if not yillar:
            raise ValueError("çeyrek etiketi için yıl bulunamadı")
        yillar.sort(key=lambda u: w[0] - u[0])
        etiket.append(((yillar[0][0] + w[2]) / 2, f"{yillar[0][4]}-Q{w[4][1]}"))
    etiket.sort()
    return [e[1] for e in etiket], [e[0] for e in etiket]


def guc_metin(pg):
    """Sayfa 5 etiketlerini metin sırasıyla 5 seriye böler (renk/geometriden bağımsız)."""
    veri = seriler(tokenler(pg))[0]
    ceyrekler, _ = ceyrek_etiketleri(pg)
    n = len(ceyrekler)
    if len(veri) != 5 * n:
        raise ValueError(f"{len(veri)} etiket, {n} çeyrek (5x{n} beklenirdi)")
    return {c: {SINIFLAR[s]: veri[s * n + i] for s in range(5)}
            for i, c in enumerate(ceyrekler)}


def ea_tokenlari(pg):
    """EA grafiğinin veri etiketlerini metin sırasıyla rakam dizisi olarak döndürür."""
    parcalar = []
    for t in tokenler(pg):
        v = sayi(t)
        if v is None:
            continue
        if v == 0:  # eksenin 0 etiketi
            break
        parcalar.append(t)
    return "".join(parcalar)


def aylik_oku():
    with open(KOK / "veri" / "aylik.csv", encoding="utf-8") as f:
        return {r["ay"]: r for r in csv.DictReader(f)}


def ay_araligi(bas, son):
    y, m = map(int, bas.split("-"))
    y2, m2 = map(int, son.split("-"))
    aylar = []
    while (y, m) <= (y2, m2):
        aylar.append(f"{y}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return aylar


# --- CSV yapısı ------------------------------------------------------------
with open(KOK / "veri" / "guc_sinifi.csv", encoding="utf-8") as f:
    guc_satir = list(csv.DictReader(f))
with open(KOK / "veri" / "ea_satis.csv", encoding="utf-8") as f:
    ea_satir = list(csv.DictReader(f))

ceyrekler_csv = sorted({r["ceyrek"] for r in guc_satir})
guc = {c: {} for c in ceyrekler_csv}
for r in guc_satir:
    guc[r["ceyrek"]][r["sinif"]] = int(r["soket"])
ea = {r["ay"]: int(r["satis"]) for r in ea_satir}

kontrol("güç CSV: 60 satır", len(guc_satir) == 60, str(len(guc_satir)))
kontrol("güç CSV: 12 çeyrek (2023-Q4 … 2026-Q3)",
        ceyrekler_csv == [f"{y}-Q{q}" for y, q in
                          [(2023, 4)] + [(y, q) for y in (2024, 2025) for q in (1, 2, 3, 4)]
                          + [(2026, 1), (2026, 2), (2026, 3)]], str(ceyrekler_csv))
kontrol("güç CSV: her çeyrekte 5 sınıf",
        all(list(guc[c]) and set(guc[c]) == set(SINIFLAR) for c in ceyrekler_csv))
kontrol("güç CSV: tüm değerler pozitif tam sayı",
        all(isinstance(v, int) and v > 0 for c in guc for v in guc[c].values()))
kontrol("EA CSV: 41 ay (2023-06 … 2026-10)", sorted(ea) == ay_araligi("2023-06", "2026-10"),
        f"{len(ea)} ay")
kontrol("EA CSV: tüm değerler pozitif tam sayı", all(v > 0 for v in ea.values()))

# --- 2026-10 kaynak eşitliği (metin sırası) --------------------------------
doc = pymupdf.open(HAM / f"{SON_RAPOR}.pdf")
pg5 = sayfa_bul(doc, "Güçlerine Göre")
metin = guc_metin(pg5)
kontrol("2026-10 s.5 metin sırası = CSV", metin == guc,
        "" if metin == guc else "farklı çeyrek/sınıf var")

pg3 = sayfa_bul(doc, "Aylık EA Satış Adedi")
ea_2026_10 = ea_tokenlari(pg3)
hedef = "".join(str(ea[a]) for a in sorted(ea))
kontrol("2026-10 s.3 EA rakam akışı = CSV", ea_2026_10 == hedef)

# 2026-10 EA x ekseni: 41 ay etiketi, 2023-06 … 2026-10
AY_ADLARI = {"Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
             "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"}
satirlar = collections.defaultdict(list)
for w in pg3.get_text("words"):
    if w[4] in AY_ADLARI or re.fullmatch(r"\d{2}", w[4]):
        satirlar[round(w[1], 1)].append((w[0], w[4]))
ay_satiri = max(satirlar.values(), key=len)
ay_etiketleri = [t for _, t in sorted(ay_satiri)]
kontrol("2026-10 EA x ekseni 41 ay (06 … 10)",
        len(ay_etiketleri) == 41 and ay_etiketleri[0] == "06" and ay_etiketleri[-1] == "10",
        f"{len(ay_etiketleri)} etiket, ilk {ay_etiketleri[0]}, son {ay_etiketleri[-1]}")

# --- Lejant rengi = yığın katmanı (tüm raporlar) ---------------------------
renk_ok = []
for yol in sorted(HAM.glob("*.pdf")):
    d = pymupdf.open(yol)
    p = sayfa_bul(d, "Güçlerine Göre")
    if p is None:
        continue
    kareler = [z for z in p.get_drawings()
               if z["fill"] and 5 < z["rect"].width < 10 and 5 < z["rect"].height < 10]
    kareler.sort(key=lambda z: z["rect"].x0)
    alanlar = [z for z in p.get_drawings()
               if z["fill"] and z["rect"].width > 300 and z["rect"].height > 20
               and tuple(round(c, 3) for c in z["fill"]) != (1.0, 1.0, 1.0)]
    alanlar.sort(key=lambda z: -z["rect"].y1)
    renk_ok.append(
        len(kareler) == 5 and len(alanlar) == 5
        and [tuple(round(c, 3) for c in z["fill"]) for z in kareler]
        == [tuple(round(c, 3) for c in z["fill"]) for z in alanlar])
kontrol("26 raporda lejant renk sırası = katman sırası", all(renk_ok), f"{sum(renk_ok)}/26")

# 2026-10 lejant metinleri soldan sağa sınıf sırası
lejant_metin = [w[4] for w in sorted(
    (w for w in pg5.get_text("words") if "kW" in w[4]), key=lambda w: w[0])]
kontrol("2026-10 lejant metni = sınıf sırası", lejant_metin == SINIFLAR, str(lejant_metin))

# --- Geometri: etiket y'si kümülatif bant merkezinde -----------------------
artik_px = 0.0
for yol in sorted(HAM.glob("*.pdf")):
    d = pymupdf.open(yol)
    p = sayfa_bul(d, "Güçlerine Göre")
    if p is None:
        continue
    cq, xs = ceyrek_etiketleri(p)
    kelimeler = p.get_text("words")
    sayisal = [w for w in kelimeler if SAYI.fullmatch(w[4])]
    gruplar = [[] for _ in cq]
    for w in sayisal:
        cx = (w[0] + w[2]) / 2
        k = min(range(len(xs)), key=lambda i: abs(cx - xs[i]))
        if abs(cx - xs[k]) < 5:
            gruplar[k].append(w)
    if [len(g) for g in gruplar] != [5] * len(cq):
        artik_px = 99
        break
    sol = min(w[0] for w in sum(gruplar, []))
    eksen = [(sayi(w[4]), w[1]) for w in kelimeler if SAYI.fullmatch(w[4]) and w[2] < sol]
    eksen.sort(key=lambda z: -z[1])
    dizi = [eksen[0]]
    for v, y in eksen[1:]:
        if v == dizi[-1][0] + 2000:
            dizi.append((v, y))
    egim, kesisim = dogru([v for v, _ in dizi], [y for _, y in dizi])
    degerler = guc_metin(p)
    for i, c in enumerate(cq):
        toplam = 0
        for w in sorted(gruplar[i], key=lambda w: -w[1]):
            deger = sayi(w[4])
            beklenen = egim * (toplam + deger / 2) + kesisim
            artik_px = max(artik_px, abs(w[1] - beklenen))
            toplam += deger
kontrol("26 raporda etiket y = kümülatif bant merkezi (< 1,5 px)", artik_px < 1.5,
        f"en büyük artık {artik_px:.2f} px")

# --- Toplam ve AC/DC kısıtları --------------------------------------------
BEKLENEN = {
    # çeyrek: (toplam farkı, AC farkı, DC farkı)  [grafik toplamı - aylık.csv]
    "2023-Q4": (+222, +121, +101),
    "2024-Q1": (-104, -75, -29),
    "2024-Q2": (-365, -163, -202),
    "2024-Q3": (+646, +643, +3),
    "2024-Q4": (-3, -20, +17),
    "2025-Q1": (0, -19, +19),
    "2025-Q2": (0, -14, +14),
    "2025-Q3": (-1, -11, +10),
    "2025-Q4": (0, -106, +106),
    "2026-Q1": (0, -123, +123),
    "2026-Q2": (+44, -132, +176),
    "2026-Q3": (+44, -166, +210),
}
ay = aylik_oku()
ceyrek_ay = {"2023-Q4": "2023-12", "2024-Q1": "2024-03", "2024-Q2": "2024-06",
             "2024-Q3": "2024-09", "2024-Q4": "2024-12", "2025-Q1": "2025-03",
             "2025-Q2": "2025-06", "2025-Q3": "2025-09", "2025-Q4": "2025-12",
             "2026-Q1": "2026-03", "2026-Q2": "2026-06", "2026-Q3": "2026-09"}
print("\nçeyrek      sınıf_t   soket_t   fark |  AC(1+2)  soket_ac   fark |  DC(3+4+5) soket_dc   fark")
for c in ceyrekler_csv:
    a = ceyrek_ay[c]
    s = sum(guc[c].values())
    ac = guc[c]["1kW-11kW"] + guc[c]["12kW-22kW"]
    dc = guc[c]["23kW-50kW"] + guc[c]["51kW-150kW"] + guc[c]["151kW+"]
    t = int(ay[a]["soket_toplam"])
    ac_t = int(ay[a]["soket_ac"])
    dc_t = int(ay[a]["soket_dc"])
    print(f"{c}  {s:7d}  {t:7d}  {s - t:+5d} | {ac:8d}  {ac_t:8d}  {ac - ac_t:+6d} | "
          f"{dc:9d}  {dc_t:7d}  {dc - dc_t:+5d}")
    kontrol(f"{c} toplam/AC/DC farkı belgelenenle aynı",
            (s - t, ac - ac_t, dc - dc_t) == BEKLENEN[c],
            f"{(s - t, ac - ac_t, dc - dc_t)} / {BEKLENEN[c]}")
tam = [c for c in ceyrekler_csv
       if sum(guc[c].values()) == int(ay[ceyrek_ay[c]]["soket_toplam"])]
print(f"toplam kısıtı birebir tutan çeyrekler: {tam} ({len(tam)}/12)")
kontrol("toplam kısıtı en az 4 çeyrekte birebir", len(tam) >= 4, f"{len(tam)}/12")

# --- Raporlar arası güç serisi --------------------------------------------
# 2024-09..2024-11 raporları 12-22 kW serisini eski haliyle gösteriyor; 2024-12'de revize edildi.
ESKI_1222 = {"2023-Q3": 5754, "2023-Q4": 6997, "2024-Q1": 9036, "2024-Q2": 10375,
             "2024-Q3": 11723}
# 2026-Q2 2026-06..2026-08 raporlarında eski; 2026-09'da revize edildi.
ESKI_2026Q2 = {"1kW-11kW": 5823, "12kW-22kW": 19456, "151kW+": 9327}
fark_ok = True
for yol in sorted(HAM.glob("*.pdf")):
    d = pymupdf.open(yol)
    p = sayfa_bul(d, "Güçlerine Göre")
    if p is None:
        continue
    rapor = yol.stem
    ic = guc_metin(p)
    for c, siniflar in ic.items():
        if c not in guc:
            continue  # 2023-Q3 yalnız eski raporlarda var, CSV kapsamı 2023-Q4'ten başlar
        for s, v in siniflar.items():
            beklenen = guc[c][s]
            if rapor in ("2024-09", "2024-10", "2024-11") and c in ESKI_1222 \
                    and s == "12kW-22kW":
                beklenen = ESKI_1222[c]
            if rapor in ("2026-06", "2026-07", "2026-08") and c == "2026-Q2" \
                    and s in ESKI_2026Q2:
                beklenen = ESKI_2026Q2[s]
            if v != beklenen:
                fark_ok = False
                print(f"  BEKLENMEYEN FARK {rapor} {c} {s}: {v} (beklenen {beklenen})")
kontrol("26 rapor güç serisi CSV ile uyumlu (2 belgelenen revizyon hariç)", fark_ok)

# --- EA satışı: raporlar arası rakam akışı --------------------------------
EA_REVIZYON = {"2025-08": 18993}  # 2025-08 raporu; sonraki raporlarda 18.908
ea_ok = True
for yol in sorted(HAM.glob("*.pdf")):
    d = pymupdf.open(yol)
    p = sayfa_bul(d, "Aylık EA Satış Adedi")
    if p is None:
        continue
    y, m = map(int, yol.stem.split("-"))
    aylar = ay_araligi("2023-06", f"{y}-{m:02d}")
    hedef = "".join(str(EA_REVIZYON[a] if (yol.stem == "2025-08" and a in EA_REVIZYON)
                    else ea[a]) for a in aylar)
    akis = ea_tokenlari(p)
    if akis != hedef:
        ea_ok = False
        print(f"  BEKLENMEYEN EA FARKI {yol.stem}: akış {akis} ≠ {hedef}")
kontrol("26 rapor EA akışı CSV ile uyumlu (1 belgelenen revizyon hariç)", ea_ok)

# EA geometrisi (2026-10): etiket y'si değerle doğrusal
etiketler = []
for w in pg3.get_text("words"):
    v = sayi(w[4])
    if v is None:
        continue
    if v == 0:
        break
    etiketler.append((v, w[1]))
eg, ks = dogru([v for v, _ in etiketler], [y for _, y in etiketler])
res = max(abs(eg * v + ks - y) for v, y in etiketler)
kontrol("2026-10 EA etiketleri değerle doğrusal (artık < 0,5 px)", res < 0.5,
        f"{res:.3f} px, eğim {eg:.5f}")
kontrol("2026-10 EA: 41 etiket", len(etiketler) == 41, str(len(etiketler)))

# --- EA stok farkı (bilgi) ------------------------------------------------
print("\nay       satış   ea_sayisi  stok_farkı   satış-stok")
tum_aylar = ay_araligi("2023-06", "2026-10")
for i, a in enumerate(sorted(ea)):
    if i == 0:
        print(f"{a}  {ea[a]:7d}   {ay[a]['ea_sayisi']:>8}   {'-':>8}   {'-':>9}")
        continue
    fark = int(ay[a]["ea_sayisi"]) - int(ay[tum_aylar[i - 1]]["ea_sayisi"])
    print(f"{a}  {ea[a]:7d}   {ay[a]['ea_sayisi']:>8}   {fark:8d}   {ea[a] - fark:+9d}")

# --- Elle doğrulama (ham etiketler) --------------------------------------
print("\nELLE DOĞRULAMA 1 — 2026-10 s.5, metin sırasıyla ham sayı etiketleri:")
ham5 = [w[4] for w in pg5.get_text("words") if SAYI.fullmatch(w[4])]
print(" ", " ".join(ham5[:12]))
print(" ", " ".join(ham5[36:48]), " <- 51kW-150kW serisi; son değer 10.320 = 2026-Q3")
print("  CSV:", guc["2026-Q3"]["51kW-150kW"])

print("\nELLE DOĞRULAMA 2 — 2026-10 s.3, metin sırasıyla ham sayı etiketleri:")
ham3 = [w[4] for w in pg3.get_text("words") if re.fullmatch(r"\d+", w[4])]
print(" ", " ".join(ham3[:10]), "...", " ".join(ham3[37:41]))
print("  son 4 değer 2026-07 … 2026-10; CSV:", [ea[a] for a in ("2026-07", "2026-08",
                                                                 "2026-09", "2026-10")])

print("\nSONUÇ:", "TÜM KONTROLLER GEÇTİ" if not hata else f"{hata} KONTROL KALDI")
sys.exit(1 if hata else 0)
