"""marka verisi için bağımsız kontroller.

Çalıştırma: python -I -X utf8 analiz/kontrol_marka.py
Hepsi geçerse çıkış kodu 0, biri kalırsa 1.

Kontroller PDF'in metin katmanındaki *başka* kanıtlarla yapılır:
  - (a) soket tablosunun AC/DC ve marka eşlemesi, (b) pazar payı grafiklerinde
    yazılı yüzdelerle karşılaştırılır (grafikte marka adı yok, yüzdeler var).
  - (c) tüketim değerleri, bir sonraki sayfadaki tüketim payı yüzdeleriyle
    karşılaştırılır.
Kontroller çıkarma betiğinin fonksiyonlarını kullanmaz; sayfaları yeniden açar.
"""
import csv
import pathlib
import re
import sys

import pymupdf

KOK = pathlib.Path(__file__).resolve().parent.parent
HAM = KOK / "veri" / "ham"
TOL = 0.06  # yüzdeler 1 ondalığa yuvarlandığı için

hatalar = []
kontrol = [0]


def kontrol_et(ad, kosul, ayrinti=""):
    kontrol[0] += 1
    if kosul:
        print(f"  OK   {ad}")
    else:
        print(f"  HATA {ad} {ayrinti}")
        hatalar.append(f"{ad} {ayrinti}")


def sayi(t):
    t = t.strip().rstrip("%")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        return int(t.replace(".", ""))
    if re.fullmatch(r"\d+", t):
        return int(t)
    if re.fullmatch(r"\d+(\.\d{3})*,\d+", t):
        return float(t.replace(".", "").replace(",", "."))
    return None


def sayfa_bul(doc, *anahtarlar):
    for p in doc:
        t = p.get_text()
        if all(a in t for a in anahtarlar):
            return p
    return None


def eksen(dr):
    aday = [x for x in dr if x["type"] == "s" and x["rect"].width > 300
            and abs(x["rect"].height) < 1.5]
    return max(a["rect"].y0 for a in aday) if aday else None


def yuzdeler(p, sol, ust, alt):
    out = []
    for w in p.get_text("words"):
        if w[4].endswith("%") and w[0] > sol and w[1] > ust and w[1] < alt:
            v = sayi(w[4][:-1])
            if v is not None:
                out.append(v)
    return out


def csv_oku(ad):
    with open(KOK / "veri" / ad, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    soket = csv_oku("marka_soket.csv")
    tuketim = csv_oku("marka_tuketim.csv")
    yogun = csv_oku("yogunlasma.csv")
    aylik = {s["ay"]: s for s in csv_oku("aylik.csv")}
    acdc = {s["ay"]: s for s in csv_oku("ac_dc.csv")}

    aylar = sorted({x["ay"] for x in soket})
    print("1) Dosya bütünlüğü")
    kontrol_et("soket: 29 ay", len(aylar) == 29, f"({len(aylar)})")
    kontrol_et("soket: aylar 2024-06…2026-10",
               aylar[0] == "2024-06" and aylar[-1] == "2026-10", f"({aylar[0]}, {aylar[-1]})")
    eksik = [a for a in aylar if len([x for x in soket if x["ay"] == a]) != 10]
    kontrol_et("soket: her ay 10 marka", not eksik, str(eksik))
    tk_aylar = sorted({x["ay"] for x in tuketim})
    kontrol_et("tüketim: 16 ay (2025-07…2026-10)", tk_aylar[0] == "2025-07"
               and tk_aylar[-1] == "2026-10" and len(tk_aylar) == 16, str(tk_aylar[:1] + tk_aylar[-1:]))

    print("2) Soket tablosu: toplamlar (veri/aylik.csv ile)")
    for ay in aylar:
        satir = [x for x in soket if x["ay"] == ay]
        ac = sum(int(x["soket_ac"] or 0) for x in satir)
        dc = sum(int(x["soket_dc"] or 0) for x in satir)
        ta, td, tt = int(aylik[ay]["soket_ac"]), int(aylik[ay]["soket_dc"]), int(aylik[ay]["soket_toplam"])
        if not (ac <= ta and dc <= td and ac + dc <= tt and ac > 0 and dc > 0):
            kontrol_et(f"{ay} toplam tutarlılığı", False, f"ac {ac}/{ta} dc {dc}/{td}")

    print("3) (b) yazılı pazar payları ↔ CSV'den hesaplanan paylar")
    eslesmeyen = []
    for ay in aylar:
        satir = [x for x in soket if x["ay"] == ay]
        ta, td, tt = int(aylik[ay]["soket_ac"]), int(aylik[ay]["soket_dc"]), int(aylik[ay]["soket_toplam"])
        top = [(int(x["soket_ac"] or 0) + int(x["soket_dc"] or 0)) for x in satir]
        pac = [int(x["soket_ac"] or 0) for x in satir]
        pdc = [int(x["soket_dc"] or 0) for x in satir]
        doc = pymupdf.open(HAM / f"{ay}.pdf")
        p = sayfa_bul(doc, "Soket Sayısı Bazında Pazar Payları")
        if p is None:
            kontrol_et(f"{ay} pay sayfası bulundu", False)
            continue
        # Grafik çerçevelerinden yüzdeleri oku, başlıkla eşleştir
        dr = p.get_drawings()
        cerceveler = []
        for x in dr:
            r = x["rect"]
            if r.width > 120 and r.height > 120 and x["type"] in ("f", "s"):
                if not any(abs(r.x0 - s.x0) < 2 and abs(r.y0 - s.y0) < 2 for s in cerceveler):
                    cerceveler.append(r)
        bulunan = {}
        for r in cerceveler:
            ic = [w for w in p.get_text("words")
                  if r.x0 - 1 <= w[0] <= r.x1 and r.y0 - 1 <= w[1] <= r.y1]
            baslik = " ".join(w[4] for w in ic)
            yz = sorted([sayi(w[4][:-1]) for w in ic if w[4].endswith("%")
                         and sayi(w[4][:-1]) is not None], reverse=True)
            if not yz:
                continue
            if "Toplam" in baslik:
                bulunan["Toplam"] = yz
            elif re.search(r"\bAC\b", baslik):
                bulunan["AC"] = yz
            elif re.search(r"\bDC\b", baslik):
                bulunan["DC"] = yz
        for anahtar, degerler, taban in [("Toplam", top, tt), ("AC", pac, ta), ("DC", pdc, td)]:
            if anahtar not in bulunan:
                continue
            hesap = sorted([100 * v / taban for v in degerler], reverse=True)
            yazili = bulunan[anahtar]
            if anahtar == "Toplam":
                # Toplam payları, aynı sıradaki markaların toplam soket payıdır:
                # konum bazında birebir karşılaştırılır.
                fark = max(abs(h - y) for h, y in zip(hesap, yazili)) if yazili else 0
                kontrol_et(f"{ay} {anahtar} payları (sıralı)", fark <= TOL,
                           f"hesap {[round(h,1) for h in hesap[:len(yazili)]]} ≠ yazılı {yazili}")
            else:
                # AC/DC pasta grafikleri tüm markaları sıralar; ilk on toplam marka
                # listesinde olmayan bir marka da ilk sıralarda yer alabilir.
                # Bu yüzden yazılı en büyük iki değerin hesaplanan paylarda
                # karşılığı aranır (AC/DC ataması yanlışsa bu tutmaz).
                for j, y in enumerate(yazili[:2]):
                    if not any(abs(h - y) <= 0.11 for h in hesap):
                        kontrol_et(f"{ay} {anahtar} {j+1}. pay", False,
                                   f"yazılı {y}, hesapta yok {[round(h,1) for h in hesap]}")
                        break
                kalan = [y for y in yazili if not any(abs(h - y) <= 0.11 for h in hesap)]
                if kalan:
                    eslesmeyen.append((ay, anahtar, kalan, round(min(hesap), 1)))

    print("4) (c) tüketim: yazılı paylar ve toplam")
    for ay in tk_aylar:
        satir = [x for x in tuketim if x["ay"] == ay]
        toplam = float(acdc[ay]["enerji_ac_mwh"]) + float(acdc[ay]["enerji_dc_mwh"])
        mwh = [float(x["tuketim_mwh"]) for x in satir]
        kontrol_et(f"{ay} tüketim azalan", all(a >= b for a, b in zip(mwh, mwh[1:])))
        kontrol_et(f"{ay} tüketim ≤ toplam", sum(mwh) <= toplam,
                   f"{sum(mwh):.0f} > {toplam:.0f}")
        doc = pymupdf.open(HAM / f"{ay}.pdf")
        p = sayfa_bul(doc, "Tüketim Payları")
        if p is None:
            # 2025-07'de başlık farklı: tüketim grafiğinden sonraki sayfa
            p = sayfa_bul(doc, "Şarj İstasyonlarındaki Elektrik Tüketimi (MWh)")
            if p is not None and p.number + 1 < len(doc):
                p = doc[p.number + 1]
        if p is None:
            kontrol_et(f"{ay} tüketim payı sayfası", False)
            continue
        # Eksen yüzde işaretleri (%0, %5...) veri değildir: grafikteki sütun
        # alanının x aralığı dışında kalırlar.
        cubuklar = [x for x in p.get_drawings()
                    if x["type"] in ("f", "fs") and x.get("fill")
                    and x["items"] and all(it[0] == "re" for it in x["items"])
                    and len(x["items"]) >= 8]
        sol = min(x["rect"].x0 for x in cubuklar) - 8 if cubuklar else 70
        yz = sorted([sayi(w[4][:-1]) for w in p.get_text("words")
                     if w[4].endswith("%") and sayi(w[4][:-1]) is not None
                     and w[0] >= sol], reverse=True)
        # İlk N tanesi marka payı (kalanı eksen işaretleridir)
        yz = yz[:len(satir)]
        hesap = [100 * m / toplam for m in mwh]
        fark = max(abs(h - y) for h, y in zip(hesap, yz)) if yz else 0
        kontrol_et(f"{ay} tüketim payları", len(yz) == len(satir) and fark <= TOL,
                   f"hesap {[round(h,2) for h in hesap]} ≠ yazılı {yz}")

    print("5) Yoğunlaşma (CR) yeniden hesaplandı")
    for s in yogun:
        ay = s["ay"]
        satir = [x for x in soket if x["ay"] == ay]
        top = int(aylik[ay]["soket_toplam"])
        for k, alan in [(1, "cr1"), (3, "cr3"), (5, "cr5")]:
            hesap = 100 * sum(int(x["soket_ac"] or 0) + int(x["soket_dc"] or 0) for x in satir[:k]) / top
            kontrol_et(f"{ay} {alan}_soket", abs(hesap - float(s[f"{alan}_soket"])) < 0.02,
                       f"{hesap:.2f} ≠ {s[f'{alan}_soket']}")
        t = [x for x in tuketim if x["ay"] == ay]
        if t:
            toplam = float(acdc[ay]["enerji_ac_mwh"]) + float(acdc[ay]["enerji_dc_mwh"])
            for k, alan in [(1, "cr1"), (3, "cr3"), (5, "cr5")]:
                hesap = 100 * sum(float(x["tuketim_mwh"]) for x in t[:k]) / toplam
                kontrol_et(f"{ay} {alan}_tuketim", abs(hesap - float(s[f"{alan}_tuketim"])) < 0.02,
                           f"{hesap:.2f} ≠ {s[f'{alan}_tuketim']}")

    print("6) Elle doğrulama: ham tokenler")
    doc = pymupdf.open(HAM / "2026-10.pdf")
    p = sayfa_bul(doc, "Lisansı Sahiplerinin Soket Sayıları")
    toks = [w[4] for w in p.get_text("words")
            if re.fullmatch(r"\d+(\.\d{3})*", w[4])]
    print("   2026-10 soket grafiği sayı tokenleri (ilk 12):", toks[:12])
    z = [x for x in soket if x["ay"] == "2026-10" and x["marka"] == "Zes"][0]
    kontrol_et("2026-10 Zes = 2861/2726",
               int(z["soket_ac"]) == 2861 and int(z["soket_dc"]) == 2726,
               f"({z['soket_ac']}/{z['soket_dc']})")
    # 2026-10 tüketim: Trugo 18.718 MWh
    p = sayfa_bul(doc, "Şarj İstasyonlarındaki Elektrik Tüketimi (MWh)")
    toks = [w[4] for w in p.get_text("words") if re.fullmatch(r"\d{1,3}(\.\d{3})*", w[4])]
    print("   2026-10 tüketim grafiği sayı tokenleri (ilk 8):", toks[:8])
    t = [x for x in tuketim if x["ay"] == "2026-10" and x["marka"] == "Trugo"][0]
    kontrol_et("2026-10 Trugo = 18.718 MWh", float(t["tuketim_mwh"]) == 18718.0,
               t["tuketim_mwh"])
    # 2026-10 soket grafiğinde marka adları metin olarak okunabiliyor
    p = sayfa_bul(doc, "Lisansı Sahiplerinin Soket Sayıları")
    kelimeler = {w[4] for w in p.get_text("words")}
    for ad in ["Zes", "Trugo", "Voltrun", "Wat", "Eşarj", "Zeplin", "Otopriz",
               "Oncharge", "Astor", "Eka"]:
        kontrol_et(f"2026-10 etiket metni: {ad}", ad in kelimeler)
    isimler = [x["marka"] for x in soket if x["ay"] == "2026-10"]
    kontrol_et("2026-10 çok kelimeli adlar",
               "Zeplin Car Rental" in isimler and "Eka Enerji" in isimler, str(isimler))

    # 2025-01 soket grafiği: ham token sırası AC dizisi sonra DC dizisi
    doc = pymupdf.open(HAM / "2025-01.pdf")
    p = sayfa_bul(doc, "Lisansı Sahiplerinin Soket Sayıları")
    toks = [w[4] for w in p.get_text("words") if re.fullmatch(r"\d+", w[4])]
    print("   2025-01 soket grafiği sayı tokenleri (ilk 12):", toks[:12])
    z = [x for x in soket if x["ay"] == "2025-01" and x["marka"] == "Zes"][0]
    kontrol_et("2025-01 Zes = 3140/1209",
               int(z["soket_ac"]) == 3140 and int(z["soket_dc"]) == 1209,
               f"({z['soket_ac']}/{z['soket_dc']})")

    # 2025-08 tüketim grafiği: Trugo 13.486 MWh
    doc = pymupdf.open(HAM / "2025-08.pdf")
    p = sayfa_bul(doc, "Şarj İstasyonlarındaki Elektrik Tüketimi (MWh)")
    toks = [w[4] for w in p.get_text("words") if re.fullmatch(r"\d{1,3}(\.\d{3})*", w[4])]
    print("   2025-08 tüketim grafiği sayı tokenleri (ilk 4):", toks[:4])
    t = [x for x in tuketim if x["ay"] == "2025-08" and x["marka"] == "Trugo"][0]
    kontrol_et("2025-08 Trugo = 13.486 MWh", float(t["tuketim_mwh"]) == 13486.0,
               t["tuketim_mwh"])

    if eslesmeyen:
        print("\nBilgi: AC/DC pasta grafiklerinde eşleşmeyen yazılı değerler")
        print("   (pasta tüm markaları sıralar; ilk on toplam markada olmayan bir marka")
        print("    ya da EPDK'nın etiketi gizlediği bir dilim olabilir)")
        for ay, anahtar, kalan, en_kucuk in eslesmeyen:
            print(f"   {ay} {anahtar}: {kalan} (hesaplanan en küçük pay {en_kucuk})")

    print(f"\n{len(hatalar)} hata / {kontrol[0]} kontrol")
    if hatalar:
        sys.exit(1)


if __name__ == "__main__":
    main()
