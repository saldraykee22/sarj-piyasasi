"""EPDK aylık raporlarındaki "Şarj İstasyonlarındaki Elektrik Tüketimi (MWh) ve
Payları (İlk On İl)" grafiğinden il, tüketim ve yüzde payını çıkarır.

Grafik bir sütun (dikey çubuk) grafiğidir: çubuklar soldan sağa azalan sırada
dizilir. Sayfa metninde üç ayrı bant vardır:

  - çubuk tepesindeki tüketim etiketleri (değişken y, her çubukla hizalı x)
  - çubuk altındaki yüzde payları (sabit y, çubuk merkezine hizalı x)
  - eksen altındaki il adları (sabit y, çubuk merkezine hizalı x)

Tüketim ile yüzde/il eşleşmesi görsel sıraya güvenmek yerine x koordinatıyla
yapılır: her tüketim etiketi, x merkezi en yakın yüzde sütununa atanır.
Atama tekil değilse veya bir sütun boş kalırsa betik hata verip durur.

Birim, sayfa başlığındaki "(MWh)" / "(kWh)" ibaresinden okunur; kWh ise
değerler 1000'e bölünür.

Çıktı: veri/il_tuketim.csv  (ay, sira, il, tuketim_mwh, pay_yuzde)
"""
import csv
import pathlib
import re
import sys

import pymupdf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cikar import sayi  # noqa: E402

KOK = pathlib.Path(__file__).resolve().parent.parent
HAM = KOK / "veri" / "ham"
CIKTI = KOK / "veri" / "il_tuketim.csv"

ILK_AY = "2025-07"  # ilk on il sayfasının bulunduğu ilk rapor
SON_AY = "2026-10"

# 81 il (büyük harf, Türkçe yazım)
IL_LISTESI = """ADANA ADIYAMAN AFYONKARAHİSAR AĞRI AKSARAY AMASYA ANKARA ANTALYA ARDAHAN
ARTVİN AYDIN BALIKESİR BARTIN BATMAN BAYBURT BİLECİK BİNGÖL BİTLİS BOLU BURDUR BURSA
ÇANAKKALE ÇANKIRI ÇORUM DENİZLİ DİYARBAKIR DÜZCE EDİRNE ELAZIĞ ERZİNCAN ERZURUM
ESKİŞEHİR GAZİANTEP GİRESUN GÜMÜŞHANE HAKKARİ HATAY IĞDIR ISPARTA İSTANBUL İZMİR
KAHRAMANMARAŞ KARABÜK KARAMAN KARS KASTAMONU KAYSERİ KIRIKKALE KIRKLARELİ KIRŞEHİR
KİLİS KOCAELİ KONYA KÜTAHYA MALATYA MANİSA MARDİN MERSİN MUĞLA MUŞ NEVŞEHİR NİĞDE
ORDU OSMANİYE RİZE SAKARYA SAMSUN SİİRT SİNOP SİVAS ŞANLIURFA ŞIRNAK TEKİRDAĞ TOKAT
TRABZON TUNCELİ UŞAK VAN YALOVA YOZGAT ZONGULDAK""".split()
assert len(IL_LISTESI) == 81, len(IL_LISTESI)
assert len(set(IL_LISTESI)) == 81
IL_SET = set(IL_LISTESI)

NUM = re.compile(r"^\d{1,3}(?:\.\d{3})+$|^\d{1,4}$")
PCT = re.compile(r"^\d+,\d+%$")
UZANTI = re.compile(r"\(\s*(MWh|kWh)\s*\)")


def spanlar(sayfa):
    """(x_merkez, y_ust, x_sag, metin) listesi."""
    out = []
    for b in sayfa.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            for s in l["spans"]:
                t = s["text"].strip()
                if t:
                    x0, y0, x1, _ = s["bbox"]
                    out.append(((x0 + x1) / 2, y0, x1, t))
    return out


def satirlar(sayfa):
    """(y, x_merkez, metin) listesi; bir satırdaki span'lar birleştirilir."""
    out = []
    for b in sayfa.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            sp = [s for s in l["spans"] if s["text"].strip()]
            if not sp:
                continue
            metin = "".join(s["text"] for s in sp).strip()
            x0 = min(s["bbox"][0] for s in sp)
            x1 = max(s["bbox"][2] for s in sp)
            out.append((l["bbox"][1], (x0 + x1) / 2, metin))
    return out


def sayfa_bul(doc):
    for p in doc:
        t = p.get_text()
        if "İlk On İl" in t and "Elektrik Tüketimi" in t:
            return p
    return None


def rapor_oku(yol):
    ay = yol.stem
    doc = pymupdf.open(yol)
    p = sayfa_bul(doc)
    if p is None:
        raise RuntimeError(f"{ay}: ilk on il sayfası bulunamadı")

    sl = satirlar(p)
    baslik = next((m for _, _, m in sl if m.startswith("Şarj İstasyonlarındaki Elektrik Tüketimi")), None)
    if not baslik:
        raise RuntimeError(f"{ay}: grafik başlığı bulunamadı")
    u = UZANTI.search(baslik)
    if not u:
        raise RuntimeError(f"{ay}: başlıkta birim yok: {baslik!r}")
    birim = u.group(1)
    y_baslik = next(y for y, _, m in sl if m == baslik)

    # İl adları: grafiğin altındaki etiket satırı (tek y bandında 10 il)
    aday = [(y, x, re.sub(r"\s+", "", m)) for y, x, m in sl]
    aday = [(y, x, m) for y, x, m in aday if m in IL_SET]
    if not aday:
        raise RuntimeError(f"{ay}: il etiketi bulunamadı")
    ys = sorted({round(y, 1) for y, _, _ in aday})
    # en kalabalık y bandı
    y_il = max(ys, key=lambda yy: sum(1 for y, _, _ in aday if abs(y - yy) < 1.0))
    iller = sorted([(x, m) for y, x, m in aday if abs(y - y_il) < 1.0])
    if len(iller) != 10:
        raise RuntimeError(f"{ay}: {len(iller)} il etiketi bulundu: {[m for _, m in iller]}")

    sp = spanlar(p)
    yuzdeler = sorted([(x, sayi(t.rstrip("%"))) for x, _, _, t in sp if PCT.match(t)])
    if len(yuzdeler) != 10:
        raise RuntimeError(f"{ay}: {len(yuzdeler)} yüzde etiketi bulundu")

    # Sütun merkezleri yüzde bandından; tüketim etiketi x'e göre en yakın sütuna atanır
    merkezler = [x for x, _ in yuzdeler]
    ara = sorted(b - a for a, b in zip(merkezler, merkezler[1:]))
    aralik = ara[len(ara) // 2]
    esik = 0.45 * aralik

    degerler = []
    for x, y, x1, t in sp:
        if not NUM.match(t):
            continue
        if not (y_baslik + 5 < y < y_il - 3):  # başlık ile il etiketleri arası
            continue
        if sayi(t) is None:
            continue
        degerler.append((x, sayi(t), t))

    atama = {}
    for x, v, t in degerler:
        j = min(range(10), key=lambda i: abs(x - merkezler[i]))
        d = abs(x - merkezler[j])
        if d > esik:
            continue  # eksen işareti
        if j in atama and atama[j][0] <= d:
            continue
        atama[j] = (d, v, t)
    eksik = [i + 1 for i in range(10) if i not in atama]
    if eksik:
        raise RuntimeError(f"{ay}: tüketim değeri okunamayan sütunlar {eksik}")

    satirlar_out = []
    for i in range(10):
        _, v, _ = atama[i]
        il = iller[i][1]
        pay = yuzdeler[i][1]
        mwh = v / 1000 if birim == "kWh" else v
        satirlar_out.append((ay, i + 1, il, mwh, pay))

    # Okuma tutarlılığı: değerler ve paylar sütun sırasında azalan (eşitlik olabilir) olmalı
    for i in range(9):
        if satirlar_out[i][3] < satirlar_out[i + 1][3]:
            raise RuntimeError(f"{ay}: tüketim azalan değil: {satirlar_out[i][3]} < {satirlar_out[i+1][3]}")
        if satirlar_out[i][4] < satirlar_out[i + 1][4]:
            raise RuntimeError(f"{ay}: pay azalan değil: {satirlar_out[i][4]} < {satirlar_out[i+1][4]}")

    return satirlar_out, birim


def main():
    dosyalar = sorted(HAM.glob("*.pdf"))
    secili = [d for d in dosyalar if ILK_AY <= d.stem <= SON_AY]
    if len(secili) != 16:
        raise SystemExit(f"beklenen 16 rapor, bulunan {len(secili)}")

    tum, birimler = [], {}
    for yol in secili:
        satirlar_out, birim = rapor_oku(yol)
        birimler[yol.stem] = birim
        tum.extend(satirlar_out)
        print(f"{yol.stem} {birim:<4} {satirlar_out[0][2]:<12} {satirlar_out[0][3]:>8} "
              f"({satirlar_out[0][4]}%)  → 10. sıra {satirlar_out[-1][2]} {satirlar_out[-1][3]}")

    with open(CIKTI, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ay", "sira", "il", "tuketim_mwh", "pay_yuzde"])
        for ay, sira, il, mwh, pay in tum:
            w.writerow([ay, sira, il, f"{mwh:.3f}".rstrip("0").rstrip("."), pay])

    birimler_ozet = {}
    for b in birimler.values():
        birimler_ozet[b] = birimler_ozet.get(b, 0) + 1
    print(f"\n{len(tum)} satır → {CIKTI.relative_to(KOK)}")
    print("birim dağılımı:", birimler_ozet)


if __name__ == "__main__":
    main()
