# -*- coding: utf-8 -*-
"""
Previas (tiles XYZ do Planet, ~19 m/px em z13) das cenas PlanetScope sobre a fonte, para escolher o par antes/depois
antes de gastar cota com pedidos. Os tiles sao de visualizacao e nao consomem a cota de download.

Saidas:
  data/raw/planet/previas/<id>.png          mosaico 3x3 de tiles z13 (~14 km) centrado no anfiteatro
  data/processed/planet/previas_antes_depois.png   painel com A, anfiteatro, cume e C marcados

Uso: python planet_previas.py id1 id2 ...
"""
import io
import math
import os
import sys

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from planet_chave import sessao  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
RAW = os.path.join(r"C:\Users\haas\github\Himalaia_2026\data\raw", "planet", "previas")
OUT = os.path.join(RAIZ, "data", "processed", "planet")
Z = 13
CENTRO = (28.280, 85.515)
PONTOS = {"A": (28.292, 85.527), "anfit.": (28.271, 85.515), "cume": (28.256, 85.519), "C": (28.328, 85.480)}


def xy(lat, lon, z=Z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def mosaico(s, item, tipo="PSScene"):
    cx, cy = xy(*CENTRO)
    x0, y0 = int(cx) - 1, int(cy) - 1
    img = Image.new("RGBA", (768, 768))
    for i in range(3):
        for j in range(3):
            u = "https://tiles.planet.com/data/v1/%s/%s/%d/%d/%d.png" % (tipo, item, Z, x0 + i, y0 + j)
            r = s.get(u, timeout=60)
            if r.status_code == 200:
                img.paste(Image.open(io.BytesIO(r.content)).convert("RGBA"), (256 * i, 256 * j))
    return img, x0, y0


def main(ids):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    s = sessao()
    n = len(ids)
    nc = min(4, n)
    nl = math.ceil(n / nc)
    fig, ax = plt.subplots(nl, nc, figsize=(4.2 * nc, 4.4 * nl), squeeze=False)
    for k, item in enumerate(ids):
        f = os.path.join(RAW, item + ".png")
        if os.path.exists(f):
            img = Image.open(f)
            cx, cy = xy(*CENTRO)
            x0, y0 = int(cx) - 1, int(cy) - 1
        else:
            img, x0, y0 = mosaico(s, item)
            img.save(f)
        a = ax[k // nc][k % nc]
        a.imshow(np.asarray(img))
        for nome, (la, lo) in PONTOS.items():
            px, py = xy(la, lo)
            a.plot((px - x0) * 256, (py - y0) * 256, "+", color="#cf222e", ms=10, mew=1.5)
            a.text((px - x0) * 256 + 8, (py - y0) * 256 - 6, nome, color="#cf222e", fontsize=8)
        a.set_title("%s-%s-%s %s:%s UTC" % (item[:4], item[4:6], item[6:8], item[9:11], item[11:13]), fontsize=9)
        a.set_xticks([])
        a.set_yticks([])
    for k in range(n, nl * nc):
        ax[k // nc][k % nc].axis("off")
    fig.suptitle("PlanetScope sobre a fonte (tiles z13, ~19 m/px, ~14 km de lado); cruzes: A, anfiteatro, cume, C",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "previas_antes_depois.png"), dpi=110)
    print("ok", os.path.join(OUT, "previas_antes_depois.png"))


if __name__ == "__main__":
    main(sys.argv[1:])
