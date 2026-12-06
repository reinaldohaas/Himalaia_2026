# -*- coding: utf-8 -*-
"""
O MODIS de 1 km (22:34:17) como juiz do FY-4B GHI: com o desvio de 05/12 (-0,25; +6), o GHI via a fonte ~25 K mais
quente que Himawari, GK-2A e FY-2H desde 21:57; o MODIS mostrou que era erro de navegacao. Busca o deslocamento (linhas, colunas do GHI) que melhor encaixa o campo de 11 um do GHI no do MODIS
degradado a 2 km, sobre a caixa do colapso_fy_him, e mede GHI - MODIS na fonte e no anel com a navegacao nominal,
com o desvio de 05/12, com o atual (GHI_DESVIO) e com o melhor. Controle: Himawari B13 22:32:33 contra o mesmo MODIS.
Precisa de data/processed/modis_2230/modis_2230_campos.npz (modis_2230_colapso.py).
"""
import glob
import json
import os
import sys
from datetime import datetime

import numpy as np
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "fengyun"))
import colapso_fy_him as C  # noqa: E402
est = C.est
SAIDA = os.path.join(C.RAIZ, "data", "processed", "modis_2230")


def main():
    z = np.load(os.path.join(SAIDA, "modis_2230_campos.npz"))
    LA, LO, Zdem = z["LA"], z["LO"], z["Zdem"]
    t = datetime.strptime(str(z["t_fonte"])[:19], "%Y-%m-%d %H:%M:%S")
    mod2 = ndimage.gaussian_filter(np.nan_to_num(z["tb31"], nan=np.nanmean(z["tb31"])), 1.0)   # ~2 km de resposta
    d = est.km(C.CENTRO[0], C.CENTRO[1], LA, LO)
    m_fonte, m_ent = d <= 5, (d >= 15) & (d <= 40)
    era = est.perfil_era5()
    pf = era[min(era, key=lambda k: abs((datetime.strptime(k, "%Y-%m-%dT%H:%M") - t).total_seconds()))]

    def comparar(campo):
        v = np.isfinite(campo)
        dif = campo - mod2
        return {"correlacao": round(float(np.corrcoef(campo[v], mod2[v])[0, 1]), 3),
                "rms_K": round(float(np.sqrt(np.nanmean((dif - np.nanmean(dif)) ** 2))), 2),
                "vies_caixa_K": round(float(np.nanmean(dif)), 2),
                "menos_modis_fonte_K": round(float(np.nanmean(dif[m_fonte])), 2),
                "menos_modis_anel_K": round(float(np.nanmean(dif[m_ent])), 2),
                "tb_fonte": round(float(np.nanmean(campo[m_fonte])), 2)}

    out = {"modis": {"hora": str(z["t_fonte"])[:19], "tb_fonte_2km": round(float(np.nanmean(mod2[m_fonte])), 2),
                     "tb_anel_2km": round(float(np.nanmean(mod2[m_ent])), 2)}}
    him = C.Him(datetime(2026, 8, 25, 22, 30))
    _, tbh = C.altura_iterada(lambda h: him.amostra(LA, LO, h, "B13"), Zdem, pf)
    out["himawari_" + him.t.strftime("%H:%M:%S")] = comparar(tbh)
    for f in sorted(glob.glob(os.path.join(C.GHI_DIR, "*_FDI-_*_20260825223[3-5]00_*.HDF"))):  # 22:33-22:35
        g0 = C.GHI(f, (0.0, 0.0))
        nome = "ghi_" + g0.t.strftime("%H:%M:%S")
        res = {}
        grade = []
        for dl in np.arange(-4, 4.01, 1.0):
            for dc in np.arange(-4, 14.01, 1.0):
                g = C.GHI(f, (dl, dc))
                _, tbg = C.altura_iterada(lambda h: g.amostra(LA, LO, h), Zdem, pf)
                c = comparar(tbg)
                grade.append((c["correlacao"], dl, dc, c))
        grade.sort(key=lambda x: -x[0])
        melhor = grade[0]
        res["melhor_desvio_linhas_colunas"] = [melhor[1], melhor[2]]
        res["melhor"] = melhor[3]
        for rot, dv in (("nominal", (0.0, 0.0)), ("desvio_05dez_contra_himawari", (-0.25, 6.0)), ("desvio_atual", C.GHI_DESVIO)):
            g = C.GHI(f, dv)
            _, tbg = C.altura_iterada(lambda h: g.amostra(LA, LO, h), Zdem, pf)
            res[rot] = comparar(tbg)
        res["top5"] = [[x[1], x[2], x[0]] for x in grade[:5]]
        out[nome] = res
        print(nome, json.dumps(res, ensure_ascii=False), flush=True)
    json.dump(out, open(os.path.join(SAIDA, "modis_ghi_deslocamento.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
