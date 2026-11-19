# -*- coding: utf-8 -*-
"""Complemento do T-re do amanhecer (tre_amanhecer_himawari.py).

1. Angulo de espalhamento sol-nuvem-satelite na fonte (a reflectancia de 3,9 um depende muito dele).
2. Reflectancia mediana de 3,9 um por faixa de temperatura, quadro a quadro, ate 25 km da fonte.
3. Controle de geometria: o mesmo perfil nas mesmas horas (01:30-02:50 UTC) do dia 25/08, mesma visada e
   quase o mesmo sol, num dia sem o evento.
O r_e proxy satura no piso de 5 um quando a reflectancia passa de ~0,05; por isso aqui se olha a reflectancia.
Uso, na raiz do repositorio: python -I scripts/tre_nepal/tre_controle_geometria.py
"""
import os
import sys
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tre_amanhecer_himawari as T  # noqa: E402


def azimute_sol(lat, lon, when):
    d = when.timetuple().tm_yday; frac = when.hour + when.minute / 60.0
    decl = np.radians(-23.44) * np.cos(np.radians(360.0 / 365.0 * (d + 10)))
    h = np.radians(15.0 * (frac + lon / 15.0 - 12.0)); la = np.radians(lat)
    z = np.radians(T.zenital_sol(lat, lon, when))
    az = np.degrees(np.arctan2(-np.sin(h) * np.cos(decl), np.cos(la) * np.sin(decl) - np.sin(la) * np.cos(decl) * np.cos(h)))
    return az % 360, np.degrees(z)


def azimute_sat(lat, lon, sub_lon):
    la, dl = np.radians(lat), np.radians(sub_lon - lon)
    return np.degrees(np.arctan2(np.sin(dl), -np.sin(la) * np.cos(dl))) % 360


def espalhamento(zs, azs, zv, azv):
    zs, zv = np.radians(zs), np.radians(zv); dphi = np.radians(azs - azv)
    c = -np.cos(zs) * np.cos(zv) - np.sin(zs) * np.sin(zv) * np.cos(dphi)   # cosseno do angulo de espalhamento
    return np.degrees(np.arccos(np.clip(c, -1, 1)))


def perfil_dia(dia, raio):
    regs = []
    t = datetime(dia.year, dia.month, dia.day, 1, 30)
    while t <= datetime(dia.year, dia.month, dia.day, 2, 50):
        p7, p13 = T.arquivo(t, "B07"), T.arquivo(t, "B13")
        if p7 and p13:
            tb7, tb13 = T.le(p7), T.le(p13)
            sza = T.zenital_sol(T.LAT, T.LON, t)
            rf = T.refl39(tb7, tb13, sza)
            tbc = tb13 - 273.15
            sel = (T.DIST <= raio) & (tbc < 0) & np.isfinite(rf)
            regs.append((tbc[sel], rf[sel]))
        t += timedelta(minutes=10)
    if not regs:
        return pd.DataFrame()
    tbc = np.concatenate([r[0] for r in regs]); rf = np.concatenate([r[1] for r in regs])
    out = []
    for t0 in T.BINS_T:
        k = (tbc >= t0) & (tbc < t0 + 5)
        if k.sum() >= 5:
            out.append(dict(T_bin_C=int(t0), n=int(k.sum()), refl39_med=float(np.median(rf[k])),
                            p25=float(np.percentile(rf[k], 25)), p75=float(np.percentile(rf[k], 75))))
    return pd.DataFrame(out)


def main():
    linhas = []
    T.le(T.arquivo(datetime(2026, 8, 26, 2, 0), "B13"))           # inicializa a geometria
    for hh, mm in [(1, 30), (2, 0), (2, 30), (2, 50)]:
        t = datetime(2026, 8, 26, hh, mm)
        azs, zs = azimute_sol(np.array(T.LAT0), np.array(T.LON0), t)
        zv = T.zenital_sat(np.array(T.LAT0), np.array(T.LON0), T.GEO["sub_lon"])
        azv = azimute_sat(np.array(T.LAT0), np.array(T.LON0), T.GEO["sub_lon"])
        linhas.append(dict(t_utc=t, zen_sol=float(zs), az_sol=float(azs), zen_sat=float(zv), az_sat=float(azv),
                           espalhamento=float(espalhamento(zs, azs, zv, azv))))
    geo = pd.DataFrame(linhas)
    p25 = perfil_dia(datetime(2026, 8, 25), 80.0)
    p26 = perfil_dia(datetime(2026, 8, 26), 80.0)
    txt = ["Geometria na fonte (espalhamento ~180 = retroespalhamento):", geo.to_string(index=False),
           "\nControle: reflectancia de 3,9 um, nuvens ate 80 km da fonte, 01:30-02:50 UTC", "-- 25/08 (dia sem o evento):",
           p25.to_string(index=False) if len(p25) else "(sem nuvem fria)", "-- 26/08 (dia do evento):", p26.to_string(index=False)]
    open(os.path.join(T.SAIDA, "controle_geometria.txt"), "w", encoding="utf-8").write("\n".join(txt))
    print("\n".join(txt))


if __name__ == "__main__":
    main()
