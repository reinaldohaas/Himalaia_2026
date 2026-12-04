# -*- coding: utf-8 -*-
"""
Figuras da estereoscopia FY-2H x Himawari-9 (saida do estereo_fy2h_himawari.py).
  estereo_serie.png  altura dos topos sobre o macico ao longo da noite: estereo (mediana e p90) x altura de Tb, com os
                     niveis de 0 C, -38 C e o ponto frio do ERA5; linhas verticais na ruptura de A e no evento C
  estereo_mapas.png  mapas da altura estereo (posicao verdadeira do topo) nos horarios com mais nuvem sobre o macico
"""
import json
import os
from datetime import datetime

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
SAIDA = os.path.join(RAIZ, "data", "processed", "estereo_fy2h_himawari")
EVENTOS = {"A": (28.292, 85.527), "C": (28.328, 85.480)}
CAIXA = (27.9, 28.8, 84.8, 86.2)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    res = json.load(open(os.path.join(SAIDA, "estereo_resumo.json"), encoding="utf-8"))
    ok = {k: v for k, v in sorted(res.items()) if "fy_varredura_em_A" in v}
    t = [datetime.strptime(v["fy_varredura_em_A"], "%Y-%m-%d %H:%M:%S") for v in ok.values()]
    mac = [v.get("macico_27.9-28.8N_84.8-86.2E") or {} for v in ok.values()]
    # quebra a linha onde faltam imagens do FY-2H (mais de 40 min entre varreduras)
    quebra = [i for i in range(1, len(t)) if (t[i] - t[i - 1]).total_seconds() > 2400]
    for i in reversed(quebra):
        t.insert(i, t[i - 1] + (t[i] - t[i - 1]) / 2); mac.insert(i, {})
    g = lambda k: np.array([np.nan if m.get(k) is None else m.get(k) for m in mac], float)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ink, muted = "#1f2328", "#6e7781"
    ax.plot(t, g("z_mediana_km"), "-o", color="#1f5fa8", lw=2, ms=5, label="estereo, mediana")
    ax.plot(t, g("z_p90_km"), "-o", color="#7fb0e0", lw=2, ms=5, label="estereo, p90")
    ax.plot(t, g("z_tb_mediana_km"), "--", color=muted, lw=1.5, label="altura de Tb (perfil ERA5), mediana")
    for k, nome in (("z0C_km", "0 °C"), ("z_m38C_km", "-38 °C"), ("ponto_frio_km", "ponto frio")):
        tt = [datetime.strptime(v["fy_varredura_em_A"], "%Y-%m-%d %H:%M:%S") for v in ok.values()]
        y = [v.get(k) for v in ok.values()]
        ax.step(tt, y, where="mid", color="#afb8c1", lw=1)
        ax.text(tt[-1], y[-1] + 0.15, nome + " (ERA5) ", color=muted, fontsize=8, va="bottom", ha="right")
    for x, nome in ((datetime(2026, 8, 26, 2, 52, 16), "ruptura A 02:52"), (datetime(2026, 8, 26, 6, 0), "C 06:00")):
        ax.axvline(x, color=ink, lw=0.8, ls=":")
        ax.text(x, 0.5, " " + nome, color=ink, fontsize=8, rotation=90, va="bottom")
    ax.set_ylim(0, 20); ax.set_ylabel("altura do topo (km)", color=ink)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M")); ax.set_xlabel("UTC (varredura do FY-2H em A), 25-26/08/2026")
    ax.grid(axis="y", color="#eaeef2", lw=0.8); ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Topos sobre o maciço (%.1f-%.1f N, %.1f-%.1f E), nuvem com Tb < 253 K: FY-2H x Himawari-9" % CAIXA, fontsize=10, color=ink)
    ax.legend(fontsize=8, frameon=False, loc="lower left")
    fig.savefig(os.path.join(SAIDA, "estereo_serie.png"), dpi=120, bbox_inches="tight")

    # mapas: ate 8 horarios com mais nuvem com altura na caixa
    cand = sorted(ok, key=lambda k: -(ok[k].get("macico_27.9-28.8N_84.8-86.2E") or {}).get("nuvem_com_altura", 0))[:8]
    cand = sorted(cand)
    n = len(cand); nc = 4; nl = int(np.ceil(n / nc))
    fig, axs = plt.subplots(nl, nc, figsize=(4.1 * nc, 3.6 * nl), squeeze=False)
    for a, k in zip(axs.flat, cand):
        z = np.load(os.path.join(SAIDA, "estereo_%s.npz" % k))
        la, lo = z["la"], z["lo"]
        zz = np.where(z["tb"] < 253, z["z"], np.nan)
        im = a.imshow(zz, extent=[lo[0], lo[-1], la[-1], la[0]], cmap="Blues", vmin=4, vmax=18, aspect="auto", interpolation="nearest")
        a.contour(lo, la, z["tb"], [253], colors="#afb8c1", linewidths=0.6)
        for p, (y, x) in EVENTOS.items():
            a.plot(x, y, "+", color="#cf222e", ms=8, mew=1.5)
            a.text(x + 0.03, y + 0.03, p, color="#cf222e", fontsize=8)
        a.set_title("FY-2H %s (em A %s)" % (k[9:], ok[k]["fy_varredura_em_A"][11:19]), fontsize=8)
        a.tick_params(labelsize=7)
    for a in axs.flat[n:]:
        a.axis("off")
    fig.colorbar(im, ax=axs, shrink=0.6, label="altura estereo do topo (km); contorno cinza = Tb 253 K")
    fig.savefig(os.path.join(SAIDA, "estereo_mapas.png"), dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    main()
