# -*- coding: utf-8 -*-
"""
Que nuvem e a que se forma sobre A e C as 05:10-05:40 UTC de 26/08/2026 (20-50 min antes do 2o deslizamento)?
Himawari-9 multibanda, 05:00-06:00 UTC, na geometria do satelite (todas as bandas na mesma visada; sem paralaxe entre elas):
  B03 (0,64 um, 0,5 km): reflectancia = c' x radiancia / cos(zenite solar);
  B08, B09, B10 (6,2 / 6,9 / 7,3 um, vapor) e B13 (10,4 um), 2 km;  B07 (3,9 um) se existir.
Recorte em lat/lon APARENTE (o que o satelite ve) de 0,01 grau. A e C sao marcados duas vezes: onde apareceria o chao
(altitude do terreno) e onde apareceria um topo a 9,5 km acima deles (Tb ~240 K pela h(Tb) do projeto).

Testes por pixel, dentro do objeto frio (B13 < 250 K) mais perto da posicao aparente "topo sobre C":
  * BTD 6,2 - 10,4 um (B08 - B13): opaco e alto -> > -5 K; cirro fino sobre superficie quente -> muito negativo;
  * B10 - B13: nuvem espessa acima de ~5 km -> perto de 0;
  * reflectancia visivel do objeto contra a de 05:00 no mesmo lugar (antes da nuvem) e contra o entorno sem nuvem fria;
  * r39 (refletancia em 3,9 um, Rosenfeld & Lensky 1998): gotas de agua ~0,1-0,3; gelo e neve < ~0,05. Ressalva: em
    nuvem semitransparente sobre chao quente a r39 sobe sem haver agua (o B13 subestima a emissao em 3,9 um do conjunto).
Tambem lista todos os objetos frios (< 250 K, >= 20 px) do recorte, para comparar o de C com as celulas ao sul.
Uso: python nuvem_antes_c_multibanda.py <saida_dir>
"""
import glob
import json
import os
import sys
from datetime import datetime

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ahi_hsd as hsd  # noqa: E402

RAW = r"C:\Users\haas\github\Himalaia_2026\data\raw"
DIRS = {"B03": ["himawari_b03"], "B08": ["himawari_wv"], "B09": ["himawari_wv"], "B10": ["himawari_wv"],
        "B13": ["himawari_10min", "himawari_b13"], "B07": ["himawari_10min", "himawari_fase"]}
PONTOS = {"A": (28.292, 85.527, 5.0), "C": (28.328, 85.480, 3.6)}       # lat, lon, altitude aproximada do chao (km)
H_TOPO = 9.5
BOX = (27.9, 28.8, 84.9, 85.9)                                           # S N O E, aparente
DG = 0.01
HORAS = ["0500", "0510", "0520", "0530", "0540", "0550", "0600"]


def arquivo(banda, hm):
    for d in DIRS[banda]:
        f = glob.glob(os.path.join(RAW, d, "HS_H09_20260826_%s_%s_FLDK_R*_S0310.DAT.bz2" % (hm, banda)))
        if f:
            return f[0]
    return None


def zenite_solar(lat, lon, t):
    doy = t.timetuple().tm_yday
    g = 2 * np.pi / 365 * (doy - 1 + (t.hour - 12) / 24)
    decl = 0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g) - 0.006758 * np.cos(2 * g) + 0.000907 * np.sin(2 * g)
    eqt = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g) - 0.014615 * np.cos(2 * g) - 0.040849 * np.sin(2 * g))
    tst = t.hour * 60 + t.minute + eqt + 4 * lon
    ha = np.radians(tst / 4 - 180)
    la = np.radians(lat)
    return np.degrees(np.arccos(np.sin(la) * np.sin(decl) + np.cos(la) * np.cos(decl) * np.cos(ha)))


def planck(lam_um, T):
    h, c, k = 6.62607015e-34, 2.99792458e8, 1.380649e-23
    lam = lam_um * 1e-6
    return 2 * h * c ** 2 / lam ** 5 / (np.exp(h * c / (lam * k * T)) - 1) * 1e-6          # W m-2 sr-1 um-1


def r39(arq7, T13, LA, LO, t):
    """Refletancia em 3,9 um (Rosenfeld & Lensky 1998), como em fase_topo_10min.py:
    r39 = (L39 - B39(T13)) / (E39 cos(sza)/pi - B39(T13)); E39 = Planck do Sol a 5772 K, distancia Terra-Sol 1,0105 UA."""
    s = hsd.ler_segmento(arq7)
    c, l = hsd.ll2cl(LA, LO, s["sub_lon"], s["cfac"], s["lfac"], s["coff"], s["loff"])
    ci = np.rint(c).astype(int) - 1; li = np.rint(l).astype(int) - s["lin0"]
    ok = (ci >= 0) & (ci < s["rad"].shape[1]) & (li >= 0) & (li < s["rad"].shape[0])
    L = np.full(LA.shape, np.nan); L[ok] = s["rad"][li[ok], ci[ok]]
    e39 = np.pi * planck(s["lambda_um"], 5772.0) * (6.957e8 / 1.496e11) ** 2 / 1.0105 ** 2
    mu = np.cos(np.radians(zenite_solar(LA, LO, t)))
    Be = planck(s["lambda_um"], T13)
    return (L - Be) / (e39 * mu / np.pi - Be)


def aparente(lat, lon, h):
    la, lo = lat, lon
    for _ in range(12):
        tl, to = hsd.paralaxe(la, lo, h, 140.7)
        la -= tl - lat; lo -= to - lon
    return la, lo


def recorte(arq, LA, LO, t):
    s = hsd.ler_segmento(arq)
    c, l = hsd.ll2cl(LA, LO, s["sub_lon"], s["cfac"], s["lfac"], s["coff"], s["loff"])
    ci = np.rint(c).astype(int) - 1; li = np.rint(l).astype(int) - s["lin0"]
    ok = (ci >= 0) & (ci < s["tb"].shape[1]) & (li >= 0) & (li < s["tb"].shape[0])
    out = np.full(LA.shape, np.nan)
    if s["banda"] <= 6:
        out[ok] = s["rad"][li[ok], ci[ok]] * s["c_albedo"]
        out = out / np.cos(np.radians(np.minimum(zenite_solar(LA, LO, t), 85)))
    else:
        out[ok] = s["tb"][li[ok], ci[ok]]
    return out


def main():
    saida = sys.argv[1]
    os.makedirs(saida, exist_ok=True)
    la = np.arange(BOX[1], BOX[0] - 1e-9, -DG); lo = np.arange(BOX[2], BOX[3] + 1e-9, DG)
    LO, LA = np.meshgrid(lo, la)
    ap = {k: {"chao": aparente(v[0], v[1], v[2]), "topo": aparente(v[0], v[1], H_TOPO)} for k, v in PONTOS.items()}
    dados, res = {}, {"pontos_aparentes": {k: {kk: [round(x, 4) for x in vv] for kk, vv in v.items()} for k, v in ap.items()},
                      "quadros": {}}
    for hm in HORAS:
        t = datetime(2026, 8, 26, int(hm[:2]), int(hm[2:]))
        d = {}
        for b in DIRS:
            f = arquivo(b, hm)
            if f:
                d[b] = recorte(f, LA, LO, t)
        if "B07" in d and "B13" in d:
            d["R39"] = r39(arquivo("B07", hm), d["B13"], LA, LO, t)
        dados[hm] = d
    ref = dados["0500"]
    rC = int(np.argmin(abs(la - ap["C"]["topo"][0]))); cC = int(np.argmin(abs(lo - ap["C"]["topo"][1])))
    for hm, d in dados.items():
        q = {"bandas": sorted(d)}
        if "B13" in d:
            lbl, _ = ndimage.label(d["B13"] < 250)
            ids = np.unique(lbl[max(0, rC - 15):rC + 16, max(0, cC - 15):cC + 16]); ids = ids[ids > 0]
            if len(ids):
                # objeto frio com mais pixels perto da posicao aparente do topo sobre C
                k = max(ids, key=lambda i: (lbl[max(0, rC - 15):rC + 16, max(0, cC - 15):cC + 16] == i).sum())
                m = lbl == k
                fundo = (d["B13"] > 265) & (np.hypot(LA - ap["C"]["chao"][0], LO - ap["C"]["chao"][1]) < 0.3)
                q["objeto"] = {"n_px_0.01": int(m.sum()), "area_km2_aprox": int(m.sum() * (DG * 111.2) ** 2 * 0.88),
                               "lat_ap": round(float(LA[m].mean()), 3), "lon_ap": round(float(LO[m].mean()), 3)}
                for b, v in d.items():
                    q["objeto"][b + "_mediana"] = round(float(np.nanmedian(v[m])), 3)
                    q["objeto"][b + "_extremo"] = round(float(np.nanmin(v[m]) if b not in ("B03", "R39") else np.nanmax(v[m])), 3)
                    if b in ("B03", "R39"):
                        q["objeto"][b + "_fundo_sem_nuvem_fria_mediana"] = round(float(np.nanmedian(v[fundo])), 3)
                        if b in ref:
                            q["objeto"][b + "_mesmos_pixels_0500"] = round(float(np.nanmedian(ref[b][m])), 3)
                if "B07" in d:
                    q["objeto"]["BTD_B07_B13_mediana"] = round(float(np.nanmedian(d["B07"][m] - d["B13"][m])), 1)
                # todos os objetos frios do recorte (>= 20 px), para comparar o de C com as celulas ao sul
                lb, n = ndimage.label(d["B13"] < 250)
                outros = []
                for i in range(1, n + 1):
                    mi = lb == i
                    if mi.sum() < 20:
                        continue
                    o = {"n_px": int(mi.sum()), "lat_ap": round(float(LA[mi].mean()), 2), "lon_ap": round(float(LO[mi].mean()), 2),
                         "B13_min": round(float(np.nanmin(d["B13"][mi])), 1), "eh_o_de_C": bool(i == k)}
                    if "B08" in d:
                        o["BTD_B08_B13_med"] = round(float(np.nanmedian(d["B08"][mi] - d["B13"][mi])), 1)
                    for b in ("B03", "R39"):
                        if b in d:
                            o[b + "_med"] = round(float(np.nanmedian(d[b][mi])), 3)
                    outros.append(o)
                q["objetos_frios_no_recorte"] = sorted(outros, key=lambda o: -o["n_px"])
                if "B08" in d:
                    q["objeto"]["BTD_B08_B13_mediana"] = round(float(np.nanmedian(d["B08"][m] - d["B13"][m])), 1)
                    q["objeto"]["BTD_B08_B13_max"] = round(float(np.nanmax(d["B08"][m] - d["B13"][m])), 1)
                    q["fundo_BTD_B08_B13_mediana"] = round(float(np.nanmedian((d["B08"] - d["B13"])[fundo])), 1)
                if "B10" in d:
                    q["objeto"]["B10_menos_B13_mediana"] = round(float(np.nanmedian(d["B10"][m] - d["B13"][m])), 1)
            else:
                q["objeto"] = None
        res["quadros"][hm] = q
    json.dump(res, open(os.path.join(saida, "nuvem_antes_c_multibanda.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    np.savez_compressed(os.path.join(saida, "recortes_0500_0600.npz"), la=la, lo=lo,
                        **{"%s_%s" % (b, hm): v.astype(np.float32) for hm, d in dados.items() for b, v in d.items()})
    figura(dados, la, lo, ap, saida)


def figura(dados, la, lo, ap, saida):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    horas = [h for h in ("0500", "0520", "0530", "0540", "0600") if h in dados]
    bandas = [("B03", "Greys_r", 0, 1.0, "visível 0,64 µm (refl.)"), ("B13", "gray_r", 225, 290, "10,4 µm (K)"),
              ("R39", "viridis", 0, 0.3, "refletância 3,9 µm (r39)"),
              ("B08", "gray_r", 220, 250, "vapor 6,2 µm (K)"), ("B10", "gray_r", 225, 270, "vapor 7,3 µm (K)")]
    bandas = [b for b in bandas if any(b[0] in dados[h] for h in horas)]
    fig, axs = plt.subplots(len(bandas), len(horas), figsize=(3.4 * len(horas), 3.3 * len(bandas)), squeeze=False)
    for i, (b, cm, v0, v1, rot) in enumerate(bandas):
        for j, h in enumerate(horas):
            ax = axs[i, j]
            if b in dados[h]:
                im = ax.pcolormesh(lo, la, dados[h][b], cmap=cm, vmin=v0, vmax=v1, shading="auto")
                if "B13" in dados[h]:
                    ax.contour(lo, la, dados[h]["B13"], [250], colors="#ff9500", linewidths=1.0)
            for k, cor, mk in (("A", "#ff3b30", "*"), ("C", "#ff9500", "s")):
                ax.plot(ap[k]["chao"][1], ap[k]["chao"][0], mk, mfc="none", mec=cor, ms=9, mew=1.5)
                ax.plot(ap[k]["topo"][1], ap[k]["topo"][0], mk, color=cor, ms=8, mec="k")
            ax.set_aspect(1 / np.cos(np.radians(28.3))); ax.tick_params(labelsize=6)
            if i == 0:
                ax.set_title("%s:%s UTC (%s NPT)" % (h[:2], h[2:], {"0500": "10:45", "0520": "11:05", "0530": "11:15",
                                                                    "0540": "11:25", "0600": "11:45"}[h]), fontsize=9)
            if j == 0:
                ax.set_ylabel(rot, fontsize=9)
            if j == len(horas) - 1:
                plt.colorbar(im, ax=ax, fraction=0.046)
    fig.suptitle("Nuvem sobre A e C antes do 2º deslizamento (06:00 UTC), em coordenadas APARENTES do satélite. "
                 "Contorno laranja: B13 = 250 K. Símbolos cheios: onde apareceria um topo a 9,5 km sobre A (estrela) e C "
                 "(quadrado); vazados: onde aparece o chão.", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(saida, "nuvem_antes_c_multibanda.png"), dpi=115)


if __name__ == "__main__":
    main()
