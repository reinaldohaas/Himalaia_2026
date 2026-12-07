# -*- coding: utf-8 -*-
"""
Chuva do ens_da (previsoes de 22:00, 00:00 e 00:40; d02 de 3 km; NSSL sem o modulo toro) contra o IMERG V07 Late, nas
mesmas janelas, e o IMERG da noite inteira nos pontos com pluviometro do DHM.
  python chuva_modelo_x_obs.py <pasta dos gelo2d_*.npz>
"""
import json, os, sys
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "processed", "chuva_noite")
km = lambda la, lo, p: np.hypot((lo - p[1]) * 111.195 * np.cos(np.radians(p[0])), (la - p[0]) * 111.195)
F = (28.28, 85.52); PTS = {"fonte": F, "Kyanjin": (28.212, 85.568), "Thamachit": (28.184, 85.302), "Dhunche": (28.113, 85.300)}
I = np.load(os.path.join(D, "imerg_noite.npz")); mm = I["mm"]; H = list(map(str, I["hora"])); lo, la = np.meshgrid(I["lon"], I["lat"], indexing="ij")
di = km(la, lo, F); R = {"imerg": {}, "janelas": {}}
def soma(a, b): return mm[H.index(a):(H.index(b) if b in H else len(H))].sum(0)
J = {"24 h (03-03)": ("2026-08-25_03:00", "fim"), "16-23": ("2026-08-25_16:00", "2026-08-25_23:00"), "17-22": ("2026-08-25_17:00", "2026-08-25_22:00"), "22-23": ("2026-08-25_22:00", "2026-08-25_23:00"),
     "23-00": ("2026-08-25_23:00", "2026-08-26_00:00"), "00-01:30": ("2026-08-26_00:00", "2026-08-26_01:30"), "01-03": ("2026-08-26_01:00", "fim"), "17-03": ("2026-08-25_17:00", "fim")}
for n, (a, b) in J.items():
    s = soma(a, b); r = {p: float(s.flat[km(la, lo, c).argmin()]) for p, c in PTS.items()}
    r.update({"media ate %d km" % k: float(s[di <= k].mean()) for k in (15, 30, 50)}, **{"max ate 30 km": float(s[di <= 30].max())})
    R["imerg"][n] = {k: round(v, 2) for k, v in r.items()}; print("IMERG", n, R["imerg"][n])
j, i = np.unravel_index(km(la, lo, F).argmin(), la.shape); print("serie da fonte mm/30min:", *["%s=%.2f" % (h[-5:], v) for h, v in zip(H, mm[:, j, i]) if v > 0.02])
for ini, h0, h1, a, b in (("202608252200", 0, -1, "2026-08-25_22:00", "2026-08-25_23:00"), ("202608260000", 0, -1, "2026-08-26_00:00", "2026-08-26_01:30"), ("202608260040", 2, -1, "2026-08-26_01:00", "fim")):
    z = np.load(os.path.join(sys.argv[1], "gelo2d_%s.npz" % ini)); d = km(z["XLAT"], z["XLONG"], F); P = z["RAINNC"][:, h1] - z["RAINNC"][:, h0]; k = list(map(str, z["membro"])).index("m19"); s = soma(a, b)
    nome = "%s a %s" % (str(z["hora"][h0])[-5:], str(z["hora"][h1])[-5:]); R["janelas"][nome] = {}
    for n, m, o in [("celula da fonte (0,1 grau)", (abs(z["XLAT"] - la[j, i]) <= .05) & (abs(z["XLONG"] - lo[j, i]) <= .05), s[j, i])] + [("%d km" % r, d <= r, s[di <= r].mean()) for r in (15, 30, 50)] + \
                   [(p, km(z["XLAT"], z["XLONG"], c) <= 4, s.flat[km(la, lo, c).argmin()]) for p, c in PTS.items() if p != "fonte"]:
        x = P[:, m].mean(1); e = dict(imerg=o, media=x.mean(), m19=x[k], min=x.min(), max=x.max()); R["janelas"][nome][n] = {q: round(float(v), 2) for q, v in e.items()}; print(nome, n, R["janelas"][nome][n])
json.dump(R, open(os.path.join(D, "chuva_modelo_x_obs.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
