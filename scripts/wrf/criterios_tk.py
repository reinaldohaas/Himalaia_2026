# -*- coding: utf-8 -*-
"""
Criterios das rodadas TK (anti-varredura de Tinsley; LEIA-ME_toro_wrf.md, ultima secao). Le gelo2d_<braco>_mKK.npz e toro_bal_d02.csv.
Cortes numericos fixados em 08/12/2026, com so o braco C (controle) visto:
 1 chuva de 21:20 a 00:00: fonte (5 km) <= 3 mm, Kyanjin <= 3 mm, Thamachit <= 7 mm
 2 topo: Tb da OLR (Ohring 1984) na fonte as 00:10 <= 242 K
 3 reservatorio: agua super-resfriada media ate 5 km da fonte as 00:10 >= 8 mm
 4 liberacao: gelo no chao (SNOWNC + GRAUPELNC + HAILNC) de 00:10 a 01:10 entre 0,8 e 8 mm na celula de A0 ou na de A, e Thamachit < 0,5 mm
  python -I criterios_tk.py <pasta ens_da/tk>   -> data/processed/tk_tinsley/criterios_tk.json
"""
import csv, glob, json, os, sys
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "processed", "tk_tinsley")
P = {"fonte": (28.28, 85.52), "A0": (28.286115, 85.541880), "A": (28.2921, 85.5271), "Kyanjin": (28.212, 85.568), "Thamachit": (28.184, 85.302)}
HORAS = ["21:20", "22:00", "22:30", "23:00", "23:30", "00:00", "00:10", "00:30", "00:50", "01:10"]


def tb_olr(o):
    tf = (np.where(o > 1, o, np.nan) / 5.670374e-8) ** 0.25
    return (1.228 - np.sqrt(1.228 ** 2 - 4 * 1.106e-3 * tf)) / (2 * 1.106e-3)


def km(z, p):
    return np.hypot((z["XLONG"] - p[1]) * 111.195 * np.cos(np.radians(p[0])), (z["XLAT"] - p[0]) * 111.195)


R = {}
ordem = {b: i for i, b in enumerate(("C", "N5", "T2", "T5", "T10", "R5"))}
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*", "m*", "gelo2d_*.npz")), key=lambda f: (f.split(os.sep)[-2], ordem.get(f.split(os.sep)[-3], 9))):
    b, m = f.split(os.sep)[-3:-1]
    z = np.load(f); H = [str(h)[-5:] for h in z["hora"]]; k = [H.index(h) for h in HORAS]
    d = {n: km(z, c) for n, c in P.items()}
    S = {"fonte": d["fonte"] <= 5, "Kyanjin": d["Kyanjin"] <= 4, "Thamachit": d["Thamachit"] <= 4, "A0": d["A0"] == d["A0"].min(), "A": d["A"] == d["A"].min()}
    gelo = z["col_QICE"] + z["col_QSNOW"] + z["col_QGRAUP"] + z["col_QHAIL"]; chao = z["SNOWNC"] + z["GRAUPELNC"] + z["HAILNC"]
    ser = {n: v[:, S["fonte"]].mean(1) for n, v in dict(agua_sr=z["col_SLW"], gelo=gelo, tb=tb_olr(z["OLR"])).items()}
    j = lambda v, s, a, c: float((v[H.index(c)] - v[H.index(a)])[S[s]].mean())
    e = {"series": {n: [round(float(v[i]), 3) for i in k] for n, v in ser.items()}, "agua_sr_max": [round(float(ser["agua_sr"].max()), 2), H[int(ser["agua_sr"].argmax())]],
         "altitude_modelo": {n: round(float(z["HGT"][S[n]].mean())) for n in S},
         "precip_2120_0000": {n: round(j(z["RAINNC"], n, "21:20", "00:00"), 2) for n in S}, "precip_0010_0110": {n: round(j(z["RAINNC"], n, "00:10", "01:10"), 3) for n in S},
         "gelo_chao_2120_0010": {n: round(j(chao, n, "21:20", "00:10"), 2) for n in S}, "gelo_chao_0010_0110": {n: round(j(chao, n, "00:10", "01:10"), 3) for n in S}}
    q, i = e["precip_2120_0000"], H.index("00:10"); g = e["gelo_chao_0010_0110"]
    e["passa"] = {"1_chuva": q["fonte"] <= 3 and q["Kyanjin"] <= 3 and q["Thamachit"] <= 7, "2_topo": bool(ser["tb"][i] <= 242), "3_reservatorio": bool(ser["agua_sr"][i] >= 8),
                  "4_liberacao": (0.8 <= g["A0"] <= 8 or 0.8 <= g["A"] <= 8) and e["precip_0010_0110"]["Thamachit"] < 0.5}
    c = os.path.join(os.path.dirname(f), "toro_bal_d02.csv")
    if os.path.exists(c):
        L = list(csv.DictReader(open(c, encoding="utf-8")))
        ate = [r for r in L if r["hora_fim_UTC"] >= "21" or r["hora_fim_UTC"] <= "00:10"]
        e["balanco_2120_0010_mm"] = {n: round(sum(float(r[n]) for r in ate), 4) for n in L[0] if n.endswith("_mm")}
    R[b + "_" + m] = e
    print("==", b, m, e["passa"], "max SLW", e["agua_sr_max"], e["altitude_modelo"])
    print("   hora   ", *["%7s" % h for h in HORAS])
    for n, v in e["series"].items():
        print("   %-7s" % n, *["%7.2f" % x for x in v])
    for n in ("precip_2120_0000", "precip_0010_0110", "gelo_chao_2120_0010", "gelo_chao_0010_0110", "balanco_2120_0010_mm"):
        print("  ", n, e.get(n))
os.makedirs(OUT, exist_ok=True)
json.dump(R, open(os.path.join(OUT, "criterios_tk.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
