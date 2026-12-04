# -*- coding: utf-8 -*-
"""
FY-2H (79 E, visada quase de cima) sobre os eventos A (ruptura 02:52:16 UTC) e C, comparado com o Himawari-9.

Pergunta: havia nuvem convectiva sobre A entre 02:32:33 (Himawari: ceu limpo) e 02:52:34 (Himawari: ceu limpo,
18 s depois da ruptura)? O Himawari nao tem imagem das 02:40; o FY-2H das 02:30 varre a linha de A alguns
minutos depois das 02:30 e preenche o buraco.

Para cada arquivo: hora de varredura no ponto, Tb 10,8 um no ponto, diferenca 10,8-12 um (cirro fino > 0),
pixel frio (< 250 K) mais proximo antes e depois da correcao de paralaxe (altura do topo pela mesma relacao
h(Tb) do gerar_produtos_paralaxe, satelite na posicao real tirada do zenite do arquivo) e objetos frios a menos
de 80 km. Navegacao: grade nominal; o residual contra o Himawari nao ficou determinado (correlacoes de
superficie 0,16-0,48; +1,5 linha na maioria dos testes, coluna entre 0 e +4), entao as distancias valem
com incerteza de ~+-20 km.

Saida: data/processed/fy2h_a_c/fy2h_a_c.json e fy2h_a_c.png
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import fy2h_nom as fy  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
DADOS = r"C:\Users\haas\github\Himalaia_2026\data\raw\fy2h"
CACHE = os.path.join(RAIZ, "data", "processed", "trajetoria_eventos", "grades_10min_1700_0610.npz")
SAIDA = os.path.join(RAIZ, "data", "processed", "fy2h_a_c")

EVENTOS = {"A": {"lat": 28.292, "lon": 85.527, "quadros": ["20260826_0130", "20260826_0200", "20260826_0230", "20260826_0300", "20260826_0330"]},
           "C": {"lat": 28.328, "lon": 85.480, "quadros": ["20260826_0500", "20260826_0530", "20260826_0600"]}}
BOX = (27.0, 29.6, 84.2, 86.9)
DG = 0.02


def h_tb(tb):
    """altura do topo (km) pela relacao do gerar_produtos_paralaxe; 0 para Tb >= 260 K (superficie/nuvem baixa)"""
    h = np.clip(16.0 - 0.143 * (tb - 195.0), 4.5, 17.0)
    return np.where(tb < 260, h, 0.0)


def km(la1, lo1, la2, lo2):
    return 6371.0 * np.hypot(np.radians(la2 - la1), np.radians(lo2 - lo1) * np.cos(np.radians(la1)))


def rumo(la1, lo1, la2, lo2):
    az = np.degrees(np.arctan2((lo2 - lo1) * np.cos(np.radians(la1)), la2 - la1)) % 360
    return ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][int(((az + 22.5) % 360) // 45)]


def analisar(arq, ev):
    d = fy.ler(arq, canais=("IR1", "IR2", "IR4"))
    slat, slon = fy.subsatelite(arq)
    la = np.arange(BOX[1], BOX[0], -DG); lo = np.arange(BOX[2], BOX[3], DG)
    LO, LA = np.meshgrid(lo, la)
    L, C = fy.ll2lc(LA, LO, d)
    ir1 = ndimage.map_coordinates(d["tb"]["IR1"], [L, C], order=1, cval=np.nan)
    ir2 = ndimage.map_coordinates(d["tb"]["IR2"], [L, C], order=1, cval=np.nan)
    if not np.isfinite(ir1).any():
        return None
    lp, cp = fy.ll2lc(ev["lat"], ev["lon"], d)
    t_ponto = fy.hora_pixel(d, lp, cp)
    tb_p = float(fy.amostrar(d["tb"]["IR1"], lp, cp))
    btd_p = tb_p - float(fy.amostrar(d["tb"]["IR2"], lp, cp))
    ir4_p = float(fy.amostrar(d["tb"]["IR4"], lp, cp))
    # posicoes verdadeiras dos topos
    LAv, LOv = fy.paralaxe(LA, LO, h_tb(np.nan_to_num(ir1, nan=300.0)), slat, slon)
    dap = km(ev["lat"], ev["lon"], LA, LO)
    dv = km(ev["lat"], ev["lon"], LAv, LOv)
    frio = ir1 < 250
    r = {"arquivo": os.path.basename(arq), "inicio": str(d["inicio"]), "fim": str(d["fim"]),
         "satelite_lat_lon": [round(slat, 3), round(slon, 3)],
         "varredura_no_ponto": t_ponto.strftime("%H:%M:%S") if t_ponto else None,
         "tb_10_8_no_ponto_K": round(tb_p, 1), "btd_10_8_menos_12_K": round(btd_p, 1), "tb_3_75_no_ponto_K": round(ir4_p, 1),
         "tb_min_raio_10km_aparente_K": round(float(np.nanmin(np.where(dap < 10, ir1, np.nan))), 1),
         "tb_min_raio_25km_verdadeiro_K": round(float(np.nanmin(np.where(dv < 25, ir1, np.nan))), 1),
         "frio_mais_proximo_km_aparente": round(float(dap[frio].min()), 1) if frio.any() else None,
         "frio_mais_proximo_km_verdadeiro": round(float(dv[frio].min()), 1) if frio.any() else None}
    lb, n = ndimage.label(frio)
    obj = []
    for i in range(1, n + 1):
        m = lb == i
        if m.sum() < 5 or dv[m].min() > 80:
            continue
        k = np.argmin(np.where(m, ir1, 999))
        cla, clo = LAv[m].mean(), LOv[m].mean()
        obj.append({"dist_min_km_verdadeira": round(float(dv[m].min()), 1), "centro_verdadeiro": [round(float(cla), 3), round(float(clo), 3)],
                    "rumo_do_centro": rumo(ev["lat"], ev["lon"], cla, clo), "dist_centro_km": round(float(km(ev["lat"], ev["lon"], cla, clo)), 1),
                    "area_km2": int(m.sum() * (DG * 111) ** 2 * np.cos(np.radians(28.3))), "tb_min_K": round(float(ir1.flat[k]), 1)})
    r["objetos_frios_80km"] = sorted(obj, key=lambda o: o["dist_min_km_verdadeira"])
    return r, (LA, LO, ir1)


def himawari(z, ts, alvo, ev):
    """quadro do cache Himawari (paralaxe ja corrigida, 0,04 grau) mais proximo do instante alvo (HHMM)"""
    G, la, lo = z["G"], z["la"], z["lo"]
    LO, LA = np.meshgrid(lo, la)
    k = ts.index(alvo) if alvo in ts else None
    if k is None:
        return None
    g = G[k]
    d = km(ev["lat"], ev["lon"], LA, LO)
    frio = g < 250
    return {"quadro": alvo, "tb_no_ponto_K": round(float(g.flat[np.argmin(d)]), 1),
            "tb_min_raio_25km_K": round(float(np.nanmin(np.where(d < 25, g, np.nan))), 1),
            "frio_mais_proximo_km": round(float(d[frio].min()), 1) if frio.any() else None}, (LA, LO, g)


def main():
    os.makedirs(SAIDA, exist_ok=True)
    z = np.load(CACHE)
    ts = [str(t) for t in z["t"]]
    out, paineis = {}, []
    for nome, ev in EVENTOS.items():
        out[nome] = []
        for q in ev["quadros"]:
            arq = os.path.join(DADOS, "FY2H_FDI_ALL_NOM_%s.hdf" % q)
            if not os.path.exists(arq):
                out[nome].append({"arquivo": os.path.basename(arq), "status": "nao baixado"}); continue
            res = analisar(arq, ev)
            if res is None:
                out[nome].append({"arquivo": os.path.basename(arq), "status": "sem dado na regiao"}); continue
            r, campo = res
            # Himawari: quadros de 10 min que cercam a hora de varredura do FY-2H no ponto
            hh = []
            if r["varredura_no_ponto"]:
                hms = r["varredura_no_ponto"]; base = q[:8]
                mi = int(hms[:2]) * 60 + int(hms[3:5])
                for m0 in ((mi // 10) * 10, (mi // 10) * 10 + 10):
                    alvo = "%s%02d%02d" % (base, m0 // 60, m0 % 60)
                    x = himawari(z, ts, alvo, ev)
                    if x:
                        hh.append(x[0])
                        if m0 == (mi // 10) * 10:
                            hcampo = x[1]
            r["himawari_quadros_vizinhos"] = hh
            out[nome].append(r)
            paineis.append((nome, q, r, campo, hcampo if hh else None))
            print(nome, q, json.dumps({k: r[k] for k in ("varredura_no_ponto", "tb_10_8_no_ponto_K", "btd_10_8_menos_12_K",
                                                          "tb_min_raio_25km_verdadeiro_K", "frio_mais_proximo_km_aparente",
                                                          "frio_mais_proximo_km_verdadeiro")}, ensure_ascii=False))
            for o in r["objetos_frios_80km"][:4]:
                print("    objeto frio:", o)
            for x in hh:
                print("    Himawari", x)
    json.dump(out, open(os.path.join(SAIDA, "fy2h_a_c.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    figura(paineis)


def figura(paineis):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(paineis)
    fig, ax = plt.subplots(n, 2, figsize=(9.5, 3.9 * n), squeeze=False)
    for i, (nome, q, r, (LA, LO, ir1), hc) in enumerate(paineis):
        ext = [LO.min(), LO.max(), LA.min(), LA.max()]
        a = ax[i, 0]
        im = a.imshow(ir1, extent=ext, cmap="gray_r", vmin=200, vmax=300, aspect="auto")
        a.contour(LO, LA, ir1, [250], colors="deepskyblue", linewidths=0.8)
        a.set_title("FY-2H 10,8 um %s (aparente)\nvarredura em %s: %s UTC" % (q[9:], nome, r["varredura_no_ponto"]), fontsize=8)
        b = ax[i, 1]
        if hc is not None:
            HLA, HLO, g = hc
            m = (HLA >= LA.min()) & (HLA <= LA.max())
            mm = (HLO[0] >= LO.min()) & (HLO[0] <= LO.max())
            sub = g[m.any(1)][:, mm]
            b.imshow(sub, extent=ext, cmap="gray_r", vmin=200, vmax=300, aspect="auto")
            b.contour(HLO[m.any(1)][:, mm], HLA[m.any(1)][:, mm], sub, [250], colors="deepskyblue", linewidths=0.8)
            b.set_title("Himawari-9 B13 %s (paralaxe corrigida)" % r["himawari_quadros_vizinhos"][0]["quadro"][8:], fontsize=8)
        for x in (a, b):
            for p, (la_, lo_) in (("A", (28.292, 85.527)), ("C", (28.328, 85.48))):
                x.plot(lo_, la_, "r+" if p == nome else "y+", ms=9, mew=1.5)
            x.tick_params(labelsize=7)
    fig.colorbar(im, ax=ax, shrink=0.3, label="Tb (K); contorno azul = 250 K")
    fig.savefig(os.path.join(SAIDA, "fy2h_a_c.png"), dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    main()
