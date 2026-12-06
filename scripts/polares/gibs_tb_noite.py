# -*- coding: utf-8 -*-
"""
Passagens noturnas de satelites polares sobre a fonte na noite de 25-26/08/2026, pelas imagens abertas do NASA GIBS
(sem login): MODIS Aqua banda 31 (11 um, 1 km) e VIIRS banda I5 (11,45 um, 375 m) do Suomi NPP, NOAA-20 e NOAA-21.

As imagens do GIBS sao PNG coloridos; a paleta publicada (colormaps v1.3) da a Tb de cada cor em degraus de 0,6 K, e
aqui a cor e convertida de volta em Tb. As imagens estao em coordenadas aparentes (sem correcao de paralaxe) e sao o
composto noturno do dia; a hora de cada passagem sobre a fonte vem do catalogo CMR da NASA (inicio do granulo):
  Suomi NPP 20:48, NOAA-21 20:12, NOAA-20 21:06, Aqua 22:30 (granulos de 5-6 min).
O de 22:30 cai no primeiro episodio de aquecimento da bigorna (22:22-22:52, colapso_fy_him) e e a unica imagem de
1 km ou melhor dentro da janela do colapso.

Entradas: data/raw/gibs/*_zoom.png e as paletas MODIS_Brightness_Temp_Band31.xml e VIIRS_Brightness_Temp_BandI5.xml (baixados com WMS GetMap, caixa 27,6-29,0 N, 84,8-86,2 E, 560 x 560)
Saidas: data/processed/polares_gibs/gibs_tb_noite.{json,png}
Uso: python gibs_tb_noite.py
"""
import json
import os
import re

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
GIBS = r"C:\Users\haas\github\Himalaia_2026\data\raw\gibs"
SAIDA = os.path.join(RAIZ, "data", "processed", "polares_gibs")
CAIXA = (27.6, 29.0, 84.8, 86.2)
CENTRO = (28.28, 85.52)
PONTOS = {"A": (28.292, 85.527), "anfiteatro": (28.271, 85.515)}
CAMADAS = [("VIIRS_NOAA21_Brightness_Temp_BandI5_Night", "NOAA-21 VIIRS I5", "20:12", "VIIRS_Brightness_Temp_BandI5"),
           ("VIIRS_SNPP_Brightness_Temp_BandI5_Night", "Suomi NPP VIIRS I5", "20:48", "VIIRS_Brightness_Temp_BandI5"),
           ("VIIRS_NOAA20_Brightness_Temp_BandI5_Night", "NOAA-20 VIIRS I5", "21:06", "VIIRS_Brightness_Temp_BandI5"),
           ("MODIS_Aqua_Brightness_Temp_Band31_Night", "Aqua MODIS b31", "22:30", "MODIS_Brightness_Temp_Band31")]


def paleta(xml):
    t = open(xml, encoding="utf-8").read()
    ent = re.findall(r'rgb="(\d+),(\d+),(\d+)"[^>]*?value="[\(\[]([\d.]+),([\d.]+)[\)\]]"', t)
    rgb = np.array([[int(a), int(b), int(c)] for a, b, c, _, _ in ent])
    val = np.array([(float(x) + float(y)) / 2 for _, _, _, x, y in ent])
    return rgb, val


def decodifica(png, xml):
    import matplotlib.image as mpimg
    im = mpimg.imread(png)
    rgb = np.round(im[..., :3] * 255).astype(int)
    alfa = im[..., 3] if im.shape[-1] == 4 else np.ones(im.shape[:2])
    P, V = paleta(xml)
    chave = rgb[..., 0] * 65536 + rgb[..., 1] * 256 + rgb[..., 2]
    tab = dict(zip(P[:, 0] * 65536 + P[:, 1] * 256 + P[:, 2], V))
    tb = np.vectorize(lambda k: tab.get(k, np.nan), otypes=[float])(chave)
    falta = ~np.isfinite(tb) & (alfa > 0.5)
    if falta.any():                         # cor fora da paleta (reamostragem): cor mais proxima, se perto
        d = ((rgb[falta][:, None, :] - P[None, :, :]) ** 2).sum(-1)
        j = d.argmin(1)
        tb[np.where(falta)] = np.where(d[np.arange(len(j)), j] <= 12, V[j], np.nan)
    tb[alfa < 0.5] = np.nan
    return tb, float(np.mean(falta))


def km(la1, lo1, la2, lo2):
    return 111.2 * np.hypot(la2 - la1, (lo2 - lo1) * np.cos(np.radians(la1)))


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(SAIDA, exist_ok=True)
    res, campos = [], []
    for lay, nome, hora, cmap in CAMADAS:
        png = os.path.join(GIBS, lay + "_2026-08-25_zoom.png")
        xml = os.path.join(GIBS, cmap + ".xml")
        if not os.path.exists(png):
            continue
        tb, fora = decodifica(png, xml)
        n = tb.shape[0]
        la = np.linspace(CAIXA[1], CAIXA[0], n, endpoint=False) - (CAIXA[1] - CAIXA[0]) / n / 2
        lo = np.linspace(CAIXA[2], CAIXA[3], n, endpoint=False) + (CAIXA[3] - CAIXA[2]) / n / 2
        LO, LA = np.meshgrid(lo, la)
        d = km(CENTRO[0], CENTRO[1], LA, LO)
        f, e = d <= 5, (d >= 15) & (d <= 40)
        r = {"camada": lay, "satelite": nome, "hora_granulo_utc": hora, "fracao_cor_fora_da_paleta": round(fora, 4),
             "tb_fonte_media": round(float(np.nanmean(tb[f])), 1), "tb_fonte_min": round(float(np.nanmin(tb[f])), 1),
             "tb_fonte_max": round(float(np.nanmax(tb[f])), 1), "tb_fonte_dp": round(float(np.nanstd(tb[f])), 2),
             "tb_entorno_media": round(float(np.nanmean(tb[e])), 1), "textura_10km_dp": round(float(np.nanstd(tb[d <= 10])), 2)}
        res.append(r); campos.append((nome, hora, tb, LA, LO))
        print(r)
    json.dump({"nota": __doc__.strip().splitlines()[0], "caixa": CAIXA, "centro": CENTRO, "passagens": res},
              open(os.path.join(SAIDA, "gibs_tb_noite.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fig, axs = plt.subplots(1, len(campos), figsize=(4.2 * len(campos), 4.4), squeeze=False)
    for a, (nome, hora, tb, LA, LO) in zip(axs.flat, campos):
        im = a.imshow(tb, extent=[CAIXA[2], CAIXA[3], CAIXA[0], CAIXA[1]], cmap="Greys", vmin=205, vmax=285)
        a.add_patch(plt.Circle((CENTRO[1], CENTRO[0]), 5 / (111.2 * np.cos(np.radians(CENTRO[0]))), fill=False, color="#cf222e", lw=1))
        a.add_patch(plt.Circle((CENTRO[1], CENTRO[0]), 40 / (111.2 * np.cos(np.radians(CENTRO[0]))), fill=False, color="#cf222e", lw=0.6, ls="--"))
        for p, (y, x) in PONTOS.items():
            a.plot(x, y, "+", color="#cf222e", ms=6)
        a.set_title("%s, %s UTC" % (nome, hora), fontsize=9)
        a.tick_params(labelsize=7)
    fig.colorbar(im, ax=axs, shrink=0.8, label="Tb ~11 um (K), posicao aparente")
    fig.suptitle("Passagens polares na noite de 25/08/2026 (NASA GIBS, cor convertida em Tb). Circulos: 5 e 40 km em torno da fonte; "
                 "cruzes: A e o anfiteatro. Sem correcao de paralaxe.", fontsize=9)
    fig.savefig(os.path.join(SAIDA, "gibs_tb_noite.png"), dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    main()
