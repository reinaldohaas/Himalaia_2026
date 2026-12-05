# -*- coding: utf-8 -*-
"""
Diagramas T-re de Rosenfeld & Lensky (1998) com o Himawari-9 sobre A e C, manha de 26/08/2026.

A tecnica: em cada nuvem, a temperatura do topo (B13, 10,4 um) diz a que altura/temperatura o topo chegou, e a
refletancia em 3,9 um (r39) diz o tamanho das particulas no topo. Gotas pequenas refletem muito em 3,9 um, gelo
quase nada. Juntando os topos de uma regiao, de varios tamanhos, monta-se o perfil "como o tamanho de particula muda
com a temperatura", que mostra:
  * agua super-resfriada: topos abaixo de 0 C (273 K) ainda com r39 de gota;
  * temperatura de glaciacao Tg: onde a r39 cai para nivel de gelo.
Aqui o eixo de tamanho fica em r39, que decresce com o raio efetivo (re). Faixas aproximadas para a geometria da
manha (zenite solar 40-70 graus, visada do Himawari ~58 graus), so para orientar a leitura:
  r39 >= 0,10  gotas (re < ~15 um);  0,05-0,10  gotas grandes, mistura ou chuva no topo (re ~15-30 um);
  r39 <  0,05  gelo (re > ~30 um).
A conversao exata para re exige tabela de transferencia radiativa por geometria; nao foi feita.

Limites:
  * so de dia: o Sol nasce no macico por volta de 00:00 UTC. A bigorna da noite (20:00-00:30 UTC) fica fora.
  * nuvem semitransparente: o chao quente soma radiacao em 3,9 um e a r39 sobe sem haver agua. Por isso os
    diagramas usam so pixels opacos (refletancia visivel B03 >= 0,45), alem do diagrama de todos os pixels de nuvem.
  * neve e gelo no chao tem r39 baixa como nuvem de gelo. Nuvem = Tb ao menos 8 K abaixo da Tb maxima do mesmo pixel
    na manha (o chao, nos momentos limpos).
Recorte em lat/lon aparente do Himawari (as bandas tem a mesma visada; nao ha paralaxe entre elas). Regioes: raio de
30 km em torno da posicao aparente de um topo a 8 km sobre A e sobre C.
Uso: python rosenfeld_t_re.py <saida_dir> [AAAAMMDD]   (padrao 20260826; 20260825 = controle, manha anterior)
"""
import json
import os
import sys
from datetime import datetime

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ahi_hsd as hsd  # noqa: E402
import nuvem_antes_c_multibanda as nm  # noqa: E402

PONTOS = {"A": (28.292, 85.527), "C": (28.328, 85.480)}
H_TOPO = 8.0
BOX = (27.5, 29.3, 84.3, 86.5)
DG = 0.02
QUADROS = ["0020", "0030", "0040", "0050", "0100", "0110", "0120", "0130", "0140", "0150", "0200", "0210", "0220", "0230",
           "0250", "0300", "0310", "0320", "0330", "0500", "0510", "0520", "0530", "0540", "0550", "0600"]
TB_BINS = np.arange(205, 291, 3.0)
SZA_MAX = 72.0
DIRS = dict(nm.DIRS)
DIRS["B07"] = ["himawari_10min", "himawari_fase"]


DIA = "20260826"


def arquivo(banda, hm):
    import glob
    for d in DIRS[banda]:
        f = glob.glob(os.path.join(nm.RAW, d, "HS_H09_%s_%s_%s_FLDK_R*_S0310.DAT.bz2" % (DIA, hm, banda)))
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
    """agua super-resfriada mais fria (r39 mediana >= 0,10 abaixo de 273 K) e temperatura de glaciacao (primeira
    faixa, de quente para frio, com mediana < 0,05)"""
    sr = [p["T"] for p in pf if p["T"] < 273 and p["r39_med"] >= 0.10]
    gl = [p["T"] for p in sorted(pf, key=lambda p: -p["T"]) if p["r39_med"] < 0.05]
    return {"agua_super_resfriada_ate_K": min(sr) if sr else None, "glaciacao_Tg_K": gl[0] if gl else None,
            "topo_mais_frio_K": min(p["T"] for p in pf) if pf else None}


def main():
    global DIA
    saida = sys.argv[1]
    if len(sys.argv) > 2:
        DIA = sys.argv[2]                       # controle: mesma regiao, outro dia (ex.: 20260825)
    os.makedirs(saida, exist_ok=True)
    la = np.arange(BOX[1], BOX[0] - 1e-9, -DG); lo = np.arange(BOX[2], BOX[3] + 1e-9, DG)
    LO, LA = np.meshgrid(lo, la)
    ap = {k: nm.aparente(v[0], v[1], H_TOPO) for k, v in PONTOS.items()}
    D = {}
    for hm in QUADROS:
        t = datetime(int(DIA[:4]), int(DIA[4:6]), int(DIA[6:]), int(hm[:2]), int(hm[2:]))
        f7, f13 = arquivo("B07", hm), arquivo("B13", hm)
        if not (f7 and f13):
            continue
        d = {"B13": nm.recorte(f13, LA, LO, t)}
        d["R39"] = nm.r39(f7, d["B13"], LA, LO, t)
        f3 = arquivo("B03", hm)
        d["B03"] = nm.recorte(f3, LA, LO, t) if f3 else None
        d["SZA"] = nm.zenite_solar(LA, LO, t)
        D[hm] = d
    tmax = np.nanmax(np.array([d["B13"] for d in D.values()]), axis=0)
    res = {"pontos_aparentes_topo_8km": {k: [round(float(x), 4) for x in v] for k, v in ap.items()}, "quadros": {}}
    for hm, d in D.items():
        nuvem = (d["B13"] < tmax - 8) & (d["SZA"] < SZA_MAX) & np.isfinite(d["R39"])
        opaca = nuvem & (d["B03"] >= 0.45) if d["B03"] is not None else None
        t = datetime(int(DIA[:4]), int(DIA[4:6]), int(DIA[6:]), int(hm[:2]), int(hm[2:]))
        q = {"sza_em_A": round(float(nm.zenite_solar(PONTOS["A"][0], PONTOS["A"][1], t)), 1)}
        for nome, (a, b) in ap.items():
            reg = km(a, b, LA, LO) < 30
            e = {"pixels_nuvem": int((nuvem & reg).sum()), "todos": perfil(d["B13"], d["R39"], nuvem & reg)}
            e["leitura_todos"] = leitura(e["todos"])
            if opaca is not None:
                e["pixels_opacos"] = int((opaca & reg).sum())
                e["opacos"] = perfil(d["B13"], d["R39"], opaca & reg)
                e["leitura_opacos"] = leitura(e["opacos"])
            q[nome] = e
        res["quadros"][hm] = q
        la_ = q["A"]
        print(hm, "SZA", q["sza_em_A"], "| A nuvem", la_["pixels_nuvem"], la_["leitura_todos"],
              "| opacos", la_.get("pixels_opacos"), la_.get("leitura_opacos"),
              "| C", q["C"]["pixels_nuvem"], q["C"]["leitura_todos"], q["C"].get("pixels_opacos"), q["C"].get("leitura_opacos"), flush=True)
    json.dump(res, open(os.path.join(saida, "rosenfeld_t_re_%s.json" % DIA), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    figura(res, saida)


def figura(res, saida):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    grupos = [("manha antes de A: 01:20-02:30", [h for h in res["quadros"] if "0120" <= h <= "0230"]),
              ("depois de A: 02:50-03:30", [h for h in res["quadros"] if "0250" <= h <= "0330"]),
              ("antes de C: 05:00-05:50", [h for h in res["quadros"] if "0500" <= h <= "0550"]),
              ("hora de C: 06:00", [h for h in res["quadros"] if h == "0600"])]
    fig, axs = plt.subplots(2, 4, figsize=(15, 8), sharey=True)
    for j, nome in enumerate(("A", "C")):
        for i, (tit, hs) in enumerate(grupos):
            ax = axs[j, i]
            ax.axvspan(0, 0.05, color="#dbe9f6", lw=0); ax.axvspan(0.10, 0.4, color="#fde8d4", lw=0)
            ax.axhline(273.15, color="#6e7781", lw=0.8, ls="--"); ax.axhline(235.15, color="#6e7781", lw=0.8, ls=":")
            cores = plt.cm.Greys(np.linspace(0.4, 0.95, max(len(hs), 1)))
            for c, h in zip(cores, hs):
                e = res["quadros"][h][nome]
                pf = e.get("opacos") or []
                if pf:
                    ax.plot([p["r39_med"] for p in pf], [p["T"] for p in pf], "-o", color=c, ms=3, lw=1.2, label=h[:2] + ":" + h[2:])
                pt = e.get("todos") or []
                if pt:
                    ax.plot([p["r39_med"] for p in pt], [p["T"] for p in pt], ":", color=c, lw=0.8)
            ax.set_xlim(0, 0.35); ax.set_ylim(290, 205)
            ax.set_title("%s (30 km) - %s" % (nome, tit), fontsize=9)
            if i == 0:
                ax.set_ylabel("Tb 10,4 um do topo (K)")
            if j == 1:
                ax.set_xlabel("r39 (refletancia 3,9 um)")
            if hs:
                ax.legend(fontsize=6, frameon=False, loc="lower right")
            ax.text(0.025, 207, "gelo", ha="center", fontsize=7, color="#1f5fa8")
            ax.text(0.2, 207, "gotas", ha="center", fontsize=7, color="#bc4c00")
            ax.text(0.34, 272, "0 C", ha="right", va="bottom", fontsize=7, color="#6e7781")
            ax.text(0.34, 234, "-38 C", ha="right", va="bottom", fontsize=7, color="#6e7781")
    fig.suptitle("Diagramas T-re (Rosenfeld & Lensky 1998) com o Himawari-9, %s/%s/%s." % (DIA[6:], DIA[4:6], DIA[:4]) + " Linha cheia: so nuvem opaca "
                 "(B03 >= 0,45); pontilhada: toda nuvem. Mediana da r39 por faixa de 3 K.", fontsize=10)
    fig.savefig(os.path.join(saida, "rosenfeld_t_re_%s.png" % DIA), dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    main()
