# -*- coding: utf-8 -*-
"""
Antes/depois do gelo sobre a fonte com as 6 cenas PlanetScope (SR 4 bandas, 3 m, recortadas) de planet_pedido.py.

Para cada cena: composicao de cor verdadeira em dois recortes (A + anfiteatro + cume, ~4,5 km; e o vale de A a C),
com a mascara UDM2 (nuvem/sombra/neblina) em contorno. Sem banda SWIR, nao ha NDSI: o gelo/neve e lido pelo brilho
no azul e no visivel, e a UDM2 da a classe "neve" do Planet.

Saida: data/processed/planet/antes_depois_rgb.png e antes_depois.json (fracoes por ponto num raio de 150 m).
"""
import glob
import json
import os

import numpy as np
import rasterio
from rasterio.warp import transform

RAW = r"C:\Users\haas\github\Himalaia_2026\data\raw\planet\antes_depois"
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(AQUI, "..", "..", "data", "processed", "planet"))
PONTOS = {"A": (28.292, 85.527), "anfit.": (28.271, 85.515), "cume": (28.256, 85.519), "C": (28.328, 85.480)}
RECORTES = {"alto": (28.274, 85.520, 2300), "vale": (28.305, 85.505, 4200)}   # centro lat, lon, meia-largura (m)


def cenas():
    return sorted(glob.glob(os.path.join(RAW, "*_AnalyticMS_SR_clip.tif")))


def rgb(sr):
    b, g, r = [sr[i].astype(float) / 10000 for i in (0, 1, 2)]
    x = np.dstack([r, g, b])
    return np.clip(x / 0.9, 0, 1) ** (1 / 1.6)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(OUT, exist_ok=True)
    fs = cenas()
    fig, ax = plt.subplots(2, len(fs), figsize=(3.4 * len(fs), 7.2), squeeze=False)
    res = {}
    for k, f in enumerate(fs):
        item = os.path.basename(f).split("__")[2].replace("_3B_AnalyticMS_SR_clip.tif", "")
        fu = f.replace("_AnalyticMS_SR_clip.tif", "_udm2_clip.tif")
        with rasterio.open(f) as d, rasterio.open(fu) as u:
            sr = d.read()
            um = u.read()   # 1 clear, 2 snow, 3 shadow, 4 light haze, 5 heavy haze, 6 cloud, 7 confidence, 8 unusable
            crs, T = d.crs, d.transform
            img = rgb(sr)
            nuvem = (um[5] > 0) | (um[4] > 0) | (um[2] > 0)
            res[item] = {}
            for nome, (la, lo) in PONTOS.items():
                xs, ys = transform("EPSG:4326", crs, [lo], [la])
                c, l = ~T * (xs[0], ys[0])
                c, l = int(c), int(l)
                r = 50
                if 0 <= l - r and l + r < sr.shape[1] and 0 <= c - r and c + r < sr.shape[2]:
                    jan = (slice(l - r, l + r), slice(c - r, c + r))
                    valido = sr[0][jan] > 0
                    n = max(valido.sum(), 1)
                    res[item][nome] = {"nuvem": round(float((nuvem[jan] & valido).sum() / n), 2),
                                       "neve_udm2": round(float(((um[1][jan] > 0) & valido).sum() / n), 2),
                                       "limpo_udm2": round(float(((um[0][jan] > 0) & valido).sum() / n), 2),
                                       "azul_med": round(float(np.median(sr[0][jan][valido]) / 1e4), 3) if valido.any() else None}
                else:
                    res[item][nome] = None
            for i, (chave, (la, lo, h)) in enumerate(RECORTES.items()):
                xs, ys = transform("EPSG:4326", crs, [lo], [la])
                c, l = ~T * (xs[0], ys[0])
                px = h / abs(T.a)
                c0, c1 = int(max(c - px, 0)), int(min(c + px, sr.shape[2]))
                l0, l1 = int(max(l - px, 0)), int(min(l + px, sr.shape[1]))
                a = ax[i][k]
                a.imshow(img[l0:l1, c0:c1])
                a.contour(nuvem[l0:l1, c0:c1].astype(float), levels=[0.5], colors="#0969da", linewidths=0.5)
                for nome, (pla, plo) in PONTOS.items():
                    xx, yy = transform("EPSG:4326", crs, [plo], [pla])
                    pc, pl = ~T * (xx[0], yy[0])
                    if c0 <= pc < c1 and l0 <= pl < l1:
                        a.plot(pc - c0, pl - l0, "+", color="#cf222e", ms=9, mew=1.4)
                        a.text(pc - c0 + 10, pl - l0 - 8, nome, color="#cf222e", fontsize=8)
                a.set_xticks([])
                a.set_yticks([])
                if i == 0:
                    a.set_title("%s-%s-%s %s:%s UTC" % (item[:4], item[4:6], item[6:8], item[9:11], item[11:13]), fontsize=9)
    ax[0][0].set_ylabel("parte alta (~4,6 km)", fontsize=9)
    ax[1][0].set_ylabel("vale A -> C (~8,4 km)", fontsize=9)
    fig.suptitle("PlanetScope SR 3 m, cor verdadeira; contorno azul = nuvem/sombra/neblina (UDM2); cruzes: A, anfiteatro, cume, C",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "antes_depois_rgb.png"), dpi=120)
    json.dump(res, open(os.path.join(OUT, "antes_depois.json"), "w"), indent=1)
    for item, v in res.items():
        print(item, v)


if __name__ == "__main__":
    main()
