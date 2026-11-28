"""TÜİK resmi veri portalından (veriportali.tuik.gov.tr / databrowser2.tuik.gov.tr)
trafiğe kayıtlı otomobil sayılarını çeker.

Neden iki ayrı veri akışı (dataflow):
  * TR,DF_MOTORLU_KARA_TASIT_ILLER_V3      -> il × taşıt türü × ay, yakıt boyutu YOK
  * TR,DF_MOTORLU_KARA_TASIT_YAKIT_CINSI_V4 -> Türkiye × yakıt türü × ay, il boyutu YOK
TÜİK bu iki kırılımı tek tabloda yayımlamıyor. Bu yüzden `veri/il_ea.csv`
içinde il satırlarının `elektrikli_otomobil` sütunu boş bırakılır; yalnız
"Türkiye" satırında resmî ülke toplamı yazılır. Ayrıntı: RAPOR_il_ea.md.

Erişim: girişsiz, açık JSON uç noktaları (portal SPA'sının kendi kullandığı
/api/core/... yolları). Çerez, üyelik, CAPTCHA yok.

Çıktılar:
  veri/il_ea.csv             donem, il, elektrikli_otomobil, toplam_otomobil
  veri/turkiye_ea_aylik.csv  ay, elektrikli_otomobil, toplam_otomobil
  veri/kaynak_il_ea.json     tam URL'ler, istek gövdeleri, sha256, erişim zamanı
"""
import csv
import hashlib
import json
import pathlib
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime, timezone

KOK = pathlib.Path(__file__).resolve().parent.parent
VERI = KOK / "veri"

PORTAL = "https://databrowser2.tuik.gov.tr"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

DF_IL = "TR,DF_MOTORLU_KARA_TASIT_ILLER_V3,1.0"
DF_YAKIT = "TR,DF_MOTORLU_KARA_TASIT_YAKIT_CINSI_V4,1.0"

# İl toplam otomobilinin okunduğu dönem (veri setindeki en güncel ay)
DONEM = "2026-10"

kayit = []  # kaynak kaydı: her HTTP isteği buraya yazılır


def _istek(url, govde=None, timeout=300, deneme=4):
    basliklar = {"User-Agent": UA, "Referer": PORTAL + "/", "Accept-Language": "tr"}
    veri = None
    if govde is not None:
        veri = json.dumps(govde).encode("utf-8")
        basliklar["Content-Type"] = "application/json"
    son_hata = None
    for i in range(deneme):
        try:
            istek = urllib.request.Request(url, data=veri, headers=basliklar,
                                           method="POST" if govde is not None else "GET")
            with urllib.request.urlopen(istek, timeout=timeout) as y:
                ham = y.read()
                kayit.append({
                    "url": url,
                    "yontem": istek.get_method(),
                    "istek_govdesi": govde,
                    "http_durum": y.status,
                    "icerik_tipi": y.headers.get("Content-Type"),
                    "bayt": len(ham),
                    "sha256": hashlib.sha256(ham).hexdigest(),
                    "erisim_zamani_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                })
                return ham
        except Exception as h:  # ağ/HTTP hatası: kısa bekleyip yeniden dene
            son_hata = h
            if i < deneme - 1:
                print(f"  yeniden deneme {i + 1}/{deneme - 1}: {type(h).__name__} {h}", file=sys.stderr)
                time.sleep(4)
    raise RuntimeError(f"İstek başarısız: {url} ({son_hata})")


def json_get(url):
    return json.loads(_istek(url).decode("utf-8"))


def json_post(url, govde):
    return json.loads(_istek(url, govde=govde).decode("utf-8"))


def coz(duz, boyutlar, boyut_adlari):
    """Flat indeksi boyut indekslerine çevirir (satır-major)."""
    idx = {}
    for ad in reversed(boyut_adlari):
        n = boyutlar[boyut_adlari.index(ad)]
        idx[ad] = duz % n
        duz //= n
    return idx


def kategori(d, ad):
    c = d["dimension"][ad]["category"]
    return c["index"], c["label"]


def api_bul():
    """Portalın kendi config.json dosyasından API tabanını ve düğümü okur."""
    cfg = json_get(PORTAL + "/config/config.json")
    api = PORTAL + cfg["baseURL"]
    dugumler = json_get(api + "nodes")
    varsayilan = [d for d in dugumler if d.get("default")]
    dugum = varsayilan[0] if varsayilan else dugumler[0]
    return api, dugum


def veri_cek(api, nid):
    """İki veri setini indirir; il otomobil sayıları + ülke yakıt serisini döndürür."""
    yapi_il = json_get(f"{api}nodes/{nid}/datasets/{DF_IL}/structure")
    yapi_yakit = json_get(f"{api}nodes/{nid}/datasets/{DF_YAKIT}/structure")
    veri_il = json_post(f"{api}nodes/{nid}/datasets/{DF_IL}/data?lastNObservations=1", [])
    veri_yakit = json_post(f"{api}nodes/{nid}/datasets/{DF_YAKIT}/data", [])

    d = veri_il
    idl, boy = d["id"], d["size"]
    ra_i, ra_l = kategori(d, "REF_AREA")
    ar_i, _ = kategori(d, "ARAC_TUR")
    tp_i, _ = kategori(d, "TIME_PERIOD")
    um_i, _ = kategori(d, "UNIT_MEASURE")
    donem = max(tp_i)

    il_oto, il_toplam = {}, {}
    for duz, deger in d["value"].items():
        i = coz(int(duz), boy, idl)
        if tp_i[i["TIME_PERIOD"]] != donem or um_i[i["UNIT_MEASURE"]] != "PN":
            continue
        arac, alan = ar_i[i["ARAC_TUR"]], ra_i[i["REF_AREA"]]
        if arac == "1":
            il_oto[alan] = int(float(deger))
        elif arac == "_T":
            il_toplam[alan] = int(float(deger))

    d = veri_yakit
    idy, boyy = d["id"], d["size"]
    yt_i, _ = kategori(d, "YAKIT_TUR")
    tpy_i, _ = kategori(d, "TIME_PERIOD")
    umy_i, _ = kategori(d, "UNIT_MEASURE")
    seri = {}
    for duz, deger in d["value"].items():
        i = coz(int(duz), boyy, idy)
        if umy_i[i["UNIT_MEASURE"]] != "PN":
            continue
        seri.setdefault(tpy_i[i["TIME_PERIOD"]], {})[yt_i[i["YAKIT_TUR"]]] = int(float(deger))

    return {
        "il_oto": il_oto,
        "il_toplam": il_toplam,
        "il_adlari": ra_l,
        "donem": donem,
        "seri": seri,
        "boyutlar": {
            "il_veri_seti_structure": [c["id"] for c in yapi_il["criteria"]],
            "yakit_veri_seti_structure": [c["id"] for c in yapi_yakit["criteria"]],
            "il_veri_seti_veri": idl,
            "yakit_veri_seti_veri": idy,
        },
        "boyut_buyuklukleri": {"il_veri_seti": boy, "yakit_veri_seti": boyy},
    }


TR_HARF = "aâbcçdefgğhıiîjklmnoöprsştuûüvyz"


def tr_sira(metin):
    """Türk alfabesine göre sıralama anahtarı."""
    anahtar = []
    for ch in metin.replace("İ", "i").replace("I", "ı").lower():
        ch = unicodedata.normalize("NFC", ch)
        anahtar.append(TR_HARF.index(ch) if ch in TR_HARF else 99)
    return (anahtar, metin)


def main():
    api, dugum = api_bul()
    nid = dugum["nodeId"]
    v = veri_cek(api, nid)

    donem, il_oto, seri = v["donem"], v["il_oto"], v["seri"]
    if donem != DONEM:
        print(f"UYARI: beklenen dönem {DONEM}, veri setindeki en güncel ay {donem}", file=sys.stderr)
    aylar = sorted(seri)
    if donem not in seri:
        raise SystemExit(f"HATA: yakıt serisinde {donem} yok (son ay {aylar[-1]})")
    if "TR" not in il_oto:
        raise SystemExit("HATA: il veri setinde Türkiye (TR) satırı yok")

    iller = [(v["il_adlari"].get(k, k), k) for k in v["il_adlari"] if k != "TR" and k in il_oto]
    iller.sort(key=lambda x: tr_sira(x[0]))

    with open(VERI / "il_ea.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["donem", "il", "elektrikli_otomobil", "toplam_otomobil"])
        for ad, kod in iller:
            # TÜİK il × yakıt türü yayımlamıyor: bu sütun bilinçli olarak boş.
            w.writerow([donem, ad, "", il_oto[kod]])
        w.writerow([donem, "Türkiye", seri[donem].get("5", ""), il_oto["TR"]])

    with open(VERI / "turkiye_ea_aylik.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ay", "elektrikli_otomobil", "toplam_otomobil"])
        for ay in aylar:
            w.writerow([ay, seri[ay].get("5", ""), seri[ay].get("_T", "")])

    ozet = {
        "aciklama": "TÜİK resmî veri portalı açık JSON uç noktalarından il ve yakıt kırılımları.",
        "onemli_not": ("TÜİK il × yakıt türü kırılımını yayımlamıyor. "
                       "il_ea.csv'de elektrikli_otomobil sütunu bu yüzden yalnız "
                       "'Türkiye' satırında doludur."),
        "portal": PORTAL,
        "api_tabani": api,
        "dugum": {"nodeId": nid, "kod": dugum.get("code"), "ad": dugum.get("name")},
        "veri_setleri": {"il_ve_otomobil": DF_IL, "ulke_ve_yakit": DF_YAKIT},
        "boyutlar": v["boyutlar"],
        "boyut_buyuklukleri": v["boyut_buyuklukleri"],
        "donem": donem,
        "satir_sayilari": {"il_ea.csv_il": len(iller), "turkiye_ea_aylik.csv_ay": len(aylar)},
        "istekler": kayit,
    }
    with open(VERI / "kaynak_il_ea.json", "w", encoding="utf-8") as f:
        json.dump(ozet, f, ensure_ascii=False, indent=2)

    def tr_sayi(x):
        return f"{x:,}".replace(",", ".")

    print(f"API tabanı        : {api}")
    print(f"Dönem             : {donem}")
    print(f"İl sayısı         : {len(iller)}")
    print(f"Yakıt serisi      : {aylar[0]} … {aylar[-1]} ({len(aylar)} ay)")
    print(f"Türkiye otomobil  : {tr_sayi(il_oto['TR'])}")
    print(f"Türkiye elektrikli: {tr_sayi(seri[donem]['5'])}")
    print()
    for hedef in ["Isparta", "Antalya", "Kütahya", "Burdur", "Afyonkarahisar"]:
        for ad, kod in iller:
            if ad == hedef:
                print(f"  {ad:<16} otomobil {tr_sayi(il_oto[kod]):>9}   elektrikli: (TÜİK yayımlamıyor)")
                break


if __name__ == "__main__":
    main()
