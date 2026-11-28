"""EPDK Şarj Hizmeti Piyasası aylık istatistik PDF'lerini indirir."""
import re, html, json, hashlib, urllib.request, datetime, pathlib
LISTE = "https://www.epdk.gov.tr/Detay/Icerik/3-0-222/enerji-donusumusarj-hizmeti-piyasasi--istatistik"
AYLAR = {"ocak":1,"şubat":2,"mart":3,"nisan":4,"mayıs":5,"haziran":6,"temmuz":7,"ağustos":8,"eylül":9,"ekim":10,"kasım":11,"aralık":12}
UA = {"User-Agent": "Mozilla/5.0"}
kok = pathlib.Path(__file__).parent
ham = kok / "veri" / "ham"; ham.mkdir(parents=True, exist_ok=True)
import time
def get(u, deneme=5):
    for i in range(deneme):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
        except Exception as e:
            if i == deneme - 1: raise
            time.sleep(5 * (i + 1))
s = get(LISTE).decode("utf-8")
kayit = []
for m in re.finditer(r'<a[^>]*href="(/Detay/DownloadDocument\?id=[^"]+)"[^>]*>', s):
    t = re.search(r'title="([^"]*)"', m.group(0))
    baslik = html.unescape(t.group(1)) if t else ""
    k = baslik.lower().replace("nisan2026", "nisan 2026")
    ay = next((v for a, v in AYLAR.items() if a in k), None)
    yil = re.search(r"20\d\d", k)
    kayit.append({"baslik": baslik.strip(), "url": "https://www.epdk.gov.tr" + m.group(1), "ay": ay, "yil": int(yil.group()) if yil else None})
# Başlığında ay/yıl olmayan bağlantılar listedeki sıraya göre (en yeniden eskiye, aylık) tamamlanır
for i, r in enumerate(kayit):
    if r["ay"] is None or r["yil"] is None:
        o, s2 = kayit[i-1], kayit[i+1]
        y, a = o["yil"], o["ay"] - 1
        if a == 0: y, a = y - 1, 12
        r["yil"], r["ay"], r["tamamlandi"] = y, a, True
for r in kayit:
    ad = f"{r['yil']}-{r['ay']:02d}.pdf"; p = ham / ad
    if not p.exists(): p.write_bytes(get(r["url"]))
    r["dosya"] = ad; r["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
(kok / "veri" / "kaynaklar.json").write_text(json.dumps({"liste_sayfasi": LISTE, "indirme_tarihi": datetime.date.today().isoformat(), "raporlar": kayit}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(kayit), "rapor"); [print(r["dosya"], r.get("tamamlandi",""), r["baslik"][:60]) for r in kayit]
