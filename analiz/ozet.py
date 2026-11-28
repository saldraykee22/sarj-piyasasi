"""Tek sayfalık özet (A4): ozet/ozet.png ve ozet/ozet.pdf. Sayılar veri/sonuclar.json'dan gelir."""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

KOK = pathlib.Path(__file__).resolve().parent.parent
r = json.loads((KOK / "veri" / "sonuclar.json").read_text(encoding="utf-8"))
OUT = KOK / "ozet"; OUT.mkdir(exist_ok=True)
YUZEY, MUREKKEP, IKINCIL, SOLUK, CIZGI = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e6e5e1"


def tr(x, ond=0):
    return f"{x:,.{ond}f}".replace(",", "X").replace(".", ",").replace("X", ".")


son = "2026-10"
kartlar = [
    (tr(r["ea_per_soket"][son], 1), "soket başına elektrikli araç",
     f"Haziran 2024'te {tr(r['ea_per_soket']['2024-06'], 1)} idi."),
    (f"%{tr(r['dc_enerji_pay'][son])}", "enerjinin DC soketlerden geçen payı",
     f"DC soketler toplamın yalnız %{tr(r['dc_soket_pay'][son], 1)}'i."),
    (f"{tr(r['mwh_soket']['kat_min'])}–{tr(r['mwh_soket']['kat_max'])} kat", "DC soketin AC sokete göre enerjisi",
     f"Ekim 2026: {tr(r['mwh_soket']['dc_' + son], 2)} / {tr(r['mwh_soket']['ac_' + son], 2)} MWh/ay."),
    (f"%{tr(r['dolu']['dc_ort'], 1)}", "DC soketlerin ortalama doluluğu",
     f"AC %{tr(r['dolu']['ac_ort'], 1)}. Soketler zamanın ~%90'ında boş."),
    (f"%{tr(r['guc_sinifi_pay']['151kW+'][1], 1)}", "151 kW üstü ultra hızlı soket payı",
     f"2023 sonunda %{tr(r['guc_sinifi_pay']['151kW+'][0], 1)}; sayıları {tr(r['guc_sinifi_kat']['151kW+'], 1)} kat arttı."),
    (f"%{tr(r['antalya']['pay_max'][1], 1)}", "Antalya'nın tüketim payı",
     f"Temmuz 2026 zirvesi; Mart'ta %{tr(r['antalya']['pay_min'][1], 1)}."),
]

fig = plt.figure(figsize=(8.27, 11.69), facecolor=YUZEY)
fig.text(0.06, 0.955, "Türkiye Elektrikli Araç Şarj Piyasası", fontsize=19, weight="bold", color=MUREKKEP)
fig.text(0.06, 0.933, "EPDK'nın 29 aylık raporundan (Haziran 2024 – Ekim 2026) çıkarılan, kontrol edilmiş veri",
         fontsize=10, color=IKINCIL)

# Kartlar: 3 sütun x 2 satır
w, h, x0, y0, gx, gy = 0.28, 0.115, 0.06, 0.785, 0.02, 0.015
for i, (sayi, etiket, alt) in enumerate(kartlar):
    c, s = i % 3, i // 3
    x, y = x0 + c * (w + gx), y0 - s * (h + gy)
    ax = fig.add_axes([x, y, w, h]); ax.set_axis_off()
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, facecolor="#f3f2ee", edgecolor=CIZGI, lw=0.8))
    ax.text(0.07, 0.68, sayi, fontsize=20, weight="bold", color=MUREKKEP, transform=ax.transAxes, va="center")
    ax.text(0.07, 0.40, etiket, fontsize=8.2, color=MUREKKEP, transform=ax.transAxes, va="center")
    ax.text(0.07, 0.17, alt, fontsize=6.9, color=IKINCIL, transform=ax.transAxes, va="center", wrap=True)

# İki grafik
for i, ad in enumerate(["2-dc-payi.png", "1-buyume.png"]):
    ax = fig.add_axes([0.05, 0.43 - i * 0.215, 0.90, 0.205]); ax.set_axis_off()
    ax.imshow(mpimg.imread(KOK / "grafikler" / ad))

# Kendi verinizle
fig.text(0.06, 0.205, "Bir işletmecinin kendi oturum verisiyle aynı yöntemle:", fontsize=10.5, weight="bold", color=MUREKKEP)
maddeler = [
    "İstasyon bazında doluluk ve soket başına enerji sıralaması",
    "Saat × gün yoğunluk haritası, kuyruk riski olan istasyonlar",
    "Yeni DC istasyonu için yer skoru ve yaz zirvesine göre kapasite planı",
    "Tarife değişikliklerinin şarj sayısına etkisi (kontrol grubuyla)",
]
for i, m in enumerate(maddeler):
    fig.text(0.075, 0.18 - i * 0.022, "•  " + m, fontsize=9, color=MUREKKEP)

fig.add_artist(plt.Line2D([0.06, 0.94], [0.075, 0.075], color=CIZGI, lw=0.8))
fig.text(0.06, 0.055, "Alper Yusuf Kesici  ·  github.com/saldraykee22/sarj-piyasasi", fontsize=9, color=MUREKKEP)
fig.text(0.06, 0.037, "Kaynak: EPDK Şarj Hizmeti Piyasası Aylık İstatistikleri. Kod, veri ve yöntem notu repoda; "
         "her sayı yeniden üretilebilir.", fontsize=7.5, color=SOLUK)
fig.text(0.06, 0.022, "Doluluk = şarj süresi / (soket × ayın saati). Ülke ortalamasıdır; istasyon bazında veri kamuya açık değil.",
         fontsize=7.5, color=SOLUK)

fig.savefig(OUT / "ozet.png", dpi=170, facecolor=YUZEY)
fig.savefig(OUT / "ozet.pdf", facecolor=YUZEY)
print("ok")
