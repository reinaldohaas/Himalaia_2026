# -*- coding: utf-8 -*-
"""
Confere os pontos A e C indicados pelo pesquisador em 06/12/2026 contra os usados ate entao (Petley e USGS) e contra o
ponto do drone (24/10/2026), sobre o PlanetScope de 3 m antes (12/08) e depois (30/09/2026), com curvas do GLO-30.
Embaixo: perfil do GLO-30 (antes do evento) do A novo ao C novo, passando pelo ponto de Petley e pelo do drone.
Saida: data/processed/planet/pontos_a_c_pesquisador.png
"""
import glob
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject, transform
from scipy.ndimage import map_coordinates

RAW = r"C:\Users\haas\github\Himalaia_2026\data\raw"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "processed", "planet")
P = {"A novo": (28.286115, 85.541880, "#ffd400", "o"), "C novo": (28.305064, 85.502569, "#ffd400", "s"),
     "A Petley": (28.2921, 85.5271, "#ff3b30", "o"), "C USGS": (28.3281, 85.4798, "#ff3b30", "s"),
     "drone (24/10)": (28.293985, 85.523964, "#00e5ff", "*")}
CENAS = {"antes: 12/08/2026": "20260812_053438", "depois: 30/09/2026": "20260930_053943"}
RECORTES = [("A", 28.2895, 85.5320, 1700), ("vale", 28.306, 85.512, 4300)]


def main():
    dem = rasterio.open(os.path.join(RAW, "neve_erosao", "dem", "dem_glo30_himalaia_2026.tif"))
    z = dem.read(1).astype("float32")
    fig = plt.figure(figsize=(13, 17.5))
    gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 0.42])
    for k, (tit, cod) in enumerate(CENAS.items()):
        f = glob.glob(os.path.join(RAW, "planet", "antes_depois", "*%s*SR_clip.tif" % cod))[0]
        with rasterio.open(f) as d:
            for i, (nome, la, lo, h) in enumerate(RECORTES):
                x, y = transform("EPSG:4326", d.crs, [lo], [la])
                x, y = x[0], y[0]
                w = rasterio.windows.from_bounds(x - h, y - h, x + h, y + h, d.transform)
                n = 1150
                b = d.read([3, 2, 1], window=w, boundless=True, fill_value=0, out_shape=(3, n, n)).astype(float) / 1e4
                ax = fig.add_subplot(gs[i, k])
                e = [-h, h, -h, h]
                ax.imshow(np.clip(np.moveaxis(b, 0, 2) / 0.55, 0, 1) ** (1 / 1.7), extent=e)
                zz = np.zeros((300, 300), "float32")
                tt = rasterio.transform.from_bounds(x - h, y - h, x + h, y + h, 300, 300)
                reproject(z, zz, src_transform=dem.transform, src_crs=dem.crs, dst_transform=tt, dst_crs=d.crs,
                          resampling=Resampling.bilinear)
                g = np.linspace(-h, h, 300)
                ax.contour(g, -g, zz, levels=np.arange(3000, 7300, 100 if i == 0 else 500), colors="w", linewidths=0.4, alpha=0.6)
                ax.contour(g, -g, zz, levels=[5000], colors="#ff9f0a", linewidths=1.2)
                for nm, (pla, plo, cor, mk) in P.items():
                    px, py = transform("EPSG:4326", d.crs, [plo], [pla])
                    px, py = px[0] - x, py[0] - y
                    if abs(px) < h and abs(py) < h:
                        ax.plot(px, py, mk, color=cor, mec="k", ms=14 if mk == "*" else 10)
                        esq = nm.startswith("drone")
                        ax.annotate(nm, (px, py), xytext=(-9 if esq else 9, 7), textcoords="offset points", color="k", fontsize=9,
                                    ha="right" if esq else "left", bbox=dict(fc="w", ec="none", alpha=0.8, pad=1.2))
                ax.set_xlim(-h, h); ax.set_ylim(-h, h)
                ax.set_title("%s  (%.1f km de lado)" % (tit, 2 * h / 1000), fontsize=11)
                ax.set_xticks([]); ax.set_yticks([])
    ax = fig.add_subplot(gs[2, :])
    ordem = ["A novo", "A Petley", "drone (24/10)", "C novo"]
    s0 = 0.0
    S, Z = [], []
    for a, b in zip(ordem[:-1], ordem[1:]):
        la = np.linspace(P[a][0], P[b][0], 150); lo = np.linspace(P[a][1], P[b][1], 150)
        L = np.hypot((P[b][0] - P[a][0]) * 110.85, (P[b][1] - P[a][1]) * 98.1)
        c, l = ~dem.transform * (lo, la)
        zp = map_coordinates(z, [l - 0.5, c - 0.5], order=1)
        S += list(s0 + np.linspace(0, L, 150)); Z += list(zp)
        ax.plot(s0, zp[0], P[a][3], color=P[a][2], mec="k", ms=10)
        ax.annotate("%s, %.0f m" % (a, zp[0]), (s0, zp[0]), xytext=(6, 8), textcoords="offset points", fontsize=9)
        s0 += L
    ax.plot(s0, Z[-1], "s", color="#ffd400", mec="k", ms=10)
    ax.annotate("C novo, %.0f m" % Z[-1], (s0, Z[-1]), xytext=(-6, 12), textcoords="offset points", fontsize=9, ha="right")
    ax.plot(S, Z, "-", color="#444", lw=1.8, zorder=0)
    ax.set_xlabel("distância desde o A novo (km)"); ax.set_ylabel("altitude (m)")
    ax.set_title("Relevo antes do evento (GLO-30), de A novo a C novo", fontsize=11)
    ax.grid(alpha=0.3); ax.set_ylim(3300, 5600)
    fig.suptitle("Pontos do pesquisador (amarelo) e os usados até agora (vermelho). PlanetScope 3 m; linha laranja = 5.000 m", fontsize=12, y=0.995)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "pontos_a_c_pesquisador.png"), dpi=100)


if __name__ == "__main__":
    main()
