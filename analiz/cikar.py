"""EPDK aylık şarj raporlarından (PDF) sayısal serileri çıkarır.

Her rapor, grafiklerinde son 13 ayın serisini taşır. Aynı ay birden fazla
raporda geçtiği için çıkarılan değerler raporlar arasında karşılaştırılır;
uyuşmazlıklar `veri/tutarlilik.csv` dosyasına yazılır.

Çıktılar:
  veri/seriler_ham.csv   - (rapor, metrik, ay, değer): her rapordan okunan her değer
  veri/aylik.csv         - ay başına tek değer (en güncel rapordaki değer)
  veri/ac_dc.csv         - rapor ayına ait AC/DC enerji, süre, şarj adedi
  veri/tutarlilik.csv    - aynı ay için raporlar arası farklar
"""
import csv, re, pathlib, sys
import pymupdf

KOK = pathlib.Path(__file__).resolve().parent.parent
HAM = KOK / "veri" / "ham"


def sayi(t):
    """'36.280' -> 36280, '8,06' -> 8.06, '%12,9' -> 12.9"""
    t = t.strip().rstrip("%")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        return int(t.replace(".", ""))
    if re.fullmatch(r"\d+", t):
        return int(t)
    if re.fullmatch(r"\d+(\.\d{3})*,\d+", t):
        return float(t.replace(".", "").replace(",", "."))
    return None


def tokenler(sayfa):
    out = []
    for satir in sayfa.get_text().splitlines():
        satir = satir.strip()
        if not satir:
            continue
        parca = satir.split()
        # "20.677 21.422 22.095" gibi yapışık sayı gruplarını ayır
        if len(parca) > 1 and all(sayi(p) is not None for p in parca):
            out.extend(parca)
        else:
            out.append(satir)
    return out


def seriler(tok):
    """Grafik veri dizilerini döndürür: eksen işaretleri '0' ile başlar."""
    runs, run, eksende = [], [], False
    for t in tok:
        v = sayi(t)
        if v is None:
            run, eksende = [], False
            continue
        if eksende:
            continue
        if v == 0 and run:
            runs.append(run)
            run, eksende = [], True
            continue
        run.append(v)
    return runs


def ay_geri(yil, ay, k):
    m = yil * 12 + (ay - 1) - k
    return f"{m // 12}-{m % 12 + 1:02d}"


def sayfa_bul(doc, anahtar):
    for p in doc:
        t = p.get_text()
        if anahtar in t:
            return p
    return None


def rapor_oku(yol):
    yil, ay = map(int, yol.stem.split("-"))
    doc = pymupdf.open(yol)
    kayit = []  # (metrik, ay, deger)

    def seri_ekle(metrik, dizi):
        n = len(dizi)
        for i, v in enumerate(dizi):
            kayit.append((metrik, ay_geri(yil, ay, n - 1 - i), v))

    p = sayfa_bul(doc, "Aylık Bazda Elektrikli Araç Sayıları")
    if p:
        seri_ekle("ea_sayisi", seriler(tokenler(p))[0])

    p = sayfa_bul(doc, "Toplam Şarj Noktası (Soket) Sayısı")
    if p:
        r = seriler(tokenler(p))
        toplam = r[0]
        seri_ekle("soket_toplam", toplam)
        # AC ve DC serileri grafik sırasına göre değil, toplam = AC + DC eşitliğiyle eşlenir.
        aday = [x for x in r[1:] if len(x) == len(toplam)]
        ac = dc = None
        for x in aday:
            for y in aday:
                if x is not y and all(a + b == t for a, b, t in zip(x, y, toplam)):
                    ac, dc = (x, y) if x[-1] >= y[-1] else (y, x)
        if ac is None and aday:
            # Tek geçerli seri okunabildiyse diğeri toplamdan türetilir (işaretlenir)
            x = aday[0]
            y = [t - a for a, t in zip(x, toplam)]
            ac, dc = (x, y) if x[-1] >= y[-1] else (y, x)
            kayit.append(("_turetilmis_acdc", f"{yil}-{ay:02d}", 1))
        if ac:
            seri_ekle("soket_ac", ac)
            seri_ekle("soket_dc", dc)

    p = sayfa_bul(doc, "Toplam Kurulu Gücü (MW)")
    if p:
        seri_ekle("kurulu_guc_mw", seriler(tokenler(p))[0])

    # Rapor ayına ait AC/DC şarj hizmeti verileri (Temmuz 2025'ten itibaren)
    acdc = None
    p = sayfa_bul(doc, "Pay Oranı")
    if p:
        metin = " | ".join(tokenler(p))
        bloklar = [b.groups() for b in re.finditer(r"([\d.]+) \| ([\d.]+) \| (\d+,\d+)% \| (\d+,\d+)%", metin)
                   # "Yeşil şarj istasyonu" payı bloğu AC/DC verisi değildir, dışarıda bırakılır
                   if "Yeşil Şarj İstasyonları Dışı" not in metin[max(0, b.start() - 60):b.start()]]
        if len(bloklar) >= 3:
            def blok(b):
                return sayi(b[0]), sayi(b[1]), sayi(b[2]), sayi(b[3])
            (e_ac, e_dc, ep_ac, ep_dc), (s_ac, s_dc, sp_ac, sp_dc), (n_ac, n_dc, np_ac, np_dc) = map(blok, bloklar[:3])
            # Birim normalizasyonu: enerji kWh ise MWh'e, süre dakika ise saate
            enerji_birim = "kWh" if (e_ac + e_dc) > 1_000_000 else "MWh"
            # Etiket güvenilir değil (Haziran 2026 "saat" yazıp dakika veriyor): büyüklüğe göre karar verilir.
            # Aylık toplam şarj süresi 2024-2026 arasında 1-4 milyon saat bandındadır.
            sure_birim = "dakika" if (s_ac + s_dc) > 20_000_000 else "saat"
            if enerji_birim == "kWh":
                e_ac, e_dc = e_ac / 1000, e_dc / 1000
            if sure_birim == "dakika":
                s_ac, s_dc = s_ac / 60, s_dc / 60
            acdc = dict(ay=f"{yil}-{ay:02d}", enerji_ac_mwh=e_ac, enerji_dc_mwh=e_dc,
                        sure_ac_saat=s_ac, sure_dc_saat=s_dc, sarj_ac=n_ac, sarj_dc=n_dc,
                        pay_enerji_dc=ep_dc, pay_sure_dc=sp_dc, pay_sarj_dc=np_dc,
                        kaynak_enerji_birim=enerji_birim, kaynak_sure_birim=sure_birim)
            # Öz-doğrulama: raporun kendi yüzdesi, değerlerden hesaplanan payla uyuşmalı
            for ad, a, d, pd in [("enerji", e_ac, e_dc, ep_dc), ("sure", s_ac, s_dc, sp_dc), ("sarj", n_ac, n_dc, np_dc)]:
                hesap = 100 * d / (a + d)
                if abs(hesap - pd) > 0.06:
                    print(f"UYARI {yol.stem} {ad}: hesaplanan DC payı {hesap:.2f} ≠ rapordaki {pd}", file=sys.stderr)
    return kayit, acdc


def main():
    tum, acdc_satir = [], []
    for yol in sorted(HAM.glob("*.pdf")):
        kayit, acdc = rapor_oku(yol)
        tum += [(yol.stem, m, a, v) for m, a, v in kayit]
        if acdc:
            acdc_satir.append(acdc)
        ozet = {}
        for m, _, _ in kayit:
            ozet[m] = ozet.get(m, 0) + 1
        print(yol.stem, ozet, "acdc" if acdc else "")

    with open(KOK / "veri" / "seriler_ham.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["rapor", "metrik", "ay", "deger"]); w.writerows(tum)

    # Tutarlılık: aynı (metrik, ay) için farklı raporlardaki değerler
    grup = {}
    for r, m, a, v in tum:
        grup.setdefault((m, a), []).append((r, v))
    farklar, aylik = [], {}
    for (m, a), lst in sorted(grup.items()):
        degerler = {v for _, v in lst}
        if len(degerler) > 1:
            farklar.append((m, a, "; ".join(f"{r}={v}" for r, v in lst)))
        aylik[(m, a)] = max(lst)[1]  # en güncel raporun değeri
    with open(KOK / "veri" / "tutarlilik.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["metrik", "ay", "raporlardaki_degerler"]); w.writerows(farklar)
    print(f"\n{len(grup)} (metrik, ay) çifti, {sum(len(l) > 1 for l in grup.values())} tanesi birden fazla raporda; {len(farklar)} uyuşmazlık")

    metrikler = sorted({m for m, _ in aylik})
    aylar = sorted({a for _, a in aylik})
    with open(KOK / "veri" / "aylik.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["ay"] + metrikler)
        for a in aylar:
            w.writerow([a] + [aylik.get((m, a), "") for m in metrikler])

    with open(KOK / "veri" / "ac_dc.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(acdc_satir[0].keys())); w.writeheader(); w.writerows(acdc_satir)


if __name__ == "__main__":
    main()
