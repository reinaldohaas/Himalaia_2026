# -*- coding: utf-8 -*-
"""
Quanto gelo havia na nuvem do ensemble assimilado (ens_da, d02 de 3 km, 20 membros) sobre a fonte, e quanto chegou ao
chao em A0 e A, nas previsoes de 22:00-23:00, 00:00-01:30 e 00:40-03:00 UTC (25-26/08/2026).

Entrada: gelo2d_*.npz do vlab (saida/wrf_lhende/ens_da/gelo2d/ no Drive) e data/processed/colapso_fy_him/colapso_fy_him.json.
1) Membros contra satelites: OLR -> Tb de janela por Ohring et al. (1984), Tf = Tb (1,228 - 1,106e-3 Tb), OLR = sigma Tf^4.
   Observado = media de Himawari-9 e GK-2A, na fonte (5 km) e no anel (15-40 km), interpolada no horario do modelo.
   Nota do membro = raiz do erro quadratico medio de Tb na fonte e da diferenca fonte - anel (peso igual).
2) Gelo na coluna da fonte: QICE + QSNOW + QGRAUP + QHAIL.
3) Chao: incremento de RAINNC vezes a fracao congelada, estimada pelo fluxo q V no nivel mais baixo (V de chuva, neve,
   graupel e granizo = 6, 1, 4 e 10 m/s; testado tambem com neve a 0,5 e 2 m/s). Nao ha SNOWNC/GRAUPELNC nas saidas.

  python gelo_ens_da.py <pasta com os npz>
"""
import json
import os
import sys
from datetime import datetime

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, "..", "..")
OUT = os.path.join(RAIZ, "data", "processed", "gelo_ens_da")
FONTE, A0, A = (28.28, 85.52), (28.286115, 85.541880), (28.2921, 85.5271)
AREA = np.pi * 25e6     # m2, disco de 5 km
SIG = 5.670374e-8
hm = lambda s: datetime.strptime(s, "%Y-%m-%d_%H:%M").timestamp()


def km(la, lo, p):
    return np.hypot((lo - p[1]) * 111.195 * np.cos(np.radians(p[0])), (la - p[0]) * 111.195)


def tb_olr(olr):
    tf = (np.where(olr > 1, olr, np.nan) / SIG) ** 0.25
    a, b = 1.228, -1.106e-3
    return (-a + np.sqrt(a * a + 4 * b * tf)) / (2 * b)


def obs():
    im = json.load(open(os.path.join(RAIZ, "data/processed/colapso_fy_him/colapso_fy_him.json"), encoding="utf-8"))["imagens"]
    s = {}
    for sat in ("Himawari", "GK-2A"):
        L = [e for e in im if e["satelite"] == sat]
        t = [datetime.strptime(e["hora_varredura"][:19].replace("T", " "), "%Y-%m-%d %H:%M:%S").timestamp() for e in L]
        s[sat] = (t, [e["tb_fonte_media"] for e in L], [e["tb_entorno_media"] for e in L])
    return lambda t: np.mean([[np.interp(t, x, f, right=np.nan), np.interp(t, x, e, right=np.nan)] for x, f, e in s.values()], 0)


def main():
    base = sys.argv[1]; O = obs(); R = {}; P = print
    for ini in ("202608252200", "202608260000", "202608260040"):
        z = np.load(os.path.join(base, "gelo2d_%s.npz" % ini)); la, lo, hg = z["XLAT"], z["XLONG"], z["HGT"]
        d = km(la, lo, FONTE); f, anel = d <= 5, (d >= 15) & (d <= 40)
        t = np.array([hm(h) for h in z["hora"]]); H = [h[-5:] for h in z["hora"]]
        gelo = z["col_QICE"] + z["col_QSNOW"] + z["col_QGRAUP"] + z["col_QHAIL"]
        gf = gelo[..., f].mean(-1)
        tb = tb_olr(z["OLR"]); mf, ma = tb[..., f].mean(-1), tb[..., anel].mean(-1); of, oa = O(t)
        ok = np.isfinite(of) & np.isfinite(mf).all(0)
        e1 = np.sqrt(((mf - of)[:, ok] ** 2).mean(1)); e2 = np.sqrt((((mf - ma) - (of - oa))[:, ok] ** 2).mean(1))
        nota = np.sqrt((e1 ** 2 + e2 ** 2) / 2); ordem = np.argsort(nota)
        dr = np.diff(z["RAINNC"], axis=1, prepend=z["RAINNC"][:, :1])
        chao = {}
        for vs in (0.5, 1.0, 2.0):
            q = [z["sfc_Q" + n] for n in ("RAIN", "SNOW", "GRAUP", "HAIL")]; v = (6.0, vs, 4.0, 10.0)
            ice = sum(a * b for a, b in zip(q[1:], v[1:])); tot = ice + q[0] * v[0]
            fr = np.where(tot > 1e-9, ice / np.maximum(tot, 1e-12), z["sfc_T_C"] < 0)
            fr[:, 1:] = (fr[:, 1:] + fr[:, :-1]) / 2
            chao[vs] = np.cumsum(dr * fr, 1)
        P("\n==", ini, "pontos na fonte", int(f.sum()), "relevo do modelo na fonte %.0f-%.0f m" % (hg[f].min(), hg[f].max()))
        P("hora  ", *["%6s" % h for h in H]); P("Tb obs", *["%6.1f" % x for x in of]); P("Tb ens", *["%6.1f" % x for x in mf.mean(0)])
        P("o f-a ", *["%6.1f" % x for x in of - oa]); P("m f-a ", *["%6.1f" % x for x in (mf - ma).mean(0)])
        P("gelo ens", *["%5.2f" % x for x in gf.mean(0)]); P("gelo top5", *["%5.2f" % x for x in gf[ordem[:5]].mean(0)])
        r = dict(hora=H, tb_obs_fonte=of.round(1).tolist(), tb_obs_anel=oa.round(1).tolist(), membros={})
        pts = {}
        for n, p in (("A0", A0), ("A", A)):
            j, i = np.unravel_index(np.argmin(km(la, lo, p)), la.shape); pts[n] = (j, i)
            P(n, "celula %d,%d a %.1f km, relevo do modelo %.0f m; T nivel baixo media %.1f C (%.1f a %.1f); Z0C %.0f m" % (
                j, i, km(la, lo, p)[j, i], hg[j, i], z["sfc_T_C"][:, :, j, i].mean(), z["sfc_T_C"][:, :, j, i].min(), z["sfc_T_C"][:, :, j, i].max(), np.nanmean(z["Z0C"][:, :, j, i])))
        zz = [(hg[f] > a) & (hg[f] <= b) for a, b in ((0, 4500), (4500, 5000), (5000, 5500), (5500, 9000))]
        cf = chao[1.0][:, -1][:, f]; rf = z["RAINNC"][:, -1][:, f]
        P("faixas de relevo (<4,5 / 4,5-5 / 5-5,5 / >5,5 km): n", [int(k.sum()) for k in zz], "total mm", [round(float(rf[:, k].mean()), 2) if k.any() else None for k in zz],
          "congelado mm", [round(float(cf[:, k].mean()), 2) if k.any() else None for k in zz])
        P("memb nota  e1   e2  | gelo max (kt) hora  inicio  fim | chao fonte: total mm, congelado mm (neve 0,5/1/2 m/s), kt | A0 tot/cong | A tot/cong | max 5 km cong")
        for k in list(ordem) + [None]:
            s = (lambda x: x.mean(0)) if k is None else (lambda x: x[k]); g = s(gf); kt = AREA / 1e6
            tot = s(z["RAINNC"][:, -1]); cg = {v: s(c[:, -1]) for v, c in chao.items()}
            e = dict(gelo_max_kgm2=float(g.max()), hora_max=H[int(g.argmax())], gelo_ini=float(g[0]), gelo_fim=float(g[-1]),
                     chao_total_mm=float(tot[f].mean()), chao_cong_mm={str(v): float(c[f].mean()) for v, c in cg.items()},
                     **{n: dict(total_mm=float(tot[p]), cong_mm=float(cg[1.0][p])) for n, p in pts.items()}, cong_max_5km=float(cg[1.0][f].max()))
            if k is not None: e.update(nota=float(nota[k]), rmse_fonte=float(e1[k]), rmse_contraste=float(e2[k]))
            r["membros"]["media" if k is None else str(z["membro"][k])] = e
            P("%-5s" % ("media" if k is None else z["membro"][k]), "%5.1f %5.1f %5.1f" % ((nota[k], e1[k], e2[k]) if k is not None else (nota.mean(), e1.mean(), e2.mean())),
              "| %6.1f %s %6.1f %6.1f | %5.2f  %5.2f/%.2f/%.2f  %6.1f | %5.2f %5.2f | %5.2f %5.2f | %5.2f" % (
                  g.max() * kt, e["hora_max"], g[0] * kt, g[-1] * kt, e["chao_total_mm"], *e["chao_cong_mm"].values(), e["chao_cong_mm"]["1.0"] * kt,
                  e["A0"]["total_mm"], e["A0"]["cong_mm"], e["A"]["total_mm"], e["A"]["cong_mm"], e["cong_max_5km"]))
        P("correlacao nota x gelo max: %.2f" % np.corrcoef(nota, gf.max(1))[0, 1])
        P("taxa congelada na fonte, media (mm/h):", *["%.2f" % x for x in np.diff(chao[1.0][..., f].mean(-1).mean(0)) / np.diff(t) * 3600])
        R[ini] = r
    json.dump(R, open(os.path.join(OUT, "gelo_ens_da.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
