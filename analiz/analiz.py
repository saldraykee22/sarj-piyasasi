"""veri/aylik.csv ve veri/ac_dc.csv'den grafikleri ve README'deki sayıları üretir.

Çıktılar: grafikler/*.png, veri/sonuclar.json
"""
import calendar, json, pathlib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

KOK = pathlib.Path(__file__).resolve().parent.parent
GRAF = KOK / "grafikler"; GRAF.mkdir(exist_ok=True)

# Renkler: dataviz referans paleti, kategorik sıra 1-2 (doğrulayıcıdan geçti, açık zemin)
AC, DC = "#2a78d6", "#eb6834"
YUZEY, MUREKKEP, IKINCIL, SOLUK = "#fcfcfb", "#0b0b0b", "#52514e", "#898781"
plt.rcParams.update({
    "figure.facecolor": YUZEY, "axes.facecolor": YUZEY, "savefig.facecolor": YUZEY,
    "axes.edgecolor": SOLUK, "axes.labelcolor": IKINCIL, "xtick.color": SOLUK, "ytick.color": SOLUK,
    "text.color": MUREKKEP, "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e6e5e1", "grid.linewidth": 0.8, "axes.axisbelow": True,
})
AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def etiket(a):
    y, m = a.split("-"); return f"{AYLAR[int(m) - 1]} {y[2:]}"


def tr(x, ond=0):
    s = f"{x:,.{ond}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s


a = pd.read_csv(KOK / "veri" / "aylik.csv").set_index("ay")
d = pd.read_csv(KOK / "veri" / "ac_dc.csv").set_index("ay").join(a[["soket_ac", "soket_dc", "soket_toplam"]])
saat = pd.Series([calendar.monthrange(int(m[:4]), int(m[5:]))[1] * 24 for m in d.index], index=d.index)

a["ea_per_soket"] = a.ea_sayisi / a.soket_toplam
a["kw_per_ea"] = a.kurulu_guc_mw * 1000 / a.ea_sayisi
a["dc_soket_pay"] = 100 * a.soket_dc / a.soket_toplam
d["dc_soket_pay"] = 100 * d.soket_dc / d.soket_toplam
d["mwh_ac"] = d.enerji_ac_mwh / d.soket_ac
d["mwh_dc"] = d.enerji_dc_mwh / d.soket_dc
d["kat"] = d.mwh_dc / d.mwh_ac
d["dolu_ac"] = 100 * d.sure_ac_saat / (d.soket_ac * saat)
d["dolu_dc"] = 100 * d.sure_dc_saat / (d.soket_dc * saat)
d["kw_dc"] = 1000 * d.enerji_dc_mwh / d.sure_dc_saat
d["kwh_sarj_dc"] = 1000 * d.enerji_dc_mwh / d.sarj_dc
d["dk_sarj_dc"] = 60 * d.sure_dc_saat / d.sarj_dc


def kaydet(fig, ad, kaynak):
    fig.text(0.01, 0.01, kaynak, fontsize=8, color=SOLUK, ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.04 + 0.035 * kaynak.count("\n"), 1, 1))
    fig.savefig(GRAF / ad, dpi=160); plt.close(fig)


def x_ekseni(ax, idx, adim):
    ax.set_xticks(range(0, len(idx), adim)); ax.set_xticklabels([etiket(i) for i in idx[::adim]])


KAYNAK = "Kaynak: EPDK Şarj Hizmeti Piyasası Aylık İstatistikleri (Haz 2024 – Eki 2026 raporları)"

# 1 - Araç sayısı soketlerden hızlı büyüyor (Haziran 2024 = 100)
s = a.loc["2024-06":]
fig, ax = plt.subplots(figsize=(8, 4.2))
x = range(len(s))
ea = 100 * s.ea_sayisi / s.ea_sayisi.iloc[0]; sk = 100 * s.soket_toplam / s.soket_toplam.iloc[0]
ax.plot(x, ea, color=AC, lw=2); ax.plot(x, sk, color=DC, lw=2)
ax.text(len(s) - 1 + 0.4, ea.iloc[-1], f"Elektrikli araç  {ea.iloc[-1]:.0f}", color=MUREKKEP, va="center", fontsize=9)
ax.text(len(s) - 1 + 0.4, sk.iloc[-1], f"Şarj soketi  {sk.iloc[-1]:.0f}", color=MUREKKEP, va="center", fontsize=9)
for xi, yi, c in [(len(s) - 1, ea.iloc[-1], AC), (len(s) - 1, sk.iloc[-1], DC)]:
    ax.plot(xi, yi, "o", ms=6, color=c, mec=YUZEY, mew=2)
ax.set_xlim(-0.5, len(s) + 5); ax.set_ylim(0, None); x_ekseni(ax, s.index, 4)
ax.set_title("Araç sayısı şarj soketlerinden hızlı büyüyor  (Haziran 2024 = 100)", loc="left", fontsize=11, color=MUREKKEP)
kaydet(fig, "1-buyume.png", KAYNAK)

# 2 - DC soketlerin payı vs DC'nin enerjideki payı
fig, ax = plt.subplots(figsize=(8, 4.2))
x = range(len(d))
ax.plot(x, d.pay_enerji_dc, color=DC, lw=2); ax.plot(x, d.dc_soket_pay, color=AC, lw=2)
ax.text(len(d) - 1 + 0.3, d.pay_enerji_dc.iloc[-1], f"Enerjideki payı  %{tr(d.pay_enerji_dc.iloc[-1])}", va="center", fontsize=9)
ax.text(len(d) - 1 + 0.3, d.dc_soket_pay.iloc[-1], f"Soketlerdeki payı  %{tr(d.dc_soket_pay.iloc[-1], 1)}", va="center", fontsize=9)
ax.set_ylim(0, 100); ax.set_xlim(-0.5, len(d) + 4.5); x_ekseni(ax, d.index, 3)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"%{v:.0f}"))
ax.set_title("DC soketler sayıca %43, verilen enerjinin ise %80'inden fazlası", loc="left", fontsize=11)
kaydet(fig, "2-dc-payi.png", KAYNAK)

# 3 - Soket başına aylık enerji
fig, ax = plt.subplots(figsize=(8, 4.2))
w = 0.38
ax.bar([i - w / 2 - 0.01 for i in x], d.mwh_ac, width=w, color=AC, label="AC soket")
ax.bar([i + w / 2 + 0.01 for i in x], d.mwh_dc, width=w, color=DC, label="DC soket")
ax.legend(frameon=False, loc="upper left", fontsize=9)
ax.set_ylabel("MWh / soket / ay"); x_ekseni(ax, d.index, 3)
ax.set_title("Bir DC soket, bir AC soketin 5-10 katı enerji veriyor", loc="left", fontsize=11)
kaydet(fig, "3-soket-basina-enerji.png", KAYNAK)

# 4 - Doluluk: soketin ayın yüzde kaçında araç bağlı
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.plot(x, d.dolu_ac, color=AC, lw=2); ax.plot(x, d.dolu_dc, color=DC, lw=2)
ax.text(len(d) - 1 + 0.3, d.dolu_ac.iloc[-1] + 0.4, f"AC  %{tr(d.dolu_ac.iloc[-1], 1)}", va="center", fontsize=9)
ax.text(len(d) - 1 + 0.3, d.dolu_dc.iloc[-1] - 0.4, f"DC  %{tr(d.dolu_dc.iloc[-1], 1)}", va="center", fontsize=9)
ax.set_ylim(0, 20); ax.set_yticks(range(0, 21, 4)); ax.set_xlim(-0.5, len(d) + 3); x_ekseni(ax, d.index, 3)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"%{v:.0f}"))
ax.set_title("Soketler ayın yaklaşık %90'ında boş duruyor", loc="left", fontsize=11)
kaydet(fig, "4-doluluk.png", KAYNAK + "\nDoluluk = toplam şarj süresi / (soket sayısı × ayın saat sayısı)")

# 5 - Güç sınıfı: 151 kW üstü soketlerin toplam içindeki payı (çeyreklik)
g = pd.read_csv(KOK / "veri" / "guc_sinifi.csv").pivot(index="ceyrek", columns="sinif", values="soket")
gpay = 100 * g.div(g.sum(axis=1), axis=0)
fig, ax = plt.subplots(figsize=(8, 4.2))
xs = range(len(gpay))
ax.plot(xs, gpay["151kW+"], color=DC, lw=2, marker="o", ms=5, mec=YUZEY, mew=2)
for i in (0, len(gpay) - 1):
    ax.annotate(f"%{tr(gpay['151kW+'].iloc[i], 1)}", (i, gpay["151kW+"].iloc[i]), textcoords="offset points",
                xytext=(0, 9), ha="center", fontsize=9)
ax.set_ylim(0, 30); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"%{v:.0f}"))
ax.set_xticks(list(xs)[::2]); ax.set_xticklabels([c.replace("-Q", " Ç") for c in gpay.index[::2]])
ax.set_title("151 kW üstü ultra hızlı soketlerin toplamdaki payı iki katına çıktı", loc="left", fontsize=11)
kaydet(fig, "5-ultra-hizli.png", KAYNAK.replace("(Haz 2024 – Eki 2026 raporları)", "(Ekim 2026 raporu, çeyreklik)"))

# 6 - Antalya'nın ülke şarj tüketimindeki payı
il = pd.read_csv(KOK / "veri" / "il_tuketim.csv")
ant = il[il.il == "ANTALYA"].set_index("ay")
fig, ax = plt.subplots(figsize=(8, 4.2))
xa = range(len(ant))
ax.bar(xa, ant.pay_yuzde, width=0.7, color=AC)
for i in (int(ant.pay_yuzde.values.argmin()), int(ant.pay_yuzde.values.argmax())):
    ax.annotate(f"%{tr(ant.pay_yuzde.iloc[i], 1)}", (i, ant.pay_yuzde.iloc[i]), textcoords="offset points",
                xytext=(0, 4), ha="center", fontsize=9)
ax.set_ylim(0, 6); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"%{v:.0f}"))
x_ekseni(ax, ant.index, 3)
ax.set_title("Antalya'nın şarj tüketimindeki payı yazın yükseliyor", loc="left", fontsize=11)
kaydet(fig, "6-antalya.png", KAYNAK + "\nPay = Antalya'daki istasyonların tüketimi / Türkiye toplamı (EPDK 'ilk on il' grafiği)")

# 7 - Tüketimde ilk üç marka
mt = pd.read_csv(KOK / "veri" / "marka_tuketim.csv")
fig, ax = plt.subplots(figsize=(8, 4.2))
renk3 = {"Trugo": AC, "Zes": DC, "Eşarj": "#1baf7a"}
for mk, c in renk3.items():
    s3 = mt[mt.marka == mk].set_index("ay").pay_yuzde.reindex(d.index)
    ax.plot(range(len(s3)), s3.values, color=c, lw=2)
    ax.text(len(s3) - 1 + 0.3, s3.iloc[-1], f"{mk}  %{tr(s3.iloc[-1], 1)}", va="center", fontsize=9)
ax.set_ylim(0, 30); ax.set_xlim(-0.5, len(d) + 3.5); x_ekseni(ax, d.index, 3)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"%{v:.0f}"))
ax.set_title("Tüketimde ilk üç marka: enerjinin %43'ü", loc="left", fontsize=11)
kaydet(fig, "7-markalar.png", KAYNAK)

yg = pd.read_csv(KOK / "veri" / "yogunlasma.csv").set_index("ay")
ms = pd.read_csv(KOK / "veri" / "marka_soket.csv")
satis = pd.read_csv(KOK / "veri" / "ea_satis.csv").set_index("ay").satis

son, yil_once = "2026-10", "2025-10"
r = {
    "donem": {"soket_serisi": [a.index[0], a.index[-1]], "ac_dc_serisi": [d.index[0], d.index[-1]]},
    "ea": {"2024-06": int(a.ea_sayisi["2024-06"]), son: int(a.ea_sayisi[son])},
    "soket": {"2024-06": int(a.soket_toplam["2024-06"]), son: int(a.soket_toplam[son])},
    "ea_per_soket": {"2024-06": round(a.ea_per_soket["2024-06"], 2), son: round(a.ea_per_soket[son], 2)},
    "kw_per_ea": {"2024-06": round(a.kw_per_ea["2024-06"], 2), son: round(a.kw_per_ea[son], 2)},
    "son_yil_buyume": {"ea": round(a.ea_sayisi[son] / a.ea_sayisi[yil_once], 2),
                        "soket": round(a.soket_toplam[son] / a.soket_toplam[yil_once], 2),
                        "dc_soket": round(a.soket_dc[son] / a.soket_dc[yil_once], 2)},
    "dc_soket_pay": {"2023-06": round(a.dc_soket_pay["2023-06"], 1), "2025-06": round(a.dc_soket_pay["2025-06"], 1), son: round(a.dc_soket_pay[son], 1)},
    "dc_enerji_pay": {"min": float(d.pay_enerji_dc.min()), "max": float(d.pay_enerji_dc.max()), son: float(d.pay_enerji_dc[son])},
    "mwh_soket": {"ac_" + son: round(d.mwh_ac[son], 2), "dc_" + son: round(d.mwh_dc[son], 2),
                  "kat_min": round(d.kat.min(), 1), "kat_max": round(d.kat.max(), 1)},
    "dolu": {"ac_ort": round(d.dolu_ac.mean(), 1), "dc_ort": round(d.dolu_dc.mean(), 1),
             "ac_" + son: round(d.dolu_ac[son], 1), "dc_" + son: round(d.dolu_dc[son], 1)},
    "dc_ort_guc_kw": {d.index[0]: round(d.kw_dc.iloc[0], 1), son: round(d.kw_dc[son], 1)},
    "dc_sarj": {"kwh_" + son: round(d.kwh_sarj_dc[son], 1), "dk_" + son: round(d.dk_sarj_dc[son], 1)},
    "dc_yaz_zirvesi": {m: round(d.mwh_dc[m], 2) for m in ["2026-07", "2026-08"]},
    "soket_basina_enerji_yillik": {
        "dc": [round(d.mwh_dc[yil_once], 2), round(d.mwh_dc[son], 2), round(d.mwh_dc[son] / d.mwh_dc[yil_once], 2)],
        "ac": [round(d.mwh_ac[yil_once], 2), round(d.mwh_ac[son], 2), round(d.mwh_ac[son] / d.mwh_ac[yil_once], 2)],
    },
    "guc_sinifi_pay": {c: [round(gpay[c].iloc[0], 1), round(gpay[c].iloc[-1], 1)] for c in gpay.columns},
    "guc_sinifi_kat": {c: round(g[c].iloc[-1] / g[c].iloc[0], 2) for c in g.columns},
    "guc_donem": [g.index[0], g.index[-1]],
    "antalya": {"sira": sorted(set(int(x) for x in ant.sira)), "pay_min": [ant.pay_yuzde.idxmin(), float(ant.pay_yuzde.min())],
                "pay_max": [ant.pay_yuzde.idxmax(), float(ant.pay_yuzde.max())], "mwh_" + son: float(ant.tuketim_mwh[son]),
                "mwh_2026-07": float(ant.tuketim_mwh["2026-07"])},
    "yogunlasma": {m: {k: float(yg.loc[m, k]) for k in yg.columns if pd.notna(yg.loc[m, k])} for m in ["2024-06", "2025-07", son]},
    "marka_son": {r.marka: {"ac": int(r.soket_ac), "dc": int(r.soket_dc)} for r in ms[ms.ay == son].head(3).itertuples()},
    "tuketim_ilk3_son": {r.marka: float(r.pay_yuzde) for r in mt[mt.ay == son].head(3).itertuples()},
    "ea_satis_son12": int(satis.loc["2025-11":son].sum()),
}
(KOK / "veri" / "sonuclar.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(r, ensure_ascii=False, indent=1))
