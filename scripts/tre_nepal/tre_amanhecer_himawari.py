# -*- coding: utf-8 -*-
"""T-re (Rosenfeld-Lensky) no amanhecer de 26/08/2026 sobre a fonte do colapso do Tsangbu Ri (Nepal), com o Himawari-9.

Mesmo metodo do caso da Ilha (clima_espacial_amas/scripts/13_rosenfeld_celulas.py):
  - reflectancia de 3,9 um = pi*(L7 - L_termica)/(E0*cos(sza)), com L_termica = Planck(Tb da janela) em 3,9 um;
  - r_e proxy = 5 + 30*exp(-refl/0,012) um (PROXY qualitativo, piso 5 um, satura em ~35 um);
  - so pixels com sza < SZA_MAX.
Adaptacoes ao Himawari:
  - banda 7 (3,9 um) e banda 13 (10,4 um) no lugar de C07 e C14 (11,2 um) do GOES: a banda 13 e um pouco mais
    transparente ao vapor; o termo termico fica um pouco maior, o que puxa a reflectancia (e o r_e) levemente;
  - o Himawari esta a 140,7 E e a fonte a 85,5 E: a visada e muito obliqua (zenital do satelite ~60 graus).
    O angulo de visada nao entra no proxy; por isso os valores absolutos de r_e servem so para comparar
    entre si (mesma geometria), nao com os do GOES na Ilha.
Dados: segmentos HSD ja baixados em data/raw/himawari_10min (S0310, 2 km).
Leitor HSD: ahi_hsd.py nesta pasta (copia do scripts/himawari/ahi_hsd.py do ramo claude/himalaia-enchentes-auditoria).
Saidas: data/processed/himawari_tre_amanhecer/ (quadros.csv, perfil_reT_*.csv, resumo.txt, LEIA-ME.md). Sem
figuras (o matplotlib do py312 cai neste Windows).
Uso, na raiz do repositorio: python -I scripts/tre_nepal/tre_amanhecer_himawari.py
"""
import os
import sys
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, AQUI)
import ahi_hsd as hsd  # noqa: E402

DIR = os.path.join(RAIZ, "data", "raw", "himawari_10min")
SAIDA = os.path.join(RAIZ, "data", "processed", "himawari_tre_amanhecer")
os.makedirs(SAIDA, exist_ok=True)

LAT0, LON0 = 28.29, 85.53            # fonte (Tsangbu Ri)
T_COLAPSO = datetime(2026, 8, 26, 2, 52)
SZA_MAX = 78.0                       # mesmo limite do script da Ilha
SZA_BOM = 70.0                       # limite mais conservador para o amanhecer
RAIOS = (25.0, 80.0)                 # km: perto da fonte e entorno
DG = 0.02
BOX = (LAT0 - 1.0, LAT0 + 1.0, LON0 - 1.1, LON0 + 1.1)
BINS_T = np.arange(-70, 15, 5)       # graus C


def zenital_sol(lat, lon, when):
    d = when.timetuple().tm_yday; frac = when.hour + when.minute / 60.0
    decl = np.radians(-23.44) * np.cos(np.radians(360.0 / 365.0 * (d + 10)))
    lst = frac + lon / 15.0; h = np.radians(15.0 * (lst - 12.0)); la = np.radians(lat)
    cosz = np.sin(la) * np.sin(decl) + np.cos(la) * np.cos(decl) * np.cos(h)
    return np.degrees(np.arccos(np.clip(cosz, -1, 1)))


def zenital_sat(lat, lon, sub_lon):
    la, dl = np.radians(lat), np.radians(lon - sub_lon)
    cosb = np.cos(la) * np.cos(dl)
    r = 6378.137; hs = 42164.0
    d = np.sqrt(hs ** 2 + r ** 2 - 2 * hs * r * cosb)
    return np.degrees(np.arccos(np.clip((hs * cosb - r) / d, -1, 1)))


def planck(tb, lam_um):
    h, c, k = 6.62607e-34, 2.99792e8, 1.38065e-23; lam = lam_um * 1e-6
    with np.errstate(over="ignore", invalid="ignore"):
        return (2 * h * c ** 2 / lam ** 5) / (np.exp(h * c / (lam * k * tb)) - 1) * 1e-6


E0 = planck(5772.0, 3.9) * np.pi * (6.957e8 / 1.496e11) ** 2


def refl39(tb7, tbw, sza):
    mu = np.cos(np.radians(np.clip(sza, 0, 89)))
    return np.clip(np.pi * (planck(tb7, 3.9) - planck(tbw, 3.9)) / (E0 * np.maximum(mu, 0.02)), 0, 1.0)


def re_proxy(rf):
    return np.clip(5.0 + 30.0 * np.exp(-rf / 0.012), 5.0, 40.0)


lat = np.arange(BOX[1], BOX[0] - 1e-9, -DG)
lon = np.arange(BOX[2], BOX[3] + 1e-9, DG)
LON, LAT = np.meshgrid(lon, lat)
DIST = np.hypot((LAT - LAT0) * 111.2, (LON - LON0) * 111.2 * np.cos(np.radians(LAT0)))


def arquivo(t, banda):
    p = os.path.join(DIR, "HS_H09_%s_%s_FLDK_R20_S0310.DAT.bz2" % (t.strftime("%Y%m%d_%H%M"), banda))
    return p if os.path.exists(p) else None


GEO = {}


def le(p):
    s = hsd.ler_segmento(p)
    if "ci" not in GEO:
        c, l = hsd.ll2cl(LAT, LON, s["sub_lon"], s["cfac"], s["lfac"], s["coff"], s["loff"])
        GEO.update(ci=np.rint(c).astype(int) - 1, li=np.rint(l).astype(int) - 1, sub_lon=s["sub_lon"])
    ci, li = GEO["ci"], GEO["li"]
    a = s["lin0"] - 1; b = a + s["tb"].shape[0]
    m = (li >= a) & (li < b) & (ci >= 0) & (ci < s["tb"].shape[1])
    out = np.full(LAT.shape, np.nan, np.float32)
    out[m] = s["tb"][li[m] - a, ci[m]]
    return out


def perfil(tbc, rf, rp, sel):
    linhas = []
    for t0 in BINS_T:
        k = sel & (tbc >= t0) & (tbc < t0 + 5) & np.isfinite(rf)
        n = int(k.sum())
        if n < 5:
            continue
        linhas.append(dict(T_bin_C=int(t0), n=n, refl39_med=float(np.median(rf[k])),
                           re_med=float(np.median(rp[k])), re_p25=float(np.percentile(rp[k], 25)),
                           re_p75=float(np.percentile(rp[k], 75))))
    return linhas


def main():
    quadros, acum = [], {}
    t = datetime(2026, 8, 25, 23, 30)
    while t <= datetime(2026, 8, 26, 3, 30):
        p7, p13 = arquivo(t, "B07"), arquivo(t, "B13")
        if not (p7 and p13):
            quadros.append(dict(t_utc=t, status="sem arquivo"))
            t += timedelta(minutes=10); continue
        tb7, tb13 = le(p7), le(p13)
        sza = zenital_sol(LAT, LON, t)
        rf = refl39(tb7, tb13, sza); rf[sza >= SZA_MAX] = np.nan
        rp = re_proxy(rf); rp[~np.isfinite(rf)] = np.nan
        tbc = tb13 - 273.15
        nuvem = tbc < 0.0                                      # topo abaixo de 0 C: nuvem fria
        reg = dict(t_utc=t, status="ok", sza_fonte=float(zenital_sol(np.array(LAT0), np.array(LON0), t)),
                   tb13_fonte_C=float(tbc[np.unravel_index(np.argmin(DIST), DIST.shape)]))
        for r in RAIOS:
            sel = (DIST <= r) & nuvem
            val = sel & np.isfinite(rf)
            reg[f"frac_nuvem_{int(r)}km"] = float(sel.sum() / max((DIST <= r).sum(), 1))
            reg[f"tb_min_{int(r)}km_C"] = float(np.nanmin(np.where(DIST <= r, tbc, np.nan)))
            reg[f"n_validos_{int(r)}km"] = int(val.sum())
            for lim in (-20, -38):
                k = val & (tbc < lim)
                reg[f"re_med_T<{lim}_{int(r)}km"] = float(np.median(rp[k])) if k.sum() >= 5 else np.nan
                reg[f"n_T<{lim}_{int(r)}km"] = int(k.sum())
            if reg["sza_fonte"] < SZA_BOM:
                acum.setdefault(r, []).append((tbc, rf, rp, sel))
        quadros.append(reg)
        t += timedelta(minutes=10)
    q = pd.DataFrame(quadros)
    q.to_csv(os.path.join(SAIDA, "quadros.csv"), index=False, float_format="%.3f")
    for r, lst in acum.items():
        tbc = np.concatenate([a[0][a[3]] for a in lst]); rf = np.concatenate([a[1][a[3]] for a in lst])
        rp = np.concatenate([a[2][a[3]] for a in lst])
        pr = perfil(tbc, rf, rp, np.ones_like(tbc, bool))
        pd.DataFrame(pr).to_csv(os.path.join(SAIDA, f"perfil_reT_{int(r)}km_sza{int(SZA_BOM)}.csv"), index=False, float_format="%.3f")
    sz = zenital_sat(np.array(LAT0), np.array(LON0), GEO["sub_lon"])
    with open(os.path.join(SAIDA, "resumo.txt"), "w", encoding="utf-8") as f:
        f.write(f"Himawari sub_lon={GEO['sub_lon']:.1f}  zenital do satelite na fonte={float(sz):.1f} graus\n")
        f.write(q.to_string(index=False))
        for r in acum:
            f.write(f"\n\nPerfil T-re (quadros com sza<{SZA_BOM} na fonte), raio {int(r)} km:\n")
            f.write(pd.read_csv(os.path.join(SAIDA, f"perfil_reT_{int(r)}km_sza{int(SZA_BOM)}.csv")).to_string(index=False))
    print(open(os.path.join(SAIDA, "resumo.txt"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
