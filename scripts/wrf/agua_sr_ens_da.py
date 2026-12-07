# -*- coding: utf-8 -*-
"""
Para onde foi a agua super-resfriada da fonte (disco de 5 km, 28,28 N 85,52 E) nas previsoes do ens_da que partem das
22:00 e das 00:00 UTC (d02 de 3 km, NSSL SEM o modulo toro/Estado A).

Balanco do disco, em mil t:  saida lateral = condensado novo - (precipitacao no chao) - (variacao de agua + gelo na coluna)
Condensado novo (liquido de evaporacao) = calor latente da coluna (HD) / L, com L entre 2,50e6 (so condensacao) e
2,83e6 J/kg (tudo deposicao). E um residuo: nao ha taxas de processo nem fluxos laterais nas saidas.

  python agua_sr_ens_da.py <pasta dos gelo2d_*.npz> <colapso_bigorna_prev_colapso_20261205.csv>
"""
import csv, json, os, sys
from collections import defaultdict
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "processed", "gelo_ens_da", "agua_sr_ens_da.json")
KT = np.pi * 25.0      # kg/m2 no disco de 5 km -> mil t
C = defaultdict(float)
with open(sys.argv[2], encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        if r["regiao"] == "fonte5km" and r["variavel"] in ("HD_Wm2", "SLW_kgm2"):
            C[r["inicio"], r["membro"], r["hora_UTC"][-5:], r["faixa_T"], r["variavel"]] = float(r["valor"])
print("faixas:", sorted({k[3] for k in C}))
BANDAS = [b for b in sorted({k[3] for k in C}) if b not in ("coluna", "acima0")]
R = {}
for ini in ("202608252200", "202608260000"):
    z = np.load(os.path.join(sys.argv[1], "gelo2d_%s.npz" % ini)); H = [h[-5:] for h in z["hora"]]; M = [str(m) for m in z["membro"]]
    dx = (z["XLONG"] - 85.52) * 111.195 * np.cos(np.radians(28.28)); dy = (z["XLAT"] - 28.28) * 111.195; d = np.hypot(dx, dy); f = d <= 5
    g = z["col_QICE"] + z["col_QSNOW"] + z["col_QGRAUP"] + z["col_QHAIL"]; cond = g + z["col_QCLOUD"] + z["col_QRAIN"]
    S = {n: v[..., f].mean(-1) * KT for n, v in dict(slw=z["col_SLW"], gelo=g, cond=cond, chao=z["RAINNC"]).items()}
    hd = np.array([[C[ini, m, h, "coluna", "HD_Wm2"] for h in H] for m in M]); hd[:, 0] = hd[:, 1]
    q = ((hd[:, 1:] + hd[:, :-1]) / 2 * 300).sum(1) * KT          # J/m2 x KT
    k = M.index("m19"); R[ini] = {}
    for nome, s in (("m19", lambda x: x[k]), ("media", lambda x: x.mean(0))):
        n1, n2 = s(q) / 2.83e6, s(q) / 2.50e6; ch = s(S["chao"])[-1]; dc = s(S["cond"])[-1] - s(S["cond"])[0]
        e = dict(slw_ini=s(S["slw"])[0], slw_max=s(S["slw"]).max(), slw_min=s(S["slw"]).min(), hora_min=H[int(s(S["slw"]).argmin())], gelo_ini=s(S["gelo"])[0], gelo_max=s(S["gelo"]).max(),
                 condensado_novo=[n1, n2], chao=ch, variacao_coluna=dc, saida_lateral=[n1 - ch - dc, n2 - ch - dc])
        R[ini][nome] = {a: (b if isinstance(b, str) else np.round(b, 1).tolist()) for a, b in e.items()}
        print(ini, nome, R[ini][nome])
        for b in BANDAS:
            x = np.array([[C[ini, m, h, b, "SLW_kgm2"] for h in H] for m in M]) * KT
            print("   SLW faixa %-9s" % b, *["%5.1f" % v for v in s(x)])
    sai = (q / 2.83e6 - S["chao"][:, -1] - (S["cond"][:, -1] - S["cond"][:, 0])); print("  saida lateral por membro (L=2,83):", np.sort(sai).round(0))
    az = (np.degrees(np.arctan2(dx, dy)) + 360) % 360; anel = (d > 5) & (d <= 20)
    for nome, G in (("m19", g[k]), ("media", g.mean(0))):
        print("  gelo kg/m2 no anel 5-20 km, setores N NE E SE S SW W NW:", nome)
        for i in range(0, len(H), 2):
            print("   ", H[i], *["%5.2f" % G[i][anel & (np.abs((az - a + 180) % 360 - 180) <= 22.5)].mean() for a in range(0, 360, 45)], "| fonte %.2f" % G[i][f].mean())
json.dump(R, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
