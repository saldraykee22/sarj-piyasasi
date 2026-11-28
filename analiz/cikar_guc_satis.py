"""EPDK aylık raporlarından güç sınıfına göre soket dağılımını ve aylık EA satışını çıkarır.

Güç sınıfı grafiği yığılmış bir alan grafiğidir ve PDF'te sayı etiketleri seri sırasına
göre değil, sayfanın çizim sırasına göre dizilir. Bu yüzden seri sırasına güvenilmez:

  1. Lejanttaki renk kareleri soldan sağa okunur; sıra sınıf sırasıdır
     (1kW-11kW, 12kW-22kW, 23kW-50kW, 51kW-150kW, 151kW+).
  2. Grafikteki beş dolu alan katmanı bbox'larının alt kenarına göre alttan üste
     sıralanır. Renk eşleşmesiyle her katmanın hangi sınıf olduğu bulunur.
     Böylece "hangi sayı hangi sınıf" sorusu etiket sırasına değil renge dayanır.
  3. Her çeyreğin beş sayı etiketi y konumuna göre alttan üste dizilir; katman
     sırasıyla eşleştirilir.
  4. Son olarak eksen kalibrasyonuyla her etiketin y'si, kendi sınıfının kümülatif
     bant merkeziyle karşılaştırılır. Artık 1,5 pikseli geçerse betik durur.

EA satış grafiği 2023-06'dan rapor ayına kadar aylık satış adedini verir. Son değer
rapor ayına aittir; öncekiler geriye doğru aylara atanır. Etiketlerin y konumu
değerle doğrusal ilişkide olmalıdır (artık < 0,5 piksel), bu da okumayı doğrular.

Çıktılar:
  veri/guc_sinifi.csv  - (ceyrek, sinif, soket)
  veri/ea_satis.csv    - (ay, satis)
"""
import csv
import pathlib
import re
import sys

import pymupdf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cikar import ay_geri, sayi, seriler, tokenler  # noqa: E402

KOK = pathlib.Path(__file__).resolve().parent.parent
HAM = KOK / "veri" / "ham"
SON_RAPOR = "2026-10"
SINIFLAR = ["1kW-11kW", "12kW-22kW", "23kW-50kW", "51kW-150kW", "151kW+"]
SAYI = re.compile(r"\d{1,3}(\.\d{3})*")
CEYREK = re.compile(r"Ç([1-4])")
YIL = re.compile(r"\d{4}")


def sayfa_bul(doc, anahtar):
    for p in doc:
        if anahtar in p.get_text():
            return p
    return None


def dogru(xs, ys):
    """(x, y) çiftlerine en küçük kareler doğrusunu uydurur: y = eğim*x + kesim."""
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    pay = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    payda = sum((x - mx) ** 2 for x in xs)
    egim = pay / payda
    return egim, my - egim * mx


def ceyrek_merkezleri(pg):
    """Grafiğin x eksenindeki çeyrek etiketlerinin (merkez x, 'YYYY-Qn') listesi."""
    kelimeler = pg.get_text("words")
    merkezler = []
    for w in kelimeler:
        if not CEYREK.fullmatch(w[4]):
            continue
        # Aynı satırdaki en yakın yıl etiketi çeyreğin yılıdır.
        yillar = [u for u in kelimeler
                  if YIL.fullmatch(u[4]) and abs(u[1] - w[1]) < 2 and u[0] < w[0]]
        if not yillar:
            raise ValueError(f"çeyrek etiketi için yıl bulunamadı: {w[4]}")
        yillar.sort(key=lambda u: w[0] - u[0])
        merkezler.append(((yillar[0][0] + w[2]) / 2, f"{yillar[0][4]}-Q{w[4][1]}"))
    merkezler.sort()
    return merkezler


def eksen_oku(pg, veri_kelimeleri):
    """Soldaki değer eksenini (değer, y) olarak döndürür: 0, 2.000, 4.000 ..."""
    sol = min(w[0] for w in veri_kelimeleri)
    eksen = [(sayi(w[4]), w[1]) for w in pg.get_text("words")
             if SAYI.fullmatch(w[4]) and w[2] < sol]
    eksen.sort(key=lambda z: -z[1])
    if not eksen or eksen[0][0] != 0:
        raise ValueError("eksen 0 etiketi bulunamadı")
    dizi = [eksen[0]]
    for v, y in eksen[1:]:
        if v == dizi[-1][0] + 2000:
            dizi.append((v, y))
    return dizi


def lejant_renkleri(pg):
    """Lejanttaki renk karelerini soldan sağa döndürür (= sınıf sırası)."""
    kareler = [d for d in pg.get_drawings()
               if d["fill"] and 5 < d["rect"].width < 10 and 5 < d["rect"].height < 10]
    kareler.sort(key=lambda d: d["rect"].x0)
    if len(kareler) != 5:
        raise ValueError(f"lejantta 5 renk karesi beklenirdi, {len(kareler)} bulundu")
    return [tuple(round(c, 3) for c in d["fill"]) for d in kareler]


def katman_renkleri(pg):
    """Grafikteki beş dolu alan katmanını alttan üste renkleriyle döndürür."""
    alanlar = [d for d in pg.get_drawings()
               if d["fill"] and d["rect"].width > 300 and d["rect"].height > 20
               and tuple(round(c, 3) for c in d["fill"]) != (1.0, 1.0, 1.0)]
    alanlar.sort(key=lambda d: -d["rect"].y1)  # bbox alt kenarı: alttaki katman en büyük y
    if len(alanlar) != 5:
        raise ValueError(f"grafikte 5 dolu katman beklenirdi, {len(alanlar)} bulundu")
    return [tuple(round(c, 3) for c in d["fill"]) for d in alanlar]


def guc_oku(yol):
    """{çeyrek: {sınıf: soket}} döndürür."""
    doc = pymupdf.open(yol)
    pg = sayfa_bul(doc, "Güçlerine Göre")
    if pg is None:
        raise ValueError(f"{yol.stem}: güç sınıfı grafiği yok")

    merkezler = ceyrek_merkezleri(pg)
    ceyrekler = [m[1] for m in merkezler]
    xs = [m[0] for m in merkezler]

    # Sayı etiketleri: x merkezi bir çeyrek etiketiyle çakışan sayısal kelimeler.
    gruplar = [[] for _ in merkezler]
    veri_kelimeleri = []
    for w in pg.get_text("words"):
        if not SAYI.fullmatch(w[4]):
            continue
        cx = (w[0] + w[2]) / 2
        k = min(range(len(xs)), key=lambda i: abs(cx - xs[i]))
        if abs(cx - xs[k]) < 5:
            gruplar[k].append(w)
            veri_kelimeleri.append(w)
    for i, g in enumerate(gruplar):
        if len(g) != 5:
            raise ValueError(f"{yol.stem}: {ceyrekler[i]} için 5 etiket beklenirdi, {len(g)} var")

    # Lejant rengi -> sınıf; katman sırası -> sınıf.
    lejant = lejant_renkleri(pg)
    katman = katman_renkleri(pg)
    if set(lejant) != set(katman):
        raise ValueError(f"{yol.stem}: lejant renkleri ile alan renkleri eşleşmiyor")
    sinif_sirasi = [SINIFLAR[lejant.index(renk)] for renk in katman]  # alttan üste

    # Eksen kalibrasyonu ve geometri kontrolü.
    eksen = eksen_oku(pg, veri_kelimeleri)
    egim, kesisim = dogru([v for v, _ in eksen], [y for _, y in eksen])
    artik = max(abs(egim * v + kesisim - y) for v, y in eksen)
    if artik > 0.2:
        raise ValueError(f"{yol.stem}: eksen doğrusu tutmuyor (artık {artik:.3f})")

    sonuc = {}
    for i, ceyrek in enumerate(ceyrekler):
        etiketler = sorted(gruplar[i], key=lambda w: -w[1])  # alttan üste
        toplam = 0
        sonuc[ceyrek] = {}
        for k, w in enumerate(etiketler):
            deger = sayi(w[4])
            beklenen_y = egim * (toplam + deger / 2) + kesisim
            if abs(w[1] - beklenen_y) > 1.5:
                raise ValueError(
                    f"{yol.stem} {ceyrek} {sinif_sirasi[k]}: etiket y={w[1]:.1f}, "
                    f"beklenen {beklenen_y:.1f} (kümülatif bant merkezi tutmuyor)")
            sonuc[ceyrek][sinif_sirasi[k]] = deger
            toplam += deger
    return sonuc


def ea_oku(yol):
    """{ay: satış} döndürür (2023-06 ... rapor ayı)."""
    doc = pymupdf.open(yol)
    pg = sayfa_bul(doc, "Aylık EA Satış Adedi")
    if pg is None:
        raise ValueError(f"{yol.stem}: EA satış grafiği yok")
    yil, ay = map(int, yol.stem.split("-"))

    # Veri etiketleri eksenin 0 etiketinden önce gelir.
    sayisal = []
    for w in pg.get_text("words"):
        v = sayi(w[4])
        if v is None:
            continue
        if v == 0:
            break
        sayisal.append((v, w))

    n = (yil * 12 + ay) - (2023 * 12 + 6) + 1
    if len(sayisal) != n:
        raise ValueError(
            f"{yol.stem}: {n} ay beklenirdi, {len(sayisal)} sayı etiketi okundu "
            "(PDF'te bitişik yazılmış etiketler olabilir)")

    # Geometri: etiket y'si değerle doğrusal olmalı.
    xs = [w[0] for _, w in sayisal]
    if xs != sorted(xs):
        raise ValueError(f"{yol.stem}: EA etiketleri soldan sağa sıralı değil")
    egim, kesisim = dogru([v for v, _ in sayisal], [w[1] for _, w in sayisal])
    artik = max(abs(egim * v + kesisim - w[1]) for v, w in sayisal)
    if egim >= 0 or artik > 0.5:
        raise ValueError(f"{yol.stem}: EA etiketleri değerle doğrusal değil (artık {artik:.2f})")

    aylar = [ay_geri(yil, ay, n - 1 - i) for i in range(n)]
    return dict(zip(aylar, (v for v, _ in sayisal)))


def main():
    guc = guc_oku(HAM / f"{SON_RAPOR}.pdf")
    ea = ea_oku(HAM / f"{SON_RAPOR}.pdf")

    with open(KOK / "veri" / "guc_sinifi.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ceyrek", "sinif", "soket"])
        for ceyrek in sorted(guc):
            for sinif in SINIFLAR:
                w.writerow([ceyrek, sinif, guc[ceyrek][sinif]])

    with open(KOK / "veri" / "ea_satis.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ay", "satis"])
        for a in sorted(ea):
            w.writerow([a, ea[a]])

    print(f"{SON_RAPOR}.pdf: {len(guc)} çeyrek, {len(ea)} ay")
    for ceyrek in sorted(guc):
        satir = "  ".join(f"{s}={guc[ceyrek][s]}" for s in SINIFLAR)
        print(f"  {ceyrek}  {satir}")


if __name__ == "__main__":
    main()
