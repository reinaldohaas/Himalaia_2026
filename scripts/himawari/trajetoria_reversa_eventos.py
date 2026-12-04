# -*- coding: utf-8 -*-
"""
Trajetoria reversa da nuvem sobre os dois movimentos de massa de 26/08/2026, no Himawari-9 B13 com paralaxe corrigida:
  A  ruptura principal, cicatriz do Tsangbu Ri (28,292 N, 85,527 E), 02:52:16 UTC;
  C  segundo deslizamento, no Lhende Khola (28,328 N, 85,480 E), 05:59-06:00:35 UTC.

Grade: a do processar_cena_paralaxe (scripts/himawari/gerar_produtos_paralaxe.py do repositorio principal), conferida na
auditoria de 01/12/2026 (docs/anotacoes/AUDITORIA_ANTIGRAVITY_HIMAWARI_KML_2026-12-01.md): geolocalizacao identica a do
ahi_hsd, paralaxe h(Tb) = 16 - 0,143 (Tb - 195) km (4,5-17 km) e relevo para Tb >= 270 K; 0,04 grau.

Metodo, para cada evento:
 1. serie de Tb no ponto e distancia ao topo mais proximo abaixo de 213, 235, 250 e 263 K, de 25/08 17:00 a 26/08 06:10;
 2. ancora: o ULTIMO quadro, ate a hora do evento, em que o ponto esta sob nuvem abaixo do limiar (235 K e 250 K);
 3. a partir dela, rastreio por objeto (componente conectado abaixo do limiar; a cada 10 min, o componente com maior
    sobreposicao com o anterior), para tras ate 17:00 e para frente ate a hora do evento.
Nada de correlacao de janela: o objeto e a nuvem inteira, e o relatorio da a escala dele (area, extremos).
Uso: python trajetoria_reversa_eventos.py <saida_dir>
"""
import json
import os
import sys
from datetime import datetime, timedelta

import numpy as np
from scipy import ndimage

sys.path.insert(0, r"C:\Users\haas\github\Himalaia_2026\scripts\himawari")
import gerar_produtos_paralaxe as gpp  # noqa: E402

EVENTOS = {"A": {"nome": "ruptura principal (cicatriz do Tsangbu Ri)", "lat": 28.292, "lon": 85.527,
                 "t": datetime(2026, 8, 26, 2, 52)},
           "C": {"nome": "2o deslizamento (Lhende Khola)", "lat": 28.328, "lon": 85.480,
                 "t": datetime(2026, 8, 26, 6, 0)}}
LIMS = (213.0, 235.0, 250.0, 263.0)
T0, T1 = datetime(2026, 8, 25, 17, 0), datetime(2026, 8, 26, 6, 10)


def grades(saida):
    cache = os.path.join(saida, "grades_10min_1700_0610.npz")
    if os.path.exists(cache):
        z = np.load(cache)
        return z["G"], z["la"], z["lo"], [datetime.strptime(s, "%Y%m%d%H%M") for s in z["t"]]
    G, ts = [], []
    t = T0
    while t <= T1:
        arq = gpp.get_arquivo(t)
        if arq:
            _, g, la, lo = gpp.processar_cena_paralaxe(arq, gpp.BOX_REG, gpp.DG_REG)
            G.append(g.astype(np.float32)); ts.append(t)
        t += timedelta(minutes=10)
    G = np.array(G)
    np.savez_compressed(cache, G=G, la=la, lo=lo, t=np.array([x.strftime("%Y%m%d%H%M") for x in ts]))
    return G, la, lo, ts


def main():
    saida = sys.argv[1]
    os.makedirs(saida, exist_ok=True)
    G, la, lo, ts = grades(saida)
    LO, LA = np.meshgrid(lo, la)
    AREA = (gpp.DG_REG * 111.2) ** 2 * np.cos(np.radians(LA))
    res, L = {}, []

    def resumo(m, g):
        return {"area_km2": int(AREA[m].sum()), "lat_c": round(float(LA[m].mean()), 2), "lon_c": round(float(LO[m].mean()), 2),
                "lat": [round(float(LA[m].min()), 2), round(float(LA[m].max()), 2)],
                "lon": [round(float(LO[m].min()), 2), round(float(LO[m].max()), 2)], "tb_min": round(float(np.nanmin(g[m])), 1)}

    def seguir(i0, r, c, lim, i_fim):
        lbl, _ = ndimage.label(G[i0] < lim)
        m0 = lbl == lbl[r, c]
        out = {ts[i0].strftime("%Y-%m-%dT%H:%MZ"): resumo(m0, G[i0])}
        for passo, lim_i in ((-1, 0), (1, i_fim)):
            m, i = m0, i0
            while (i + passo >= lim_i) if passo < 0 else (i + passo <= lim_i):
                i += passo
                lbl, n = ndimage.label(G[i] < lim)
                ov = np.bincount(lbl[m], minlength=n + 1); ov[0] = 0
                if ov.max() == 0:
                    out[ts[i].strftime("%Y-%m-%dT%H:%MZ")] = None
                    break
                m = lbl == ov.argmax()
                out[ts[i].strftime("%Y-%m-%dT%H:%MZ")] = resumo(m, G[i])
        return dict(sorted(out.items()))

    for k, ev in EVENTOS.items():
        r = int(np.argmin(abs(la - ev["lat"]))); c = int(np.argmin(abs(lo - ev["lon"])))
        d = np.hypot((LA - ev["lat"]) * 111.2, (LO - ev["lon"]) * 111.2 * np.cos(np.radians(ev["lat"])))
        serie = []
        for i, t in enumerate(ts):
            g = G[i]
            serie.append({"utc": t.strftime("%Y-%m-%dT%H:%MZ"), "tb": round(float(g[r, c]), 1),
                          **{"d%d" % L: (round(float(d[g < L].min()), 0) if (g < L).any() else None) for L in LIMS}})
        i_ev = max(i for i, t in enumerate(ts) if t <= ev["t"])
        trajs = {}
        for lim in (235.0, 250.0):
            sob = [i for i in range(i_ev + 1) if G[i][r, c] < lim]
            if not sob:
                trajs["%d" % lim] = {"ancora": None}
                continue
            i0 = sob[-1]
            trajs["%d" % lim] = {"ancora": ts[i0].strftime("%Y-%m-%dT%H:%MZ"),
                                 "objeto": seguir(i0, r, c, lim, i_ev)}
        res[k] = {"evento": ev["nome"], "lat": ev["lat"], "lon": ev["lon"], "hora_evento": ev["t"].strftime("%H:%M"),
                  "serie": serie, "trajetorias": trajs}
    json.dump(res, open(os.path.join(saida, "trajetoria_reversa_eventos.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    for k, v in res.items():
        L.append("=" * 100)
        L.append("%s  %s  (%.3f N, %.3f E), evento %s UTC" % (k, v["evento"], v["lat"], v["lon"], v["hora_evento"]))
        L.append("Tb no ponto e distancia (km) ao topo mais proximo abaixo de 213/235/250/263 K (a cada 30 min e nos quadros de 10 min apos 23:00)")
        for s in v["serie"]:
            if s["utc"][14:16] in ("00", "30") or s["utc"] >= "2026-08-25T23:00Z":
                L.append("  %s  Tb %5.1f   %s" % (s["utc"][11:16], s["tb"],
                         "  ".join("<%d: %4s" % (LL, "-" if s["d%d" % LL] is None else "%d" % s["d%d" % LL]) for LL in LIMS)))
        for lim, tr in v["trajetorias"].items():
            L.append("-- objeto < %s K: ancora %s" % (lim, tr["ancora"]))
            if tr["ancora"]:
                for u, o in tr["objeto"].items():
                    if o is None:
                        L.append("   %s  some (sem sobreposicao)" % u[11:16]); continue
                    if u[14:16] in ("00", "30") or u == tr["ancora"]:
                        L.append("   %s  %8d km2  centroide %.2f N %.2f E  lat %s lon %s  Tb min %.1f" % (
                            u[11:16], o["area_km2"], o["lat_c"], o["lon_c"], o["lat"], o["lon"], o["tb_min"]))
    open(os.path.join(saida, "trajetoria_reversa_eventos.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    figura(G, la, lo, ts, res, saida)


def figura(G, la, lo, ts, res, saida):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    fig = plt.figure(figsize=(18, 11))
    gs = fig.add_gridspec(2, 5, height_ratios=[1.0, 1.0])
    uts = [t.strftime("%Y-%m-%dT%H:%MZ") for t in ts]

    def marcar(ax):
        for k, cor, mk in (("A", "#ff3b30", "*"), ("C", "#ff9500", "s")):
            ax.plot(res[k]["lon"], res[k]["lat"], mk, color=cor, ms=12 if k == "A" else 7, mec="k", zorder=5)

    # 1) regional 00:20: a bigorna (objeto < 235 K) e o caminho do centroide dela desde 17:00
    i = uts.index("2026-08-26T00:20Z")
    ax = fig.add_subplot(gs[0, 0])
    s1 = (la >= 25.5) & (la <= 31.5); s2 = (lo >= 83.0) & (lo <= 92.0)
    ax.pcolormesh(lo[s2], la[s1], G[i][np.ix_(s1, s2)], cmap="gray_r", vmin=195, vmax=300, shading="auto")
    ax.contour(lo[s2], la[s1], G[i][np.ix_(s1, s2)], [235], colors="deepskyblue", linewidths=0.7)
    tr = res["A"]["trajetorias"]["235"]["objeto"]
    pts = [(o["lon_c"], o["lat_c"]) for u, o in tr.items() if o and u <= "2026-08-26T00:20Z"]
    ax.plot(*zip(*pts), "-", color="#ff3b30", lw=1.5)
    ax.plot(*pts[0], "o", color="#ff3b30", ms=5); ax.text(pts[0][0], pts[0][1] + 0.2, "17:00", fontsize=7, color="#ff3b30")
    marcar(ax)
    ax.set_xlim(83, 92); ax.set_ylim(25.5, 31.5); ax.set_aspect(1 / np.cos(np.radians(28.3)))
    ax.set_title("00:20: bigorna < 235 K (azul) e caminho\ndo centroide dela desde 17:00", fontsize=8.5)
    ax.tick_params(labelsize=7)
    # 2) zoom na fonte: a nuvem local antes do 2o deslizamento
    z1 = (la >= 27.95) & (la <= 28.65); z2 = (lo >= 85.15) & (lo <= 85.85)
    for j, q in enumerate(["2026-08-26T04:40Z", "2026-08-26T05:10Z", "2026-08-26T05:30Z", "2026-08-26T05:40Z"]):
        i = uts.index(q)
        ax = fig.add_subplot(gs[0, j + 1])
        sub = G[i][np.ix_(z1, z2)]
        ax.pcolormesh(lo[z2], la[z1], sub, cmap="gray_r", vmin=225, vmax=290, shading="auto")
        ax.contour(lo[z2], la[z1], sub, [250], colors="#ff9500", linewidths=1.2)
        ax.contour(lo[z2], la[z1], sub, [263], colors="#aaaaaa", linewidths=0.8)
        marcar(ax)
        ax.set_aspect(1 / np.cos(np.radians(28.3)))
        ax.set_title("%s UTC (%s NPT)\nlaranja 250 K, cinza 263 K; Tb em C %.0f K" % (
            q[11:16], (datetime.strptime(q, "%Y-%m-%dT%H:%MZ") + timedelta(hours=5, minutes=45)).strftime("%H:%M"),
            G[i][int(np.argmin(abs(la - res['C']['lat']))), int(np.argmin(abs(lo - res['C']['lon'])))]), fontsize=8.5)
        ax.tick_params(labelsize=7)
    for j, k in enumerate(("A", "C")):
        ax = fig.add_subplot(gs[1, [0, 2][j]:[2, 5][j]])
        tt = [datetime.strptime(s["utc"], "%Y-%m-%dT%H:%MZ") for s in res[k]["serie"]]
        ax.plot(tt, [s["tb"] for s in res[k]["serie"]], "k-", lw=2, label="Tb no ponto")
        ax.set_ylabel("Tb (K)"); ax.set_ylim(195, 300); ax.axhline(235, color="deepskyblue", lw=0.8, ls=":")
        ax2 = ax.twinx()
        for L, cor in ((213, "red"), (235, "deepskyblue"), (263, "#999999")):
            ax2.plot(tt, [np.nan if s["d%d" % L] is None else s["d%d" % L] for s in res[k]["serie"]], "-", color=cor, lw=1,
                     label="dist. ao topo < %d K" % L)
        ax2.set_ylim(0, 300); ax2.set_ylabel("km")
        ax.axvline(EVENTOS[k]["t"], color="#ff3b30" if k == "A" else "#ff9500", lw=1.5, ls="--")
        ax.set_title("%s: %s (%s UTC)" % (k, res[k]["evento"], res[k]["hora_evento"]), fontsize=10)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%H")); ax.grid(alpha=0.3)
        h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
        ax.legend(h1 + h2, l1 + l2, fontsize=7, loc="upper left")
    fig.suptitle("Himawari-9 B13 com paralaxe corrigida: A (estrela, ruptura 02:52 UTC) e C (quadrado, 2º deslizamento 06:00 UTC)",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(saida, "trajetoria_reversa_eventos.png"), dpi=120)


if __name__ == "__main__":
    main()
