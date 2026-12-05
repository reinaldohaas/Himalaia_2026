# -*- coding: utf-8 -*-
"""
Refaz os testes 3b (B03) e 3c (B05) do TESTES_PONTO_DRONE_COLAPSO_NUVEM.md com onze manhas, e nao so 25/08 como
referencia. Motivo: na r39 (rosenfeld_encosta_alta.py), 24 e 25/08 foram as manhas mais escuras do periodo e fizeram
26/08 parecer anomalo; contra dez manhas a r39 de 26/08 ficou dentro do normal.

Himawari-9, 20 a 30/08/2026, as 01:00, 01:20, 01:40, 02:00, 02:20 e 02:30 UTC (mesma geometria Sol-satelite em todos
os dias):
  B03 0,64 um (500 m): refletancia = albedo do arquivo / cos(zenite solar no ponto do drone), como no b03_ponto_drone.py
  B05 1,6 um (2 km): idem;  B13 10,4 um (2 km): Tb
Tudo ortorretificado na grade do b03_ponto_drone.py (0,002 grau, GLO-30 a 3"): cada celula e amostrada na posicao
aparente do chao na sua cota. NDSI = (B03 - B05)/(B03 + B05), com o B03 levado a ~2 km (media movel de 10 celulas).
Leitura (b05_neve_nuvem.py): neve NDSI ~0,6-0,9 e B13 265-280 K; nuvem de agua NDSI ~0-0,2; nuvem de gelo NDSI ~0,3-0,5
e fria no B13. O pixel de 2 km mistura neve, rocha e sombra.

Regioes:
  mancha  - acima de 5 km com B03(26) - B03(25) > 0,25 (definicao antiga, mantida para continuidade; depende de 25/08)
  LL_5_65 - encostas de 5 a 6,5 km do Langtang Lirung (28,24-28,30 N, 85,42-85,53 E), so pelo relevo, sem usar dia algum
  neve_25 - acima de 6 km com B03(25) > 0,6
  bacia   - bacia do ponto do drone
Saidas em data/processed/himawari_b03/: b03_b05_dez_manhas.json, .txt, _mapas.png, _dias.png
"""
import json
import os
import sys
from datetime import datetime

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import ahi_hsd as hsd  # noqa: E402
from fase_topo_10min import zenite_solar  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
RAW = r"C:\Users\haas\github\Himalaia_2026\data\raw"
D = os.path.join(RAIZ, "data", "processed", "himawari_b03")
TILE = os.path.join(RAIZ, "cluster", "wrf_lhende", "d04", "glo30_3s", "00001-00540.00001-00480")
P = (28.293985, 85.523964)
DIAS = ["202608%02d" % d for d in range(20, 31)]
HORAS = ["0100", "0120", "0140", "0200", "0220", "0230"]
lat = np.arange(28.36, 28.20, -0.002); lon = np.arange(85.42, 85.62, 0.002)
LON, LAT = np.meshgrid(lon, lat)


def arquivo(dia, hm, banda):
    pastas = {"B03": ["himawari_b03"], "B05": ["himawari_b05"], "B13": ["himawari_10min", "himawari_b13", "himawari_rosenfeld"]}[banda]
    res = "R05" if banda == "B03" else "R20"
    for p in pastas:
        f = os.path.join(RAW, p, "HS_H09_%s_%s_%s_FLDK_%s_S0310.DAT.bz2" % (dia, hm, banda, res))
        if os.path.exists(f):
            return f
    return None


def relevo_km(la, lo):
    z = np.fromfile(TILE, ">i2").reshape(480, 540).astype(float)
    r = 3.0 / 3600.0
    return z[((la - 28.08) / r).astype(int), ((lo - 85.30) / r).astype(int)] / 1000.0


def aparente(la0, lo0, h, sub):
    la, lo = la0, lo0
    for _ in range(10):
        tl, to = hsd.paralaxe(la, lo, h, sub)
        la, lo = la - (tl - la0), lo - (to - lo0)
    return la, lo


def amostra(s, campo, la, lo):
    c, l = hsd.ll2cl(la, lo, s["sub_lon"], s["cfac"], s["lfac"], s["coff"], s["loff"])
    i = np.rint(l).astype(int) - s["lin0"]; j = np.rint(c).astype(int) - 1
    ok = (i >= 0) & (i < campo.shape[0]) & (j >= 0) & (j < campo.shape[1])
    out = np.full(np.shape(la), np.nan)
    out[ok] = campo[i[ok], j[ok]]
    return out


def suaviza(a, n):
    v = np.nan_to_num(a); w = np.isfinite(a).astype(float)
    k = np.ones(n) / n
    f = lambda x: np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, np.apply_along_axis(lambda c: np.convolve(c, k, "same"), 0, x))
    with np.errstate(invalid="ignore", divide="ignore"):
        return f(v) / f(w)


def orto(arq, Z, t, refletancia):
    s = hsd.ler_segmento(arq)
    d = (np.array(aparente(P[0], P[1], 5.0, s["sub_lon"])) - np.array(P)) / 5.0
    la_ap, lo_ap = LAT + Z * d[0], LON + Z * d[1]
    if refletancia:
        sza = float(zenite_solar(t, *P))
        campo = s["rad"].astype(np.float64) * s["c_albedo"] / np.cos(np.radians(min(sza, 88.0)))
    else:
        campo = s["tb"].astype(np.float64)
    return amostra(s, campo, la_ap, lo_ap)


def regioes(Z):
    a26, a25 = np.load(os.path.join(D, "b03_orto.npz")), np.load(os.path.join(D, "b03_orto_20260825.npz"))
    bac = np.load(os.path.join(RAIZ, "data", "processed", "ponto_drone", "bacia_ponto.npz"))
    r = bac["lat"][1] - bac["lat"][0]
    mb = bac["mascara"][((LAT - bac["lat"][0]) / r).round().astype(int), ((LON - bac["lon"][0]) / r).round().astype(int)]
    janela = [k for k in a26.files if k.startswith("t") and "0050" <= k[1:] <= "0230" and k in a25.files]
    d_med = np.nanmean([a26[k] - a25[k] for k in janela], axis=0)
    r25 = np.nanmean([a25[k] for k in janela], axis=0)
    ll = (Z > 5.0) & (Z <= 6.5) & (LAT >= 28.24) & (LAT <= 28.30) & (LON >= 85.42) & (LON <= 85.53)
    return {"mancha": (Z > 5.0) & (d_med > 0.25), "LL_5_65": ll, "neve_25": (Z > 6.0) & (r25 > 0.6), "bacia": mb.astype(bool)}


def main():
    Z = relevo_km(LAT, LON)
    REG = regioes(Z)
    print("celulas", {k: int(v.sum()) for k, v in REG.items()}, flush=True)
    medias = {}
    res = {"horarios": HORAS, "celulas": {k: int(v.sum()) for k, v in REG.items()}, "dias": {}}
    for dia in DIAS:
        acum = {"B03": [], "B05": [], "B13": [], "NDSI": []}
        por_q = {}
        for hm in HORAS:
            f3, f5, f13 = arquivo(dia, hm, "B03"), arquivo(dia, hm, "B05"), arquivo(dia, hm, "B13")
            if not (f3 and f5 and f13):
                continue
            t = datetime.strptime(dia + hm, "%Y%m%d%H%M")
            r3 = orto(f3, Z, t, True); r5 = orto(f5, Z, t, True); t13 = orto(f13, Z, t, False)
            r3s = suaviza(r3, 10)
            with np.errstate(invalid="ignore", divide="ignore"):
                nd = (r3s - r5) / (r3s + r5)
            for k, v in (("B03", r3), ("B05", r5), ("B13", t13), ("NDSI", nd)):
                acum[k].append(v)
            por_q[hm] = {n: {"B03": round(float(np.nanmean(r3[m])), 3), "B05": round(float(np.nanmean(r5[m])), 3),
                             "NDSI": round(float(np.nanmean(nd[m])), 3), "T13": round(float(np.nanmean(t13[m])), 1)} for n, m in REG.items()}
        if not por_q:
            print(dia, "sem dados", flush=True)
            continue
        medias[dia] = {k: np.nanmean(v, axis=0) for k, v in acum.items()}
        e = {"quadros": por_q}
        for n, m in REG.items():
            e[n] = {k: round(float(np.nanmean(medias[dia][k][m])), 3 if k != "B13" else 1) for k in ("B03", "B05", "NDSI", "B13")}
        res["dias"][dia] = e
        print(dia, len(por_q), " | ".join("%s B03 %.2f B05 %.2f NDSI %.2f T13 %.0f" % (n, e[n]["B03"], e[n]["B05"], e[n]["NDSI"], e[n]["B13"])
                                          for n in REG), flush=True)
    outros = [d for d in res["dias"] if d != "20260826"]
    res["resumo_26_contra_outros"] = {}
    for n in REG:
        r = {}
        for k in ("B03", "B05", "NDSI", "B13"):
            v = np.array([res["dias"][d][n][k] for d in outros]); x = res["dias"]["20260826"][n][k]
            r[k] = {"dia_26": x, "outros_media": round(float(v.mean()), 3), "outros_min": round(float(v.min()), 3),
                    "outros_max": round(float(v.max()), 3), "z": round(float((x - v.mean()) / v.std(ddof=1)), 1),
                    "posicao_26_do_maior": int((v > x).sum()) + 1, "de": len(v) + 1}
        res["resumo_26_contra_outros"][n] = r
    json.dump(res, open(os.path.join(D, "b03_b05_dez_manhas.json"), "w", encoding="utf-8"), indent=1)
    lin = ["# Medias de 01:00-02:30 UTC (6 quadros por dia), pixels ortorretificados. 26/08 contra as outras manhas: valor,",
           "# media (min-max) das outras, z e posicao de 26/08 contando do maior.",
           "regiao   banda | 26/08 | outras: media (min-max) | z | posicao"]
    for n, r in res["resumo_26_contra_outros"].items():
        for k, v in r.items():
            lin.append("%-8s %-5s | %7.3f | %7.3f (%7.3f-%7.3f) | %5.1f | %d de %d" % (n, k, v["dia_26"], v["outros_media"], v["outros_min"],
                                                                                    v["outros_max"], v["z"], v["posicao_26_do_maior"], v["de"]))
    lin += ["", "dia      | " + " | ".join("%s: B03  B05  NDSI  T13" % n for n in REG)]
    for dia, e in res["dias"].items():
        lin.append(dia + " | " + " | ".join("%5.2f %5.2f %5.2f %5.0f" % (e[n]["B03"], e[n]["B05"], e[n]["NDSI"], e[n]["B13"]) for n in REG))
    txt = "\n".join(lin) + "\n"
    open(os.path.join(D, "b03_b05_dez_manhas.txt"), "w", encoding="utf-8").write(txt)
    print(txt)
    figuras(res, medias, REG, Z, outros)


def figuras(res, medias, REG, Z, outros):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ext = [lon[0], lon[-1], lat[-1], lat[0]]
    fig, axs = plt.subplots(2, 3, figsize=(15, 9))
    for i, k in enumerate(("B03", "B05")):
        pilha = np.array([medias[d][k] for d in outros])
        med, dp = np.nanmedian(pilha, axis=0), np.nanstd(pilha, axis=0, ddof=1)
        x = medias["20260826"][k]
        so25 = x - medias["20260825"][k]
        for j, (campo, tit, vv) in enumerate(((so25, "%s: 26/08 menos 25/08 (comparacao antiga)" % k, 0.4),
                                              (x - med, "%s: 26/08 menos a mediana das outras 10 manhas" % k, 0.4),
                                              ((x - med) / dp, "%s: (26/08 - mediana) / desvio padrao das outras" % k, 3))):
            ax = axs[i, j]
            im = ax.imshow(campo, extent=ext, cmap="RdBu_r", vmin=-vv, vmax=vv, interpolation="nearest")
            ax.contour(lon, lat, Z, [4, 5, 6, 6.5, 7], colors="#1f2328", linewidths=0.4)
            ax.contour(lon, lat, REG["bacia"].astype(float), [0.5], colors="#bc4c00", linewidths=1.2)
            ax.contour(lon, lat, REG["LL_5_65"].astype(float), [0.5], colors="#8250df", linewidths=0.8)
            ax.plot(P[1], P[0], "*", color="#bc4c00", ms=8)
            ax.set_title(tit, fontsize=9); fig.colorbar(im, ax=ax, shrink=0.75)
    fig.suptitle("Himawari-9, media de 01:00-02:30 UTC, ortorretificado (GLO-30). Outras manhas: 20-25 e 27-30/08. "
                 "Laranja: bacia do ponto do drone; roxo: encostas de 5-6,5 km do Langtang Lirung; relevo a cada km.", fontsize=9)
    fig.savefig(os.path.join(D, "b03_b05_dez_manhas_mapas.png"), dpi=100, bbox_inches="tight")

    dias = list(res["dias"])
    fig, axs = plt.subplots(4, len(REG), figsize=(4 * len(REG), 10), sharex=True)
    for j, n in enumerate(REG):
        for i, k in enumerate(("B03", "B05", "NDSI", "B13")):
            ax = axs[i, j]
            for q, d in enumerate(dias):
                ax.plot(q, res["dias"][d][n][k], "o", color="#cf222e" if d == "20260826" else ("#1f5fa8" if d == "20260825" else "#8c959f"), ms=6)
            if j == 0:
                ax.set_ylabel({"B13": "Tb 10,4 um (K)"}.get(k, k), fontsize=8)
            if i == 0:
                ax.set_title(n, fontsize=9)
        axs[-1, j].set_xticks(range(len(dias))); axs[-1, j].set_xticklabels([d[6:] for d in dias], fontsize=7)
    fig.suptitle("Medias de 01:00-02:30 UTC por manha (agosto de 2026). Vermelho: 26; azul: 25 (a referencia antiga).", fontsize=9)
    fig.savefig(os.path.join(D, "b03_b05_dez_manhas_dias.png"), dpi=100, bbox_inches="tight")


if __name__ == "__main__":
    main()
