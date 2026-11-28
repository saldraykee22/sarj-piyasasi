"""veri/il_ea.csv ve veri/turkiye_ea_aylik.csv için bağımsız kontroller.

Her kontrol PASS/FAIL yazar; hepsi geçerse çıkış kodu 0, biri kalırsa 1.
Kaynakla karşılaştırma için TÜİK uç noktaları yeniden indirilir (canlı).

Çalıştırma:  python -I -X utf8 analiz/kontrol_il_ea.py
"""
import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cikar_il_ea as c  # noqa: E402

KOK = pathlib.Path(__file__).resolve().parent.parent
VERI = KOK / "veri"

# TÜİK "Motorlu Kara Taşıtları, Ekim 2026" bülteni, "İllere göre motorlu kara
# taşıtları sayısı" tablosundan ELLE okunan iki değer (otomobil sütunu).
ELLE_OKUNAN = {
    "Kütahya": 133957,   # tablo hücresi: 133.957
    "Antalya": 794199,   # tablo hücresi: 794.199
}
BULTEN_URL = ("https://veriportali.tuik.gov.tr/tr/press/58049 "
              "(tablo: 'İllere göre motorlu kara taşıtları sayısı')")

sonuclar = []


def kontrol(ad, kosul, ayrinti=""):
    sonuclar.append((ad, bool(kosul), ayrinti))
    print(f"[{'PASS' if kosul else 'FAIL'}] {ad}" + (f" — {ayrinti}" if ayrinti else ""))


def main():
    # --- Dosyalar ---------------------------------------------------------
    yol_il = VERI / "il_ea.csv"
    yol_ay = VERI / "turkiye_ea_aylik.csv"
    kontrol("veri/il_ea.csv var", yol_il.exists())
    kontrol("veri/turkiye_ea_aylik.csv var", yol_ay.exists())
    if not (yol_il.exists() and yol_ay.exists()):
        bitir()

    with open(yol_il, encoding="utf-8") as f:
        okuyucu = csv.reader(f)
        baslik = next(okuyucu)
        satirlar = [s for s in okuyucu if s]
    with open(yol_ay, encoding="utf-8") as f:
        okuyucu = csv.reader(f)
        baslik_ay = next(okuyucu)
        aylik = [s for s in okuyucu if s]

    kontrol("il_ea.csv başlığı", baslik == ["donem", "il", "elektrikli_otomobil", "toplam_otomobil"],
            str(baslik))
    kontrol("turkiye_ea_aylik.csv başlığı",
            baslik_ay == ["ay", "elektrikli_otomobil", "toplam_otomobil"], str(baslik_ay))

    tr = [s for s in satirlar if s[1] == "Türkiye"]
    iller = [s for s in satirlar if s[1] != "Türkiye"]
    kontrol("81 il satırı", len(iller) == 81, f"{len(iller)} il")
    kontrol("tek 'Türkiye' satırı", len(tr) == 1, f"{len(tr)} satır")
    if len(tr) != 1:
        bitir()
    tr = tr[0]

    adlar = [s[1] for s in iller]
    kontrol("il adları boş değil ve tekil", all(adlar) and len(set(adlar)) == len(adlar),
            f"{len(set(adlar))} tekil ad")

    bozuk = [s for s in iller if not s[3].isdigit() or int(s[3]) <= 0]
    kontrol("her ilin toplam_otomobil değeri pozitif tam sayı", not bozuk,
            f"{len(bozuk)} bozuk satır" if bozuk else "81/81")

    dolu_ea = [s[1] for s in iller if s[2].strip()]
    kontrol("il satırlarında elektrikli_otomobil boş (TÜİK bu kırılımı yayımlamıyor)",
            not dolu_ea, "hepsi boş" if not dolu_ea else f"dolu: {dolu_ea[:5]}")

    kontrol("Türkiye satırında elektrikli ve toplam dolu",
            tr[2].isdigit() and tr[3].isdigit() and int(tr[2]) > 0,
            f"elektrikli={tr[2]} toplam={tr[3]}")

    il_toplam = sum(int(s[3]) for s in iller)
    kontrol("il toplamları = Türkiye toplam otomobil", il_toplam == int(tr[3]),
            f"{il_toplam:,} vs {int(tr[3]):,}".replace(",", "."))

    # --- Canlı kaynak karşılaştırması -------------------------------------
    api, dugum = c.api_bul()
    v = c.veri_cek(api, dugum["nodeId"])
    canli_il = v["il_oto"]
    canli_ad = v["il_adlari"]

    kontrol("canlı kaynak dönemi = CSV dönemi", v["donem"] == tr[0],
            f"{v['donem']} / {tr[0]}")

    eslesme = [s for s in iller if canli_il.get(
        next((k for k, a in canli_ad.items() if a == s[1]), "")) != int(s[3])]
    kontrol("81 ilin toplam_otomobil değeri canlı TÜİK verisiyle aynı", not eslesme,
            f"{len(eslesme)} uyuşmazlık" if eslesme else "81/81")

    kontrol("Türkiye toplam otomobil canlı TÜİK verisiyle aynı",
            canli_il.get("TR") == int(tr[3]), f"{canli_il.get('TR'):,}".replace(",", "."))

    seri = v["seri"]
    kontrol("Türkiye elektrikli otomobil (il_ea) = canlı yakıt serisi",
            int(tr[2]) == seri[v["donem"]].get("5"),
            f"{tr[2]} vs {seri[v['donem']].get('5')}")

    # Yakıt veri setinin bağımsız toplamı, il veri setinin Türkiye toplamıyla aynı olmalı
    kontrol("iki bağımsız TÜİK veri seti aynı Türkiye otomobil toplamını veriyor",
            seri[v["donem"]].get("_T") == canli_il.get("TR"),
            f"yakıt={seri[v['donem']].get('_T'):,} il={canli_il.get('TR'):,}".replace(",", "."))

    # --- Negatif bulgu: il × yakıt birlikte yayımlanmıyor ------------------
    il_id = v["boyutlar"]["il_veri_seti_veri"]
    yakit_id = v["boyutlar"]["yakit_veri_seti_veri"]
    yakit_boy = v["boyut_buyuklukleri"]["yakit_veri_seti"]
    ref_n = yakit_boy[yakit_id.index("REF_AREA")]
    kontrol("yakıt veri setinde yalnız Türkiye var (REF_AREA=1)", ref_n == 1, f"REF_AREA boyutu {ref_n}")
    kontrol("il veri setinde yakıt boyutu yok", "YAKIT_TUR" not in il_id, ",".join(il_id))

    # --- Aylık seri ------------------------------------------------------
    son = aylik[-1]
    kontrol("aylık serinin son satırı il_ea Türkiye satırıyla aynı",
            son[0] == tr[0] and son[1] == tr[2] and son[2] == tr[3], str(son))

    def ay_ekle(ay, k):
        y, m = map(int, ay.split("-"))
        t = y * 12 + m - 1 + k
        return f"{t // 12}-{t % 12 + 1:02d}"

    son_12 = [s[0] for s in aylik[-12:]]
    beklenen = [ay_ekle(tr[0], -i) for i in range(11, -1, -1)]
    kontrol("son 12 ay kesintisiz", son_12 == beklenen, f"{son_12[0]} … {son_12[-1]}")

    ea = [(s[0], int(s[1])) for s in aylik if s[1].strip()]
    azalan = [(a, e, onceki) for (a, e), (_, onceki) in zip(ea[1:], ea[:-1])
              if a >= "2013-01" and e < onceki]
    kontrol("elektrikli otomobil stoku 2013-01'den beri azalmıyor", not azalan, f"{len(azalan)} azalma")

    # --- Elle okunan değerler -------------------------------------------
    for il, beklenen_deger in ELLE_OKUNAN.items():
        satir = next((s for s in iller if s[1] == il), None)
        kontrol(f"elle okunan değer: {il} = {beklenen_deger:,}".replace(",", "."),
                satir is not None and int(satir[3]) == beklenen_deger,
                f"CSV: {satir[3] if satir else 'yok'} (kaynak: {BULTEN_URL})")

    # --- EPDK verisiyle karşılaştırma ------------------------------------
    with open(VERI / "aylik.csv", encoding="utf-8") as f:
        epdk = {r["ay"]: r for r in csv.DictReader(f)}
    ea_epdk = int(epdk[tr[0]]["ea_sayisi"])
    ea_tuik = int(tr[2])
    fark = ea_epdk - ea_tuik
    yuzde = 100 * fark / ea_tuik
    print(f"       EPDK/aylik.csv ea_sayisi {tr[0]}: {ea_epdk:,}".replace(",", "."))
    print(f"       TÜİK elektrikli otomobil {tr[0]}: {ea_tuik:,}".replace(",", "."))
    print(f"       fark: {fark:+,} ({yuzde:+.2f}%)".replace(",", "."))
    kontrol("EPDK ea_sayisi ile TÜİK elektrikli otomobil arasındaki fark %5 içinde",
            abs(yuzde) <= 5.0, f"{yuzde:+.2f}%")

    bitir()


def bitir():
    kalan = [ad for ad, ok, _ in sonuclar if not ok]
    print()
    print(f"{len(sonuclar)} kontrol, {len(sonuclar) - len(kalan)} geçti, {len(kalan)} kaldı")
    if kalan:
        for ad in kalan:
            print("  KALDI:", ad)
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
