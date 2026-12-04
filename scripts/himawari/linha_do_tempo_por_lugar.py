# -*- coding: utf-8 -*-
"""
Linha do tempo de 25/08 16 UTC a 26/08 07 UTC separada por LUGAR, com um mapa dos pontos.

Os movimentos de massa foram tres, em tres lugares diferentes:
  A  ruptura principal, flanco norte do Tsangbu Ri (Petley; cicatriz de campo de Adhikari et al. 2026), 02:52:16 UTC;
  B  evento sismico precursor ML 2,5, ~10 km a SSE, do outro lado da crista, ~9 km de profundidade, 02:35:12 UTC;
  C  segundo deslizamento, no Lhende Khola, na ponta do deposito, 05:59-06:00:35 UTC.
O "sitio" dos modelos (ponto USGS, posto por imagem, dentro do anfiteatro do Langtang Lirung) e outro ponto ainda.

Entradas opcionais (fora do repositorio; o script roda sem elas):
  --wwlln  CSV do WWLLN (tempo_utc, lat, lon, ..., dist_km, azim)
  --chuva  CSV horario do DHM (Time (UTC), Kakani (mm), Thamachit (mm))
Uso: python linha_do_tempo_por_lugar.py <saida.png> [--wwlln arq] [--chuva arq]
"""
import argparse
import csv
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

D = lambda s: datetime.strptime(s, "%d %H:%M").replace(year=2026, month=8)

PONTOS = {  # nome: (lat, lon, rotulo, cor, marcador)
    "A": (28.2921, 85.5271, "A  ruptura principal (cicatriz, Petley)", "#c0392b", "*"),
    "B": (28.21, 85.58, "B  precursor ML 2,5 (Fig. 2 de Adhikari)", "#8e44ad", "D"),
    "C": (28.3281, 85.4798, "C  2º deslizamento (USGS us7000tc90)", "#d35400", "s"),
    "S": (28.271, 85.515, "sítio dos modelos (ponto USGS no anfiteatro)", "#2471a3", "o"),
    "H": (28.298, 85.566, "origem sísmica de alta\nfrequência (±5 km)", "#7f8c8d", "x"),
    "T": (28.253, 85.366, "Timure / porto de Kyirong", "#117a65", "^"),
    "Y": (28.16, 85.34, "Syabrubesi (limnímetro)", "#117a65", "v"),
    "M": (28.184, 85.302, "Thamachit (DHM)", "#117a65", "P"),
}


def km(a, b):
    la1, lo1 = a
    la2, lo2 = b
    return np.hypot((lo2 - lo1) * 111.195 * np.cos(np.radians((la1 + la2) / 2)), (la2 - la1) * 111.195)


def rumo(a, b):
    dy = (b[0] - a[0]) * 111.195
    dx = (b[1] - a[1]) * 111.195 * np.cos(np.radians(a[0]))
    az = (np.degrees(np.arctan2(dx, dy)) + 360) % 360
    return ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"][
        int((az + 11.25) // 22.5) % 16].replace("W", "O")


POS = {"A": (-0.008, 0.016, "right"), "B": (0.012, -0.004, "left"), "C": (-0.008, 0.016, "right"),
       "S": (0.012, -0.010, "left"), "H": (0.018, 0.034, "left"), "T": (0.0, -0.020, "center"),
       "Y": (0.012, 0.0, "left"), "M": (0.012, 0.0, "left")}


def mapa(ax):
    a = PONTOS["A"][:2]
    for k, (la, lo, rot, cor, mk) in PONTOS.items():
        ax.plot(lo, la, mk, color=cor, ms=14 if k == "A" else 9, mec="k", mew=0.6, zorder=5)
        txt = rot
        if k in ("B", "C", "S", "T"):
            txt += "\n%.1f km a %s de A" % (km(a, (la, lo)), rumo(a, (la, lo)))
        dx, dy, ha = POS[k]
        ax.annotate(txt, (lo, la), (lo + dx, la + dy), fontsize=7.5, ha=ha, va="center", color=cor)
    ax.add_patch(plt.Circle((PONTOS["H"][1], PONTOS["H"][0]), 5 / 111.195 / np.cos(np.radians(28.3)), fill=False,
                            ls=":", color="#7f8c8d"))    # caixas da regiao (celulas do Himawari)
    for (la0, la1, lo0, lo1), nome in [((28.00, 28.22, 85.20, 85.85), "encosta sul (células 18–21 UTC)")]:
        ax.add_patch(plt.Rectangle((lo0, la0), lo1 - lo0, la1 - la0, fill=False, ec="#5dade2", lw=1, ls="--"))
        ax.text(lo0 + 0.005, la1 - 0.010, nome, fontsize=7, color="#2e86c1")
    ax.annotate("célula oeste (50–75 km O, 17–21:40 UTC) →", (85.26, 28.37), (85.26, 28.37), fontsize=7,
                color="#2e86c1", ha="left")
    # escala
    lo0, la0 = 85.56, 28.07
    ax.plot([lo0, lo0 + 10 / (111.195 * np.cos(np.radians(28.1)))], [la0, la0], "k-", lw=2)
    ax.text(lo0 + 0.05, la0 + 0.008, "10 km", fontsize=7.5, ha="center")
    ax.set_xlim(85.25, 85.68)
    ax.set_ylim(28.05, 28.42)
    ax.set_aspect(1 / np.cos(np.radians(28.25)))
    ax.grid(alpha=0.3)
    ax.set_xlabel("lon (°E)")
    ax.set_ylabel("lat (°N)")
    ax.set_title("Onde: três movimentos de massa em três lugares", fontsize=10)


FAIXAS = [
    ("região", "Atmosfera na região\n(30–75 km O/SO/S e leste)"),
    ("fonte", "Atmosfera sobre\na fonte (A e sítio)"),
    ("A", "A  ruptura principal\nflanco N do Tsangbu Ri"),
    ("B", "B  precursor ML 2,5\n~10 km SSE, ~9 km prof."),
    ("C", "C  2º deslizamento\nLhende Khola, ~6 km NO de A"),
    ("rio", "Rio abaixo\n(porto, Timure, Syabrubesi)"),
]


def linha(ax, wwlln, chuva):
    y = {k: len(FAIXAS) - 1 - i for i, (k, _) in enumerate(FAIXAS)}
    for k, rot in FAIXAS:
        ax.axhspan(y[k] - 0.45, y[k] + 0.45, color="#f4f6f7" if y[k] % 2 else "#ffffff", zorder=0)
    ax.set_yticks([y[k] for k, _ in FAIXAS])
    ax.set_yticklabels([r for _, r in FAIXAS], fontsize=8.5)

    def barra(k, t0, t1, txt, cor, dy=0.0, h=0.22, fs=7.2):
        ax.add_patch(plt.Rectangle((mdates.date2num(t0), y[k] + dy - h / 2), mdates.date2num(t1) - mdates.date2num(t0), h,
                                   color=cor, alpha=0.75, lw=0, zorder=2))
        ax.text(mdates.date2num(t0) + 0.003, y[k] + dy, txt, fontsize=fs, va="center", zorder=3)

    def ponto(k, t, txt, cor, mk="o", dy=0.0, ha="left", fs=7.2, dx=0.004):
        ax.plot(mdates.date2num(t), y[k] + dy, mk, color=cor, ms=8, mec="k", mew=0.5, zorder=4)
        ax.text(mdates.date2num(t) + (dx if ha == "left" else -dx), y[k] + dy, txt, fontsize=fs, va="center", ha=ha,
                zorder=4)

    # regiao
    barra("região", D("25 17:30"), D("25 21:40"), "células nas encostas do sul, 30–70 km O/SO (Himawari)", "#aed6f1", dy=0.2)
    barra("região", D("25 21:30"), D("26 01:00"), "sistema do planalto vem do leste; bigorna sobre a fonte 23:20", "#d6eaf8",
          dy=-0.05)
    if chuva:
        tt, mm = zip(*chuva)
        ax.bar([mdates.date2num(t) + 1 / 48 for t in tt], np.array(mm) * 0.08, width=1 / 30, bottom=y["região"] - 0.42,
               color="#1f618d", zorder=3)
        ax.text(mdates.date2num(D("26 01:10")), y["região"] - 0.33, "chuva em Thamachit (barras; máx. 3,2 mm/h às 21 UTC)",
                fontsize=6.8, color="#1f618d")
    if wwlln:
        for t, dkm in wwlln:
            ax.plot(mdates.date2num(t), y["região"] + 0.38, "|", color="#b7950b", ms=7, zorder=4)
        dm = min(d for _, d in wwlln)
        ax.text(mdates.date2num(D("26 01:05")), y["região"] + 0.38,
                "raios WWLLN: %d na noite, nenhum a menos de %d km" % (len(wwlln), int(dm)), fontsize=6.8,
                color="#7d6608", va="center")
    # sobre a fonte
    barra("fonte", D("25 18:00"), D("26 00:30"), "topo 215–235 K (nunca < 213 K); nuvem de gelo por cima", "#d6dbdf", dy=0.18)
    barra("fonte", D("26 00:30"), D("26 01:30"), "topo desce ao terreno", "#f5b7b1", dy=0.18)
    for t in ("25 17:50", "25 21:00", "25 22:10", "25 23:40"):
        ax.plot(mdates.date2num(D(t)), y["fonte"] - 0.12, "v", color="#1a5276", ms=7, zorder=4)
    ax.text(mdates.date2num(D("26 00:00")), y["fonte"] - 0.12,
            "▼ picos de água super-resfriada no ensemble assimilado (4–5×10⁷ kg); graupel → ~0 às 00:40",
            fontsize=6.8, va="center", color="#1a5276")
    barra("fonte", D("26 01:30"), D("26 02:52"), "nevoeiro/névoa no maciço (testemunhas); sem chuva no Nepal",
          "#eaecee", dy=-0.32, h=0.16, fs=6.6)
    # A
    for t in ("26 00:19", "26 01:05", "26 02:32"):
        ponto("A", D(t), "", "#a9a9a9", "d", dy=0.32)
    ax.text(mdates.date2num(D("26 00:12")), y["A"] + 0.32, "sinais anômalos CAS/ITP (não verificados)",
            fontsize=6.6, va="center", ha="right", color="#566573")
    ponto("A", D("26 02:52") + timedelta(seconds=16), "ruptura 02:52:16 (Ms 5,2 USGS; Mw 5,7 GFZ)", "#c0392b", "*",
          dy=0.1, ha="right")
    ponto("A", D("26 02:53"), "vídeo do drone 10:53 BJT", "#c0392b", "o", dy=-0.1, ha="left")
    ponto("A", D("26 02:30"), "estrondos de Hei Mu ~10:30 BJT (?)", "#e59866", "o", dy=-0.3, ha="right")
    ax.text(mdates.date2num(D("25 16:10")), y["A"] - 0.05, "geleira suspensa acelerando há meses (7→55 m/ano);\n>60 microssismos em 2 semanas",
            fontsize=6.8, va="center", color="#566573")
    # B
    ponto("B", D("26 02:35") + timedelta(seconds=12), "02:35:12, 17 min 4 s antes de A (Adhikari et al.)", "#8e44ad", "D",
          ha="right")
    ax.text(mdates.date2num(D("25 16:10")), y["B"], "outro lado da crista; tectônico 'menos provável' que slide-quake",
            fontsize=6.8, va="center", color="#566573")
    # C
    ponto("C", D("26 06:00"), "05:59–06:00:35, Ms 4,2, ~10⁷ m³\nsem testemunha; sem lago > 1 ha (S1/S2)", "#d35400", "s",
          ha="right")
    ax.text(mdates.date2num(D("25 16:10")), y["C"], "na ponta do depósito de A, onde ele encontra o Lhende Khola",
            fontsize=6.8, va="center", color="#566573")
    # rio
    for t, txt, dy in [("26 02:55", "Syabrubesi: última leitura 1,62 m", 0.32), ("26 02:59", "porto de Kyirong: fluxo na câmera 02:59:52", 0.16),
                       ("26 03:00", "Timure: tremor e cheia", 0.0), ("26 03:05", "Syabrubesi: limnímetro para", -0.16),
                       ("26 04:43", "cheia em Galchhi (Devghat 10:15)", -0.32)]:
        ponto("rio", D(t), txt, "#117a65", "o", dy=dy, fs=6.8)
    ponto("rio", D("26 03:30"), "SMS de alerta", "#117a65", "o", dy=-0.32, ha="right", fs=6.8)
    for t, cor in [("26 02:35:12", "#8e44ad"), ("26 02:52:16", "#c0392b"), ("26 06:00", "#d35400")]:
        tt = datetime.strptime("2026-08-" + t, "%Y-%m-%d %H:%M:%S" if t.count(":") == 2 else "%Y-%m-%d %H:%M")
        ax.axvline(mdates.date2num(tt), color=cor, lw=0.8, ls="--", zorder=1)
    ax.set_xlim(mdates.date2num(D("25 16:00")), mdates.date2num(D("26 07:00")))
    ax.set_ylim(-0.55, len(FAIXAS) - 0.45)
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H"))
    ax.set_xlabel("UTC (25/08 16 h → 26/08 07 h)   ·   NPT = UTC + 5:45   ·   BJT = UTC + 8")
    ax.grid(axis="x", alpha=0.3)
    ax.set_title("Quando, por lugar", fontsize=10)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("saida")
    p.add_argument("--wwlln")
    p.add_argument("--chuva")
    a = p.parse_args()
    ww = []
    if a.wwlln:
        for r in csv.DictReader(open(a.wwlln, encoding="utf-8")):
            t = datetime.strptime(r["tempo_utc"][:19], "%Y-%m-%d %H:%M:%S")
            if D("25 15:00") <= t <= D("26 02:52"):
                ww.append((t, float(r["dist_km"])))
    ch = []
    if a.chuva:
        for r in csv.reader(open(a.chuva, encoding="utf-8")):
            try:
                t = datetime.strptime(r[0], "%m/%d/%Y %H:%M:%S")
            except ValueError:
                continue
            if D("25 16:00") <= t < D("26 07:00"):
                ch.append((t, float(r[2] or 0)))
    fig = plt.figure(figsize=(18, 8.5))
    g = fig.add_gridspec(1, 2, width_ratios=[1, 2.35], wspace=0.22)
    mapa(fig.add_subplot(g[0]))
    linha(fig.add_subplot(g[1]), ww, ch)
    fig.suptitle("Evento de 25–26/08/2026: a atmosfera, a ruptura principal (A), o precursor (B) e o 2º deslizamento (C)",
                 fontsize=12)
    fig.savefig(a.saida, dpi=130, bbox_inches="tight")
    print("figura:", a.saida, "| raios WWLLN na noite:", len(ww), "| horas de chuva:", len(ch))


if __name__ == "__main__":
    main()
