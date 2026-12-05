# -*- coding: utf-8 -*-
"""
Comparacao T-re (Rosenfeld & Lensky 1998) entre 24/08, 25/08 e a manha de 26/08/2026 ate a ruptura (02:52 UTC),
com foco na parte alta do macico (anfiteatro do Langtang Lirung, acima da cicatriz de A).

O que muda em relacao ao rosenfeld_t_re.py (que olhava 30 km em torno de A e C, so em 26/08 e 25/08 de manha):
  * mesmas horas do dia nos tres dias (a r39 depende da geometria Sol-nuvem-satelite: so se comparam horarios iguais);
  * mascara de nuvem igual para todos os dias: Tb ao menos 8 K abaixo da referencia de ceu limpo do pixel NAQUELE
    horario, tomada como a maior Tb dos tres dias no mesmo horario e nos vizinhos de +-20 min. Assim o aquecimento
    do chao ao longo do dia nao vira "nuvem", e neve no chao (fria, mas igual nos tres dias) fica de fora;
  * nuvem opaca por janela dividida: Tb(10,4) - Tb(12,4) < 2,5 K (B13 - B15). Calibrado no 26/08 01:30-02:30 contra o visivel:
    nuvem fria (Tb < 260 K) com B03 >= 0,45 tem diferenca mediana de 1,9-2,1 K (p10 0,9-1,0); nuvem fria escura
    (B03 < 0,30, fina) tem 4,9-5,5 K (p10 3,0-3,1). O visivel B03 (0,5 km, ~34 MB por
    imagem) so existia nas manhas; o criterio infravermelho vale o dia todo e e o mesmo nos tres dias. No 26/08, onde
    ha B03, a concordancia com B03 >= 0,45 e informada no JSON;
  * duas regioes, ambas em torno da posicao APARENTE de um topo a 8 km (paralaxe do Himawari, ~18 km a WNW):
      alto   - 12 km em torno do anfiteatro (28,271 N 85,515 E; sobe a ~7,2 km), acima da cicatriz de A
      macico - 30 km em torno de A (28,292 N 85,527 E), como no rosenfeld_t_re.py
    Um topo a 5 ou 12 km cai ~7 km para um lado ou outro do circulo "alto": a regiao alta e aproximada.
  * metrica resumo por janela: fracao de pixels de nuvem opaca com r39 >= 0,10 (gotas) em duas faixas de Tb:
    253-268 K (-20 a -5 C) e 233-253 K (-40 a -20 C). E o "quanto do topo frio ainda e agua".

Sol baixo: de 00:40 a 01:10 UTC o zenite solar em A e de 80 a 74 graus; a r39 fica ruidosa. Esses quadros entram
marcados ("sol_baixo") e so existem para 26/08 (e 25/08 a partir de 00:40 se houver B15).

Uso: python rosenfeld_comparacao.py <saida_dir>
Saidas: rosenfeld_comparacao.json, rosenfeld_comparacao.png
"""
import glob
import json
import os
import sys
from datetime import datetime

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nuvem_antes_c_multibanda as nm  # noqa: E402

DIAS = ["20260824", "20260825", "20260826"]
DIRS = ["himawari_10min", "himawari_fase", "himawari_b13", "himawari_rosenfeld"]
REGIOES = {"alto": ((28.271, 85.515), 12.0), "macico": ((28.292, 85.527), 30.0)}
H_TOPO = 8.0
BOX = (27.5, 29.3, 84.3, 86.5)
DG = 0.02
TB_BINS = np.arange(205, 291, 3.0)
FIM_26 = "0230"                      # ultimo quadro de 26/08 com a linha de A varrida antes de 02:52:16
JANELAS = [("manha 00:40-02:40", "0040", "0240"), ("fim de manha 03:00-05:40", "0300", "0540"),
           ("meio-dia 06:00-08:40", "0600", "0840"), ("tarde 09:00-11:40", "0900", "1140")]
BTD_OPACO = 2.5
DELTA_NUVEM = 8.0
SZA_MAX = 80.0
GRADE = {"%02d%02d" % (h, m) for h in range(0, 12) for m in (0, 20, 40)} | {"0230"}   # horarios comuns aos tres dias
FAIXAS = {"m20_m5C": (253.15, 268.15), "m40_m20C": (233.15, 253.15)}


def arquivo(dia, hm, banda):
    for d in DIRS:
        f = glob.glob(os.path.join(nm.RAW, d, "HS_H09_%s_%s_%s_FLDK_R20_S0310.DAT.bz2" % (dia, hm, banda)))
        if f:
            return f[0]
    return None


def km(la1, lo1, la2, lo2):
    return 6371.0 * np.hypot(np.radians(la2 - la1), np.radians(lo2 - lo1) * np.cos(np.radians(la1)))


def perfil(T, r, m):
    out = []
    for a, b in zip(TB_BINS[:-1], TB_BINS[1:]):
        k = m & (T >= a) & (T < b) & np.isfinite(r)
        if k.sum() >= 5:
            q = np.percentile(r[k], [25, 50, 75])
            out.append({"T": round(float((a + b) / 2), 1), "n": int(k.sum()), "r39_p25": round(float(q[0]), 3),
                        "r39_med": round(float(q[1]), 3), "r39_p75": round(float(q[2]), 3)})
    return out


def leitura(pf):
    sr = [p["T"] for p in pf if p["T"] < 273 and p["r39_med"] >= 0.10]
    gl = [p["T"] for p in sorted(pf, key=lambda p: -p["T"]) if p["r39_med"] < 0.05]
    return {"agua_super_resfriada_ate_K": min(sr) if sr else None, "glaciacao_Tg_K": gl[0] if gl else None,
            "topo_mais_frio_K": min(p["T"] for p in pf) if pf else None}


def fracoes(T, r, m):
    out = {}
    for nome, (a, b) in FAIXAS.items():
        k = m & (T >= a) & (T < b) & np.isfinite(r)
        n = int(k.sum())
        out[nome] = {"n": n, "frac_gotas": round(float((r[k] >= 0.10).mean()), 3) if n >= 5 else None,
                     "frac_gelo": round(float((r[k] < 0.05).mean()), 3) if n >= 5 else None}
    return out


def hm_mais(hm, minutos):
    t = int(hm[:2]) * 60 + int(hm[2:]) + minutos
    return "%02d%02d" % (t // 60, t % 60)


def main():
    saida = sys.argv[1]
    os.makedirs(saida, exist_ok=True)
    la = np.arange(BOX[1], BOX[0] - 1e-9, -DG); lo = np.arange(BOX[2], BOX[3] + 1e-9, DG)
    LO, LA = np.meshgrid(lo, la)
    reg = {}
    for nome, ((a, b), raio) in REGIOES.items():
        ap = nm.aparente(a, b, H_TOPO)
        reg[nome] = {"mascara": km(ap[0], ap[1], LA, LO) < raio, "centro_aparente": [round(float(x), 4) for x in ap]}
    horas = ["%02d%02d" % (h, m) for h in range(0, 12) for m in range(0, 60, 10)]
    D = {}
    for dia in DIAS:
        for hm in horas:
            if dia == "20260826" and hm > FIM_26:
                continue
            f7, f13, f15 = (arquivo(dia, hm, b) for b in ("B07", "B13", "B15"))
            if not (f7 and f13 and f15):
                continue
            t = datetime(int(dia[:4]), int(dia[4:6]), int(dia[6:]), int(hm[:2]), int(hm[2:]))
            sza = nm.zenite_solar(LA, LO, t)
            if np.nanmedian(sza) > SZA_MAX + 3:
                continue
            d = {"B13": nm.recorte(f13, LA, LO, t), "B15": nm.recorte(f15, LA, LO, t), "SZA": sza}
            d["R39"] = nm.r39(f7, d["B13"], LA, LO, t)
            f3 = None
            for dd in ("himawari_b03",):
                g = glob.glob(os.path.join(nm.RAW, dd, "HS_H09_%s_%s_B03_FLDK_R05_S0310.DAT.bz2" % (dia, hm)))
                f3 = g[0] if g else None
            d["B03"] = nm.recorte(f3, LA, LO, t) if (f3 and dia == "20260826") else None
            D[(dia, hm)] = d
            print("lido", dia, hm, flush=True)
    # referencia de ceu limpo por horario: maior Tb nos tres dias, no horario e nos vizinhos de +-20 min
    ref = {}
    for hm in sorted({k[1] for k in D}):
        viz = [D[(dia, h)]["B13"] for dia in DIAS for h in (hm_mais(hm, -20), hm_mais(hm, -10), hm, hm_mais(hm, 10), hm_mais(hm, 20))
               if (dia, h) in D]
        ref[hm] = np.nanmax(np.array(viz), axis=0)
    res = {"regioes": {k: {"centro_aparente_topo_8km": v["centro_aparente"], "raio_km": REGIOES[k][1]} for k, v in reg.items()},
           "criterios": {"nuvem": "Tb13 < ref(horario) - %.0f K" % DELTA_NUVEM, "opaca": "Tb13 - Tb15 < %.1f K" % BTD_OPACO,
                         "sza_max": SZA_MAX}, "quadros": {}, "janelas": {}}
    mask = {}
    for (dia, hm), d in D.items():
        nuvem = (d["B13"] < ref[hm] - DELTA_NUVEM) & (d["SZA"] < SZA_MAX) & np.isfinite(d["R39"])
        opaca = nuvem & ((d["B13"] - d["B15"]) < BTD_OPACO)
        mask[(dia, hm)] = (nuvem, opaca)
        t = datetime(int(dia[:4]), int(dia[4:6]), int(dia[6:]), int(hm[:2]), int(hm[2:]))
        sza_a = float(nm.zenite_solar(28.292, 85.527, t))
        q = {"sza_em_A": round(sza_a, 1), "sol_baixo": sza_a > 72}
        for nome, r in reg.items():
            m = r["mascara"]
            e = {"pixels_nuvem": int((nuvem & m).sum()), "pixels_opacos": int((opaca & m).sum())}
            e["opacos"] = perfil(d["B13"], d["R39"], opaca & m); e["leitura_opacos"] = leitura(e["opacos"])
            e["todos"] = perfil(d["B13"], d["R39"], nuvem & m); e["leitura_todos"] = leitura(e["todos"])
            e["fracoes_opacos"] = fracoes(d["B13"], d["R39"], opaca & m)
            if d["B03"] is not None:
                b = nuvem & m & np.isfinite(d["B03"])
                if b.sum() >= 10:
                    e["concordancia_btd_x_b03"] = round(float(((d["B03"][b] >= 0.45) == opaca[b]).mean()), 3)
            q[nome] = e
        res["quadros"]["%s_%s" % (dia, hm)] = q
    # janelas: junta os pixels de todos os quadros da janela (mesmos horarios nos tres dias, quando existem)
    for tit, h0, h1 in JANELAS:
        for dia in DIAS:
            ks = [k for k in D if k[0] == dia and h0 <= k[1] <= h1 and k[1] in GRADE]
            if not ks:
                continue
            for nome, r in reg.items():
                T = np.concatenate([D[k]["B13"][r["mascara"]] for k in ks])
                R = np.concatenate([D[k]["R39"][r["mascara"]] for k in ks])
                O = np.concatenate([mask[k][1][r["mascara"]] for k in ks])
                N = np.concatenate([mask[k][0][r["mascara"]] for k in ks])
                e = {"quadros": sorted(k[1] for k in ks), "pixels_opacos": int(O.sum()), "pixels_nuvem": int(N.sum()),
                     "opacos": perfil(T, R, O), "todos": perfil(T, R, N), "fracoes_opacos": fracoes(T, R, O)}
                e["leitura_opacos"] = leitura(e["opacos"]); e["leitura_todos"] = leitura(e["todos"])
                res["janelas"].setdefault(tit, {}).setdefault(dia, {})[nome] = e
                fr = e["fracoes_opacos"]
                print(tit, dia, nome, "quadros", len(ks), "nuvem", e["pixels_nuvem"], "opacos", e["pixels_opacos"], e["leitura_opacos"],
                      "| -20..-5C", fr["m20_m5C"], "| -40..-20C", fr["m40_m20C"], flush=True)
    json.dump(res, open(os.path.join(saida, "rosenfeld_comparacao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    figura(res, saida)


def figura(res, saida):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cores = {"20260824": "#8c959f", "20260825": "#1f5fa8", "20260826": "#cf222e"}
    rot = {"20260824": "24/08", "20260825": "25/08", "20260826": "26/08 (ate 02:30)"}
    jan = [j[0] for j in JANELAS]
    fig, axs = plt.subplots(2, len(jan), figsize=(4.0 * len(jan), 8.2), sharey=True)
    for i, nome in enumerate(("alto", "macico")):
        for j, tit in enumerate(jan):
            ax = axs[i, j]
            ax.axvspan(0, 0.05, color="#dbe9f6", lw=0); ax.axvspan(0.10, 0.4, color="#fde8d4", lw=0)
            ax.axhline(273.15, color="#6e7781", lw=0.8, ls="--"); ax.axhline(235.15, color="#6e7781", lw=0.8, ls=":")
            for dia, e in (res["janelas"].get(tit) or {}).items():
                e = e[nome]
                pf = e["opacos"]
                if pf:
                    ax.plot([p["r39_med"] for p in pf], [p["T"] for p in pf], "-o", color=cores[dia], ms=3, lw=1.5,
                            label="%s (%d px)" % (rot[dia], e["pixels_opacos"]))
                pt = e["todos"]
                if pt:
                    ax.plot([p["r39_med"] for p in pt], [p["T"] for p in pt], ":", color=cores[dia], lw=0.9)
            ax.set_xlim(0, 0.35); ax.set_ylim(290, 205)
            raio = res["regioes"][nome]["raio_km"]
            ax.set_title("%s (%.0f km) - %s" % (nome, raio, tit), fontsize=9)
            if j == 0:
                ax.set_ylabel("Tb 10,4 um do topo (K)")
            if i == 1:
                ax.set_xlabel("r39 (refletancia 3,9 um)")
            ax.legend(fontsize=7, frameon=False, loc="lower right")
            ax.text(0.025, 207, "gelo", ha="center", fontsize=7, color="#1f5fa8")
            ax.text(0.2, 207, "gotas", ha="center", fontsize=7, color="#bc4c00")
            ax.text(0.34, 272, "0 C", ha="right", va="bottom", fontsize=7, color="#6e7781")
            ax.text(0.34, 234, "-38 C", ha="right", va="bottom", fontsize=7, color="#6e7781")
    fig.suptitle("T-re (Rosenfeld & Lensky 1998), Himawari-9, mesmos horarios em 24, 25 e 26/08/2026. Linha cheia: nuvem opaca "
                 "(Tb10,4-Tb12,4 < 2,5 K); pontilhada: toda nuvem. Mediana da r39 por faixa de 3 K; pixels juntados na janela.",
                 fontsize=9)
    fig.savefig(os.path.join(saida, "rosenfeld_comparacao.png"), dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    main()
