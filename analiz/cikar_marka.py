"""EPDK aylık şarj raporlarından marka bazlı soket ve tüketim verilerini çıkarır.

Her rapor iki marka tablosu taşır:

  (a) "Şarj Ağı İşletmeci Lisansı Sahipleri... (İlk On Marka)" - yığılmış çubuk
      grafik: AC (koyu) ve DC (açık) soket sayıları.
  (c) Temmuz 2025'ten itibaren "Şarj İstasyonlarındaki Elektrik Tüketimi (MWh)"
      ve bir sonraki sayfada tüketim payları.

Bu betik değerleri grafikteki metin etiketlerinden okur. AC/DC ayrımı sıraya
güvenmeden yapılır: her sayı, çubuk dikdörtgenlerinden hangisinin içine
düştüğüne göre AC veya DC'ye atanır; marka ise sayının x konumuna en yakın
kategori etiketidir.

2026-10 hariç tüm raporlarda çubuk grafiklerin marka etiketleri metin değil,
vektör eğri (path) olarak çizilmiş; PyMuPDF bunları okuyamıyor. O ayların
marka adları sayfa görüntüsünden elle okundu (rapora bakınız) ve ADLAR
sözlüğüne yazıldı.

Çıktılar:
  veri/marka_soket.csv    - ay, sira, marka, soket_ac, soket_dc
  veri/marka_tuketim.csv  - ay, sira, marka, tuketim_mwh, pay_yuzde
  veri/yogunlasma.csv     - ay, cr1_soket, cr3_soket, cr5_soket,
                            cr1_tuketim, cr3_tuketim, cr5_tuketim
"""
import csv
import pathlib
import re
import sys

import pymupdf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cikar import HAM, KOK, sayi  # noqa: E402

# Çubuk renkleri (EPDK grafikleri tüm raporlarda aynı iki tonu kullanıyor)
AC_RENK = (0.180, 0.557, 0.659)
DC_RENK = (0.584, 0.820, 0.886)

# Soket grafiği marka etiketleri (sayfa görüntüsünden okundu; 2026-10 metinden)
ADLAR = {
    "2024-06": ["ZES", "EŞARJ", "VOLTRUN", "TRUGO", "ASTOR", "BEEFULL", "OTOJET",
                "SHARZ.NET", "EN YAKIT", "AKSA ŞARJ"],
    "2024-07": ["ZES", "EŞARJ", "VOLTRUN", "TRUGO", "ASTOR", "BEEFULL", "OTOJET",
                "SHARZ.NET", "EN YAKIT", "AKSA ŞARJ"],
    "2024-08": ["ZES", "EŞARJ", "VOLTRUN", "TRUGO", "ASTOR", "BEEFULL", "OTOJET",
                "SHARZ.NET", "EN YAKIT", "AKSA ŞARJ"],
    "2024-09": ["Zes", "Eşarj", "Voltrun", "Trugo", "Astor", "Wat", "Otojet",
                "Beefull", "Aksa Şarj", "Oncharge"],
    "2024-10": ["Zes", "Eşarj", "Voltrun", "Trugo", "Wat", "Astor", "Otojet",
                "Beefull", "Oncharge", "Aksa Şarj"],
    "2024-11": ["Zes", "Eşarj", "Voltrun", "Trugo", "Wat", "Astor", "Beefull",
                "Otojet", "Oncharge", "En Yakıt"],
    "2024-12": ["Zes", "Eşarj", "Voltrun", "Trugo", "Wat", "Astor", "Beefull",
                "Otojet", "Aksa Şarj", "En Yakıt"],
    "2025-01": ["Zes", "Eşarj", "Voltrun", "Trugo", "Wat", "Astor", "Beefull",
                "Otojet", "Aksa Şarj", "En Yakıt"],
    "2025-02": ["Zes", "Eşarj", "Trugo", "Voltrun", "Wat", "Astor", "Beefull",
                "Otojet", "En Yakıt", "Aksa Şarj"],
    "2025-03": ["Zes", "Eşarj", "Trugo", "Voltrun", "Wat", "Astor", "Beefull",
                "Otojet", "En Yakıt", "Aksa Şarj"],
    "2025-04": ["Zes", "Eşarj", "Trugo", "Voltrun", "Wat", "Astor", "Otojet",
                "Beefull", "En Yakıt", "Aksa Şarj"],
    "2025-05": ["Zes", "Eşarj", "Trugo", "Voltrun", "Wat", "Astor", "Otojet",
                "Beefull", "Zeplin", "En Yakıt"],
    "2025-06": ["Zes", "Eşarj", "Trugo", "Voltrun", "Wat", "Astor", "Otojet",
                "Zeplin", "Beefull", "En Yakıt"],
    "2025-07": ["Zes", "Eşarj", "Trugo", "Voltrun", "Wat", "Astor", "Zeplin",
                "Otojet", "Beefull", "Otopriz"],
    "2025-08": ["Zes", "Eşarj", "Trugo", "Voltrun", "Wat", "Zeplin", "Otojet",
                "Astor", "Beefull", "Otopriz"],
    "2025-09": ["Zes", "Trugo", "Eşarj", "Voltrun", "Wat", "Zeplin", "Astor",
                "Otojet", "Otopriz", "Beefull"],
    "2025-10": ["Zes", "Trugo", "Eşarj", "Voltrun", "Wat", "Zeplin", "Astor",
                "Otopriz", "Beefull", "Otojet"],
    "2025-11": ["Zes", "Trugo", "Eşarj", "Voltrun", "Wat", "Zeplin", "Astor",
                "Otopriz", "Otojet", "Beefull"],
    "2025-12": ["Zes", "Trugo", "Eşarj", "Voltrun", "Wat", "Zeplin", "Otopriz",
                "Astor", "Beefull", "Otojet"],
    "2026-01": ["Zes", "Trugo", "Eşarj", "Voltrun", "Wat", "Zeplin", "Otopriz",
                "Beefull", "Astor", "Otojet"],
    "2026-02": ["Zes", "Trugo", "Voltrun", "Eşarj", "Wat", "Zeplin", "Otopriz",
                "Astor", "Beefull", "Otojet"],
    "2026-03": ["Zes", "Trugo", "Voltrun", "Eşarj", "Wat", "Zeplin", "Otopriz",
                "Astor", "Beefull", "Otojet"],
    "2026-04": ["Zes", "Trugo", "Voltrun", "Wat", "Eşarj", "Zeplin", "Otopriz",
                "Astor", "Beefull", "Otojet"],
    "2026-05": ["Zes", "Trugo", "Voltrun", "Wat", "Eşarj", "Zeplin", "Otopriz",
                "Astor", "Beefull", "Otojet"],
    "2026-06": ["Zes", "Trugo", "Voltrun", "Wat", "Eşarj", "Zeplin", "Otopriz",
                "Astor", "Beefull", "Aksa Şarj"],
    "2026-07": ["Zes", "Trugo", "Voltrun", "Wat", "Eşarj", "Zeplin", "Otopriz",
                "Astor", "Oncharge", "Beefull"],
    "2026-08": ["Zes", "Trugo", "Voltrun", "Wat", "Eşarj", "Zeplin", "Eka Enerji",
                "Otopriz", "Astor", "Oncharge"],
    "2026-09": ["Zes", "Trugo", "Voltrun", "Wat", "Eşarj", "Zeplin", "Otopriz",
                "Eka Enerji", "Oncharge", "Astor"],
    # 2026-10: etiketler metin olarak okunabildi (aşağıda PDF'ten alınır)
}

# Aynı markanın raporlar arasında değişen yazımlarını tek ada indirger
KANONIK = {
    "ZES": "Zes",
    "EŞARJ": "Eşarj",
    "VOLTRUN": "Voltrun",
    "TRUGO": "Trugo",
    "ASTOR": "Astor",
    "BEEFULL": "Beefull",
    "OTOJET": "Otojet",
    "SHARZ.NET": "SharZ.Net",
    "EN YAKIT": "En Yakıt",
    "AKSA ŞARJ": "Aksa Şarj",
    "Wat": "Wat Mobilite",
    "Zeplin": "Zeplin Car Rental",
    "5 Şarj": "5Sarj",
    "5Sarj": "5Sarj",
    "Befull": "Beefull",  # 2026-05 raporundaki yazım hatası
}


def kanon(ad):
    return KANONIK.get(ad, ad)


def sayi_mi(t):
    return bool(re.fullmatch(r"\d{1,3}(\.\d{3})*|\d+", t))


def renk_yakin(c, hedef, tol=0.06):
    return all(abs(a - b) < tol for a, b in zip(c, hedef))


def sayfa(doc, anahtar, alt=None):
    for p in doc:
        t = p.get_text()
        if anahtar in t and (alt is None or alt in t):
            return p
    return None


def cizimler(p):
    return p.get_drawings()


def eksen(dr):
    """(plot_sol, eksen_y) - grafiğin x ekseni."""
    aday = [x for x in dr if x["type"] == "s" and x["rect"].width > 300
            and abs(x["rect"].height) < 1.5]
    if not aday:
        return None
    alt = max(aday, key=lambda x: x["rect"].y0)
    return min(a["rect"].x0 for a in aday), alt["rect"].y0


def cubuklar(dr):
    """AC ve DC çubuk dikdörtgenleri (fill rengine göre)."""
    ac, dc = [], []
    for x in dr:
        if x["type"] not in ("f", "fs") or not x["items"]:
            continue
        if not all(it[0] == "re" for it in x["items"]):
            continue
        d = [it[1] for it in x["items"]]
        if len(d) < 5:
            continue
        if x.get("fill") and renk_yakin(x["fill"], AC_RENK):
            ac += d
        elif x.get("fill") and renk_yakin(x["fill"], DC_RENK):
            dc += d
    return ac, dc


def yakindaki_sayilar(ws, cx, yaricap):
    """x merkezi cx'e yakın sayı sözcükleri."""
    out = []
    for w in ws:
        wx = (w[0] + w[2]) / 2
        if abs(wx - cx) <= yaricap:
            out.append(w)
    return out


def soket_grafigi(yol):
    """(a): ayın marka soket tablosu. [(sira, marka, ac, dc), ...]"""
    doc = pymupdf.open(yol)
    p = sayfa(doc, "Lisansı Sahiplerinin Soket Sayıları")
    if p is None:
        return []
    dr = cizimler(p)
    e = eksen(dr)
    if e is None:
        return []
    sol, alt = e
    ac_r, dc_r = cubuklar(dr)
    if not ac_r or not dc_r:
        return []
    # Kategoriler DC çubuklarından (her markada DC var)
    kategoriler = sorted(dc_r, key=lambda r: r.x0)
    ws = [w for w in p.get_text("words")
          if sayi_mi(w[4]) and w[0] >= sol - 2 and w[3] <= alt + 25]
    sonuc = []
    for i, r in enumerate(kategoriler):
        cx = (r.x0 + r.x1) / 2
        genis = (r.x1 - r.x0) / 2 + 8
        ac_cubuk = [x for x in ac_r if abs((x.x0 + x.x1) / 2 - cx) <= 3]
        aday = yakindaki_sayilar(ws, cx, genis)
        ac = dc = None
        if len(aday) == 2:
            # Yığılmış grafikte DC etiketi AC etiketinin üstündedir
            # (AC etiketi AC parçasının ortasında, DC etiketi tepenin üstünde).
            ust, alt_w = sorted(aday, key=lambda w: (w[1] + w[3]) / 2)
            dc, ac = sayi(ust[4]), sayi(alt_w[4])
        elif len(aday) == 1:
            # Tek etiket: AC çubuğu yoksa markanın AC soketi yoktur (0).
            if not ac_cubuk:
                ac, dc = 0, sayi(aday[0][4])
            else:
                ac, dc = sayi(aday[0][4]), 0
        sonuc.append((i + 1, None, ac, dc))
    # Marka adları
    adlar = ADLAR.get(yol.stem)
    if adlar is None:
        adlar = metin_etiketleri(p, [((r.x0 + r.x1) / 2) for r in kategoriler], alt)
    out = []
    for (sira, _, ac, dc), ad in zip(sonuc, adlar):
        out.append((sira, kanon(ad), ac, dc))
    return out


def metin_etiketleri(p, merkezler, eksen_y):
    """Grafik altındaki metin marka etiketlerini kategori merkezlerine atar."""
    # Etiket bandı: eksenin hemen altı. Sayısal sözcükler de etiket parçası
    # olabilir ("5 Şarj" markası iki sözcüğe bölünüyor).
    ws = [w for w in p.get_text("words")
          if w[1] > eksen_y + 2 and w[1] < eksen_y + 60
          and w[0] > 60 and w[0] < p.rect.width - 60]
    gruplar = [[] for _ in merkezler]
    for w in ws:
        cx = (w[0] + w[2]) / 2
        j = min(range(len(merkezler)), key=lambda k: abs(merkezler[k] - cx))
        gruplar[j].append(w)
    adlar = []
    for g in gruplar:
        g.sort(key=lambda w: (round(w[1], 1), w[0]))
        adlar.append(" ".join(w[4] for w in g).strip())
    return adlar


def pay_grafigi(p):
    """(b): bir sayfadaki üç pazar payı grafiğinin yüzdeleri.

    Dönen: {"Toplam": [..], "AC": [..], "DC": [..]} (büyükten küçüğe)
    """
    dr = cizimler(p)
    # Grafik çerçeveleri: büyük, içi dolu/border'lı dikdörtgenler
    cerceveler = []
    for x in dr:
        r = x["rect"]
        if r.width > 120 and r.height > 120 and x["type"] in ("f", "s"):
            cerceveler.append(r)
    # Birbirinin aynısı olan çerçeveleri tekilleştir
    tekil = []
    for r in cerceveler:
        if not any(abs(r.x0 - s.x0) < 2 and abs(r.y0 - s.y0) < 2
                   and abs(r.x1 - s.x1) < 2 and abs(r.y1 - s.y1) < 2 for s in tekil):
            tekil.append(r)
    metin = [(w[0], w[1], w[4]) for w in p.get_text("words")]
    out = {}
    for r in tekil:
        iceride = [t for t in metin
                   if r.x0 - 1 <= t[0] <= r.x1 and r.y0 - 1 <= t[1] <= r.y1]
        baslik = " ".join(t[2] for t in iceride)
        yuzde = []
        for t in iceride:
            if t[2].endswith("%"):
                v = sayi(t[2].rstrip("%"))
                if v is not None:
                    yuzde.append(v)
        anahtar = None
        if "Toplam" in baslik:
            anahtar = "Toplam"
        elif re.search(r"\bAC\b", baslik):
            anahtar = "AC"
        elif re.search(r"\bDC\b", baslik):
            anahtar = "DC"
        if anahtar and yuzde:
            out[anahtar] = sorted(yuzde, reverse=True)
    return out


def tuketim_grafigi(yol):
    """(c): ayın marka tüketim tablosu. [(sira, marka, mwh), ...]"""
    doc = pymupdf.open(yol)
    p = sayfa(doc, "Şarj İstasyonlarındaki Elektrik Tüketimi (MWh)")
    if p is None:
        return []
    dr = cizimler(p)
    e = eksen(dr)
    if e is None:
        return []
    sol, alt = e
    # Kategori merkezleri: değer etiketlerinin x merkezleri (her çubukta bir sayı)
    ws = [w for w in p.get_text("words")
          if sayi_mi(w[4]) and w[0] >= sol - 1 and w[3] <= alt + 3]
    ws.sort(key=lambda w: w[0])
    if not ws:
        return []
    merkez = [((w[0] + w[2]) / 2) for w in ws]
    adlar = metin_etiketleri(p, merkez, alt)
    out = []
    for i, (w, ad) in enumerate(zip(ws, adlar)):
        out.append((i + 1, kanon(ad), sayi(w[4])))
    return out


def main():
    aylik = {}
    with open(KOK / "veri" / "aylik.csv", encoding="utf-8") as f:
        for s in csv.DictReader(f):
            aylik[s["ay"]] = s
    ac_dc = {}
    yol_ac_dc = KOK / "veri" / "ac_dc.csv"
    if yol_ac_dc.exists():
        with open(yol_ac_dc, encoding="utf-8") as f:
            for s in csv.DictReader(f):
                ac_dc[s["ay"]] = s

    soket, tuketim = [], []
    paylar = []
    for yol in sorted(HAM.glob("*.pdf")):
        ay = yol.stem
        doc = pymupdf.open(yol)
        p = sayfa(doc, "Soket Sayısı Bazında Pazar Payları")
        if p is not None:
            for grafik, yuzdeler in pay_grafigi(p).items():
                for i, y in enumerate(yuzdeler):
                    paylar.append(dict(ay=ay, grafik=grafik, sira=i + 1, pay_yuzde=y))
        for sira, marka, ac, dc in soket_grafigi(yol):
            soket.append(dict(ay=ay, sira=sira, marka=marka,
                              soket_ac="" if ac is None else ac,
                              soket_dc="" if dc is None else dc))
        satirlar = tuketim_grafigi(yol)
        toplam = (float(ac_dc[ay]["enerji_ac_mwh"]) + float(ac_dc[ay]["enerji_dc_mwh"])) \
            if ay in ac_dc else None
        # Birim: grafik başlığı "MWh" diyor; yine de toplamla karşılaştırılır.
        # Markalar toplam tüketimin bir kısmı olduğundan ölçek 5 katı aşarsa kWh kabul edilir.
        olcek = 1.0
        if toplam and satirlar:
            ham_toplam = sum(m for _, _, m in satirlar)
            if ham_toplam > 5 * toplam:
                olcek = 0.001
        for sira, marka, mwh in satirlar:
            mwh_mwh = mwh * olcek
            pay = 100 * mwh_mwh / toplam if toplam else ""
            tuketim.append(dict(ay=ay, sira=sira, marka=marka,
                                tuketim_mwh=round(mwh_mwh, 3),
                                pay_yuzde=round(pay, 2) if pay != "" else ""))

    for ad, satirlar, alan in [
            ("marka_soket.csv", soket, ["ay", "sira", "marka", "soket_ac", "soket_dc"]),
            ("marka_tuketim.csv", tuketim,
             ["ay", "sira", "marka", "tuketim_mwh", "pay_yuzde"]),
            ("marka_pay.csv", paylar, ["ay", "grafik", "sira", "pay_yuzde"])]:
        with open(KOK / "veri" / ad, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=alan)
            w.writeheader()
            w.writerows(satirlar)
        print(ad, len(satirlar), "satır")

    # Yoğunlaşma: CR1/CR3/CR5 (toplam sokete ve toplam tüketime oran)
    yogun = []
    for ay in sorted(aylik):
        s = [x for x in soket if x["ay"] == ay]
        t = [x for x in tuketim if x["ay"] == ay]
        if not s and not t:
            continue
        satir = dict(ay=ay, cr1_soket="", cr3_soket="", cr5_soket="",
                     cr1_tuketim="", cr3_tuketim="", cr5_tuketim="")
        if s:
            top = aylik[ay]["soket_toplam"]
            if top:
                top = int(top)
                toplamlar = [(int(x["soket_ac"] or 0) + int(x["soket_dc"] or 0)) for x in s]
                for k, alan in [(1, "cr1"), (3, "cr3"), (5, "cr5")]:
                    satir[f"{alan}_soket"] = round(100 * sum(toplamlar[:k]) / top, 2)
        if t:
            toplam = (float(ac_dc[ay]["enerji_ac_mwh"]) + float(ac_dc[ay]["enerji_dc_mwh"]))
            for k, alan in [(1, "cr1"), (3, "cr3"), (5, "cr5")]:
                satir[f"{alan}_tuketim"] = round(100 * sum(x["tuketim_mwh"] for x in t[:k]) / toplam, 2)
        yogun.append(satir)
    with open(KOK / "veri" / "yogunlasma.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["ay", "cr1_soket", "cr3_soket", "cr5_soket",
                                          "cr1_tuketim", "cr3_tuketim", "cr5_tuketim"])
        w.writeheader()
        w.writerows(yogun)
    print("yogunlasma.csv", len(yogun), "satır")


if __name__ == "__main__":
    main()
