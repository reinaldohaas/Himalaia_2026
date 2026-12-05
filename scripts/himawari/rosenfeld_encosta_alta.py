# -*- coding: utf-8 -*-
"""
Refletancia em 3,9 um (r39, Rosenfeld & Lensky 1998) na parte ALTA do macico, de manha, em 24, 25 e 26/08/2026,
nos mesmos horarios. Complementa o b05_neve_nuvem.py (B05 1,6 um), que achou nuvem de gotas presa as encostas altas
do Langtang Lirung em 26/08 00:50-03:00 UTC, por cima da neve, com topo a -15 a 0 C.

Por que outro caminho: essa nuvem esta quase na temperatura do chao. A mascara "Tb 8 K abaixo do ceu limpo" do
rosenfeld_comparacao.py nao a pega, e um diagrama T-re por faixa de Tb nao a separa do chao. Aqui se compara o
MESMO pixel ortorretificado (posicao aparente na cota do chao, GLO-30, grade do b03_orto.npz) no MESMO horario em
dias diferentes: o relevo, a sombra e a geometria se cancelam, e o que muda e o que esta sobre o chao.
  neve e gelo no chao: r39 baixa (~0,02-0,05);   rocha: r39 moderada;
  nuvem de gotas por cima da neve: r39 sobe (gotas pequenas refletem muito em 3,9 um);
  nuvem de gelo por cima: r39 fica baixa ou cai.
Regioes (as mesmas do b05_neve_nuvem.py):
  mancha  - celulas acima de 5 km com B03(26) - B03(25) > 0,25 na media de 00:50-02:30 (encostas do Langtang Lirung)
  neve_25 - celulas acima de 6 km com B03(25) > 0,6 (neve antiga do macico, controle)
  bacia   - bacia do ponto do drone (1,2 km2), acima da cicatriz de A
Limites: pixel de 2 km (a mancha tem ~1,3 km2, menos que um pixel; a bacia, ~5 pixels de 500 m); sol baixo antes de
~01:10 UTC (zenite > 74 graus): a r39 absoluta fica ruidosa, mas a comparacao entre dias no mesmo horario continua
valendo, porque a geometria e a mesma.
Uso: python rosenfeld_encosta_alta.py
Saidas em data/processed/rosenfeld_t_re/: rosenfeld_encosta_alta.json, .txt, .png
"""
import glob
import json
import os
import sys
from datetime import datetime

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import ahi_hsd as hsd  # noqa: E402
import nuvem_antes_c_multibanda as nm  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
D03 = os.path.join(RAIZ, "data", "processed", "himawari_b03")
SAIDA = os.path.join(RAIZ, "data", "processed", "rosenfeld_t_re")
DIRS = ["himawari_10min", "himawari_fase", "himawari_b13", "himawari_rosenfeld"]
DIAS = ["20260824", "20260825", "20260826"]
P = (28.293985, 85.523964)
HORAS = ["%02d%02d" % (h, m) for h in range(0, 7) for m in range(0, 60, 10) if "0040" <= "%02d%02d" % (h, m) <= "0600"]


def arquivo(dia, hm, banda):
    for d in DIRS:
        f = glob.glob(os.path.join(nm.RAW, d, "HS_H09_%s_%s_%s_FLDK_R20_S0310.DAT.bz2" % (dia, hm, banda)))
        if f:
            return f[0]
    return None


def amostra(s, campo, la, lo):
    c, l = hsd.ll2cl(la, lo, s["sub_lon"], s["cfac"], s["lfac"], s["coff"], s["loff"])
    i = np.rint(l).astype(int) - s["lin0"]; j = np.rint(c).astype(int) - 1
    out = np.full(np.shape(la), np.nan)
    ok = (i >= 0) & (i < campo.shape[0]) & (j >= 0) & (j < campo.shape[1])
    out[ok] = campo[i[ok], j[ok]]
    return out


def regioes():
    a26, a25 = np.load(os.path.join(D03, "b03_orto.npz")), np.load(os.path.join(D03, "b03_orto_20260825.npz"))
    lat, lon, Z = a26["lat"], a26["lon"], a26["Z"]
    LON, LAT = np.meshgrid(lon, lat)
    bac = np.load(os.path.join(RAIZ, "data", "processed", "ponto_drone", "bacia_ponto.npz"))
    r = bac["lat"][1] - bac["lat"][0]
    mb = bac["mascara"][((LAT - bac["lat"][0]) / r).round().astype(int), ((LON - bac["lon"][0]) / r).round().astype(int)]
    janela = [k for k in a26.files if k.startswith("t") and "0050" <= k[1:] <= "0230" and k in a25.files]
    d_med = np.nanmean([a26[k] - a25[k] for k in janela], axis=0)
    r25 = np.nanmean([a25[k] for k in janela], axis=0)
    return LAT, LON, Z, {"mancha": (Z > 5.0) & (d_med > 0.25), "neve_25": (Z > 6.0) & (r25 > 0.6), "bacia": mb.astype(bool)}


def campos(dia, hm, f7, f13, LAT, LON, Z):
    """r39 e Tb 10,4 um amostrados na posicao aparente de cada celula na cota do chao"""
    t = datetime.strptime(dia + hm, "%Y%m%d%H%M")
    s7, s13 = hsd.ler_segmento(f7), hsd.ler_segmento(f13)
    d = (np.array(nm.aparente(P[0], P[1], 5.0)) - np.array(P)) / 5.0
    la_ap, lo_ap = LAT + Z * d[0], LON + Z * d[1]
    T = amostra(s13, s13["tb"].astype(np.float64), la_ap, lo_ap)
    L = amostra(s7, s7["rad"].astype(np.float64), la_ap, lo_ap)
    e39 = np.pi * nm.planck(s7["lambda_um"], 5772.0) * (6.957e8 / 1.496e11) ** 2 / 1.0105 ** 2
    sza = nm.zenite_solar(LAT, LON, t)
    Be = nm.planck(s7["lambda_um"], T)
    return (L - Be) / (e39 * np.cos(np.radians(sza)) / np.pi - Be), T


MAPA_HORAS = ("0100", "0120", "0140", "0200", "0220", "0230")   # horarios que existem nos tres dias
CAMPOS = {}


def main():
    LAT, LON, Z, REG = regioes()
    res = {"celulas": {k: int(v.sum()) for k, v in REG.items()}, "dias": {}}
    for dia in DIAS:
        for hm in HORAS:
            f7, f13 = arquivo(dia, hm, "B07"), arquivo(dia, hm, "B13")
            if not (f7 and f13):
                continue
            R, T = campos(dia, hm, f7, f13, LAT, LON, Z)
            t = datetime.strptime(dia + hm, "%Y%m%d%H%M")
            ent = {"sza": round(float(nm.zenite_solar(P[0], P[1], t)), 1)}
            if hm in MAPA_HORAS:
                CAMPOS.setdefault(dia, {})[hm] = (R, T)
            for n, m in REG.items():
                ent[n] = {"r39": round(float(np.nanmedian(R[m])), 3), "T13": round(float(np.nanmedian(T[m])), 1)}
            res["dias"].setdefault(dia, {})[hm] = ent
            print(dia, hm, ent, flush=True)
    lin = ["# r39 e T13 (medianas) nos mesmos pixels ortorretificados; mancha = encostas altas do Langtang Lirung (>5 km),",
           "# neve_25 = neve antiga >6 km, bacia = bacia do ponto do drone.",
           "UTC   sza  | mancha r39 24/25/26        | neve_25 r39 24/25/26      | bacia r39 24/25/26        | mancha T13 24/25/26"]
    for hm in HORAS:
        g = {dia: res["dias"].get(dia, {}).get(hm) for dia in DIAS}
        if not g["20260826"]:
            continue
        f = lambda n, v: " ".join("%6.3f" % g[dd][n][v] if g[dd] else "   -  " for dd in DIAS) if v == "r39" else \
            " ".join("%5.1f" % g[dd][n][v] if g[dd] else "  -  " for dd in DIAS)
        lin.append("%s %5.1f | %s | %s | %s | %s" % (hm, g["20260826"]["sza"], f("mancha", "r39"), f("neve_25", "r39"),
                                                    f("bacia", "r39"), f("mancha", "T13")))
    txt = "\n".join(lin) + "\n"
    open(os.path.join(SAIDA, "rosenfeld_encosta_alta.txt"), "w", encoding="utf-8").write(txt)
    json.dump(res, open(os.path.join(SAIDA, "rosenfeld_encosta_alta.json"), "w", encoding="utf-8"), indent=1)
    print(txt)
    figura(res)
    mapa(LAT, LON, Z, REG, res)
    referencias(LAT, LON, Z, REG)


def figura(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cores = {"20260824": "#8c959f", "20260825": "#1f5fa8", "20260826": "#cf222e"}
    rot = {"20260824": "24/08", "20260825": "25/08", "20260826": "26/08"}
    tit = {"mancha": "encostas altas do Langtang Lirung (>5 km)", "neve_25": "neve antiga do macico (>6 km)",
           "bacia": "bacia do ponto do drone (acima de A)"}
    fig, axs = plt.subplots(2, 3, figsize=(14, 7), sharex=True)
    for j, n in enumerate(("mancha", "neve_25", "bacia")):
        for dia in DIAS:
            hs = sorted(res["dias"].get(dia, {}))
            x = [int(h[:2]) + int(h[2:]) / 60 for h in hs]
            axs[0, j].plot(x, [res["dias"][dia][h][n]["r39"] for h in hs], "-o", ms=3, color=cores[dia], label=rot[dia])
            axs[1, j].plot(x, [res["dias"][dia][h][n]["T13"] for h in hs], "-o", ms=3, color=cores[dia], label=rot[dia])
        axs[0, j].set_title(tit[n], fontsize=9); axs[0, j].set_ylim(0, 0.4)
        axs[0, j].axhspan(0, 0.05, color="#dbe9f6", lw=0); axs[0, j].axhspan(0.10, 0.4, color="#fde8d4", lw=0)
        axs[1, j].set_xlabel("UTC")
        for a in axs[:, j]:
            a.axvline(52 / 60 + 2, color="#1f2328", lw=0.8, ls=":")
    axs[0, 0].set_ylabel("r39 mediana"); axs[1, 0].set_ylabel("Tb 10,4 um mediana (K)")
    axs[0, 0].legend(fontsize=8, frameon=False)
    axs[0, 2].text(2.9, 0.37, "ruptura de A 02:52", fontsize=7, ha="right")
    fig.suptitle("Parte alta do macico, mesmos pixels ortorretificados e mesmos horarios: r39 (3,9 um; faixa azul = gelo/neve, "
                 "laranja = gotas) e Tb. Himawari-9.", fontsize=9)
    fig.savefig(os.path.join(SAIDA, "rosenfeld_encosta_alta.png"), dpi=110, bbox_inches="tight")


def mapa(LAT, LON, Z, REG, res):
    """media de 01:00-02:30 (horarios comuns): r39 de 26/08 menos a media de 24 e 25/08, e 24 menos 25 como ruido"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    hs = [h for h in MAPA_HORAS if all(h in CAMPOS.get(d, {}) for d in DIAS)]
    m = {d: (np.nanmean([CAMPOS[d][h][0] for h in hs], axis=0), np.nanmean([CAMPOS[d][h][1] for h in hs], axis=0)) for d in DIAS}
    dr = m["20260826"][0] - (m["20260824"][0] + m["20260825"][0]) / 2
    dt = m["20260826"][1] - (m["20260824"][1] + m["20260825"][1]) / 2
    ruido = m["20260824"][0] - m["20260825"][0]
    res["mapa_0100_0230"] = {"horarios": hs}
    for faixa, k in (("acima_6km", Z > 6.0), ("5_6km", (Z > 5.0) & (Z <= 6.0)), ("4_5km", (Z > 4.0) & (Z <= 5.0)),
                     ("3_4km", (Z > 3.0) & (Z <= 4.0)), ("abaixo_3km", Z <= 3.0)):
        res["mapa_0100_0230"][faixa] = {"celulas": int(k.sum()), "dr39_26_menos_24e25": round(float(np.nanmedian(dr[k])), 3),
                                         "dr39_24_menos_25": round(float(np.nanmedian(ruido[k])), 3),
                                         "dT13_26_menos_24e25": round(float(np.nanmedian(dt[k])), 1)}
    json.dump(res, open(os.path.join(SAIDA, "rosenfeld_encosta_alta.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(res["mapa_0100_0230"], indent=1))
    ext = [LON.min(), LON.max(), LAT.min(), LAT.max()]
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
    for ax, campo, tit, cm, vv in zip(axs, (dr, ruido, dt),
                                      ("r39: 26/08 menos media de 24 e 25/08", "r39: 24/08 menos 25/08 (ruido entre dias)",
                                       "Tb 10,4 um: 26/08 menos media de 24 e 25/08 (K)"),
                                      ("RdBu_r", "RdBu_r", "RdBu_r"), (0.12, 0.12, 15)):
        im = ax.imshow(campo, extent=ext, origin="upper" if LAT[0, 0] > LAT[-1, 0] else "lower", cmap=cm, vmin=-vv, vmax=vv, aspect="auto")
        ax.contour(LON, LAT, Z, [3, 4, 5, 6, 7], colors="#1f2328", linewidths=0.5)
        ax.contour(LON, LAT, REG["bacia"].astype(float), [0.5], colors="#bc4c00", linewidths=1.2)
        ax.plot(P[1], P[0], "+", color="#bc4c00", ms=9, mew=1.5)
        ax.set_title(tit, fontsize=9); fig.colorbar(im, ax=ax, shrink=0.8)
    fig.suptitle("Media de %s UTC, pixels ortorretificados na cota do chao (GLO-30). Contornos: relevo a cada 1 km (3-7 km); "
                 "laranja: bacia do ponto do drone." % ", ".join(h[:2] + ":" + h[2:] for h in hs), fontsize=9)
    fig.savefig(os.path.join(SAIDA, "rosenfeld_encosta_alta_mapa.png"), dpi=110, bbox_inches="tight")


DIAS_REF = ["20260820", "20260821", "20260822", "20260823", "20260824", "20260825", "20260826",
            "20260827", "20260828", "20260829", "20260830"]
JANELA_REF = ("0100", "0120", "0140", "0200", "0220", "0230")   # 01:00-02:30, antes da ruptura, em todos os dias


def referencias(LAT, LON, Z, REG):
    """26/08 contra dez manhas (20-25 e 27-30/08), mesmos pixels e horarios 01:00-02:30. Cada quadro leva a fracao da
    caixa com Tb < 250 K (nuvem fria por perto) e a Tb mediana de cada regiao, para separar manha limpa de nublada."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = {"janela": list(JANELA_REF), "dias": {}}
    for dia in DIAS_REF:
        q = {}
        for hm in JANELA_REF:
            f7, f13 = arquivo(dia, hm, "B07"), arquivo(dia, hm, "B13")
            if not (f7 and f13):
                continue
            R, T = campos(dia, hm, f7, f13, LAT, LON, Z)
            q[hm] = {"frac_caixa_tb_lt_250": round(float(np.nanmean(T < 250)), 3)}
            for n, m in REG.items():
                q[hm][n] = {"r39": round(float(np.nanmedian(R[m])), 3), "T13": round(float(np.nanmedian(T[m])), 1)}
        if not q:
            continue
        e = {"quadros": q, "n_quadros": len(q), "frac_caixa_tb_lt_250_max": max(v["frac_caixa_tb_lt_250"] for v in q.values())}
        for n in REG:
            r = [v[n]["r39"] for v in q.values()]; tt = [v[n]["T13"] for v in q.values()]
            e[n] = {"r39_media": round(float(np.mean(r)), 3), "r39_min": min(r), "r39_max": max(r),
                    "T13_media": round(float(np.mean(tt)), 1)}
        out["dias"][dia] = e
        print("ref", dia, len(q), "frio max %.2f" % e["frac_caixa_tb_lt_250_max"],
              " ".join("%s r39 %.3f T %.1f" % (n, e[n]["r39_media"], e[n]["T13_media"]) for n in REG), flush=True)
    outros = [d for d in out["dias"] if d != "20260826"]
    out["resumo"] = {}
    for n in REG:
        v = np.array([out["dias"][d][n]["r39_media"] for d in outros])
        x = out["dias"].get("20260826", {}).get(n, {}).get("r39_media")
        out["resumo"][n] = {"outros_dias_n": len(v), "outros_media": round(float(v.mean()), 3), "outros_dp": round(float(v.std(ddof=1)), 3),
                            "outros_max": round(float(v.max()), 3), "dia_26": x,
                            "z_26": round(float((x - v.mean()) / v.std(ddof=1)), 1) if x is not None else None,
                            "posicao_26_entre_%d" % (len(v) + 1): int((v >= x).sum()) + 1 if x is not None else None}
        tv = np.array([out["dias"][d][n]["T13_media"] for d in outros])
        tx = out["dias"].get("20260826", {}).get(n, {}).get("T13_media")
        out["resumo"][n].update({"T13_outros_media": round(float(tv.mean()), 1), "T13_outros_max": round(float(tv.max()), 1),
                                 "T13_26": tx, "T13_posicao_26_do_mais_quente": int((tv >= tx).sum()) + 1 if tx is not None else None})
    json.dump(out, open(os.path.join(SAIDA, "rosenfeld_encosta_alta_dias.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(out["resumo"], indent=1))
    tit = {"mancha": "encostas altas do Langtang Lirung (>5 km)", "neve_25": "neve antiga do macico (>6 km)",
           "bacia": "bacia do ponto do drone"}
    dias = list(out["dias"])
    fig, axs = plt.subplots(2, 3, figsize=(14, 6.4), sharex=True)
    for j, n in enumerate(REG):
        for i, (var, lab) in enumerate((("r39", "r39 media 01:00-02:30"), ("T13", "Tb 10,4 um media (K)"))):
            ax = axs[i, j]
            for k, d in enumerate(dias):
                e = out["dias"][d]
                cor = "#cf222e" if d == "20260826" else ("#8c959f" if e["frac_caixa_tb_lt_250_max"] < 0.05 else "#1f5fa8")
                if var == "r39":
                    ax.plot([k, k], [e[n]["r39_min"], e[n]["r39_max"]], color=cor, lw=1)
                    ax.plot(k, e[n]["r39_media"], "o", color=cor, ms=6)
                else:
                    ax.plot(k, e[n]["T13_media"], "o", color=cor, ms=6)
            ax.set_ylabel(lab, fontsize=8)
            if i == 0:
                ax.set_title(tit[n], fontsize=9)
        axs[1, j].set_xticks(range(len(dias))); axs[1, j].set_xticklabels([d[6:] + "/08" for d in dias], fontsize=7, rotation=45)
    fig.suptitle("Parte alta do macico, mesmos pixels e horarios (01:00-02:30 UTC) em cada manha. Vermelho: 26/08; cinza: manha sem "
                 "nuvem fria na caixa; azul: com nuvem fria (Tb < 250 K em mais de 5 % da caixa). Barra: min-max dos quadros.", fontsize=8.5)
    fig.savefig(os.path.join(SAIDA, "rosenfeld_encosta_alta_dias.png"), dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    main()
