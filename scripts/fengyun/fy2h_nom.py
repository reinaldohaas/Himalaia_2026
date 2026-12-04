# -*- coding: utf-8 -*-
"""
Leitor do FY-2H VISSR L1 "NOM" (projecao normalizada, disco inteiro, HDF5; arquivos
FY2H_FDI_ALL_NOM_AAAAMMDD_HHMM.hdf do portal do NSMC) e navegacao lat/lon -> linha/coluna.

Canais (grade IR 2288 x 2288, ~5 km no nadir; VIS 1 km em 9152 x 9152):
  IR1 10,8 um | IR2 12,0 um | IR3 6,7 um (vapor) | IR4 3,75 um | VIS 0,55-0,90 um
Calibracao: CALChannelIRn[0, contagem] = temperatura de brilho (K); CALChannelVIS[0, contagem] = albedo.
Hora: NOMOBSTIME (2288 x 5) em MJD, cinco instantes por linha, aqui tomados como centrados na coluna
central e espacados de NOMOBSTimeGridSpace da linha; 0 = linha sem dado. Varredura de norte para sul,
~14 min por disco (02:30:02-02:43:58 no arquivo das 02:30).

Navegacao: projecao geoestacionaria normalizada (CGMS) com subsatelite em NOMCenterLon (79 E),
passo angular SteppingAngle (140 urad) por pixel IR, centro em 1144,5 (1-based), linhas de norte para sul
e colunas de oeste para leste, como no Himawari. Usa ahi_hsd.ll2cl. O deslocamento residual, medido contra o
Himawari-9 com as duas imagens projetadas no DEM (calibrar() no estereo_fy2h_himawari.py), e de +1,5 a +2,0 linhas e
+1,0 a +2,5 colunas em 25-26/08/2026 (lagos do planalto no visivel: ~+1,5 coluna). Passe dlin/dcol ao ll2lc.
"""
import os
import sys
from datetime import datetime, timedelta

import h5py
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "himawari"))
import ahi_hsd as hsd  # noqa: E402

MJD0 = datetime(1858, 11, 17)
CANAIS = {"IR1": 10.8, "IR2": 12.0, "IR3": 6.7, "IR4": 3.75}


def mjd2dt(m):
    return MJD0 + timedelta(days=float(m))


def ler(caminho, canais=("IR1", "IR2", "IR3", "IR4"), vis=False):
    """dict com tb[canal] (K, float32, nan fora do disco), alb (albedo VIS 5 km, se vis), t_lin (MJD por linha x 5),
    inicio, fim, sub_lon, passo (rad), n"""
    with h5py.File(caminho, "r") as f:
        info = f["NomFileInfo"][0]
        tb = {}
        for c in canais:
            cont = f["NOMChannel" + c][:]
            lut = f["CALChannel" + c][0].astype(np.float32)
            v = np.full(cont.shape, np.nan, np.float32)
            ok = cont < lut.size
            v[ok] = lut[cont[ok]]
            v[ok & (v <= 0)] = np.nan
            tb[c] = v
        alb = None
        if vis:
            cont = f["NOMChannelVIS"][:]
            lut = f["CALChannelVIS"][0].astype(np.float32)
            alb = np.full(cont.shape, np.nan, np.float32)
            ok = cont < lut.size
            alb[ok] = lut[cont[ok]]
        t_lin = f["NOMOBSTIME"][:]
        gs = f["NOMOBSTimeGridSpace"][:, 0]
        passo = float(info["SteppingAngle"])
        d = lambda p: datetime(*(int(info[p + k]) for k in ("Year", "Month", "Day", "Hour", "Minute", "Second")))
        return {"tb": tb, "alb": alb, "t_lin": t_lin, "gs": gs, "inicio": d("Start"), "fim": d("End"),
                "sub_lon": float(info["NOMCenterLon"]), "passo": passo, "n": tb[canais[0]].shape[0]}


def ll2lc(lat, lon, d, dlin=0.0, dcol=0.0):
    """lat/lon -> (linha, coluna) 0-based fracionarias na grade IR; dlin/dcol = correcao residual medida"""
    fac = 65536.0 / np.degrees(d["passo"])
    centro = d["n"] / 2.0 + 0.5                       # 1144,5 em 1-based
    c, l = hsd.ll2cl(np.asarray(lat, float), np.asarray(lon, float), d["sub_lon"], fac, fac, centro, centro)
    return l - 1.0 + dlin, c - 1.0 + dcol


def subsatelite(caminho):
    """posicao real do satelite (lat, lon) pelo minimo do zenite de visada do proprio arquivo. O FY-2H tem orbita
    inclinada: em 26/08/2026 o minimo fica ~10 linhas ao norte e ~5 colunas a leste do centro da grade nominal
    (~0,4 N, 79,2 E). A imagem continua na grade nominal; so a geometria de visada (paralaxe) muda."""
    with h5py.File(caminho, "r") as f:
        Z = f["NOMSatelliteZenith"][:].astype(float)
        info = f["NomFileInfo"][0]
    n = Z.shape[0]; c0 = (n - 1) / 2.0
    Zm = np.where(Z > 0, Z, np.inf)
    i, j = np.unravel_index(np.argmin(Zm), Z.shape)
    w = 6
    sub = Z[i - w:i + w + 1, j - w:j + w + 1]
    yy, xx = np.mgrid[-w:w + 1, -w:w + 1]
    best = None
    for a in np.arange(-2, 2.01, 0.05):
        for b in np.arange(-2, 2.01, 0.05):
            dd = np.sqrt((yy - a) ** 2 + (xx - b) ** 2)
            k = (sub * dd).sum() / (dd * dd).sum()
            e = ((sub - k * dd) ** 2).sum()
            if best is None or e < best[0]:
                best = (e, a, b)
    passo = float(info["SteppingAngle"])
    fator = (hsd.H_SAT - hsd.R_EQ) / hsd.R_EQ                    # angulo de varredura -> angulo central (perto do nadir)
    lat = -np.degrees((i + best[1] - c0) * passo * fator)
    lon = float(info["NOMCenterLon"]) + np.degrees((j + best[2] - c0) * passo * fator)
    return float(lat), float(lon)


def paralaxe(lat_ap, lon_ap, h_km, sat_lat, sat_lon):
    """versao vetorial (so operacoes elemento a elemento) de ahi_hsd.paralaxe, com o satelite fora do equador:
    posicao verdadeira do topo a h_km visto projetado em (lat_ap, lon_ap)"""
    lat_ap, lon_ap, h_km = np.broadcast_arrays(np.asarray(lat_ap, float), np.asarray(lon_ap, float), np.asarray(h_km, float))
    sl, so = np.radians(sat_lat), np.radians(sat_lon)
    S = [hsd.H_SAT * np.cos(sl) * np.cos(so), hsd.H_SAT * np.cos(sl) * np.sin(so), hsd.H_SAT * np.sin(sl)]
    G = hsd._ecef(lat_ap, lon_ap)
    d = [G[k] - S[k] for k in range(3)]
    Rg = np.sqrt(G[0] ** 2 + G[1] ** 2 + G[2] ** 2) + h_km
    a = d[0] ** 2 + d[1] ** 2 + d[2] ** 2
    b = 2 * (S[0] * d[0] + S[1] * d[1] + S[2] * d[2])
    c = S[0] ** 2 + S[1] ** 2 + S[2] ** 2 - Rg ** 2
    t = (-b - np.sqrt(b * b - 4 * a * c)) / (2 * a)
    P = [S[k] + t * d[k] for k in range(3)]
    lat_g = np.degrees(np.arcsin(P[2] / np.sqrt(P[0] ** 2 + P[1] ** 2 + P[2] ** 2)))
    lat = np.degrees(np.arctan(np.tan(np.radians(lat_g)) * hsd.R_EQ ** 2 / hsd.R_POL ** 2))
    return lat, np.degrees(np.arctan2(P[1], P[0]))


def amostrar(campo, lin, col):
    """vizinho mais proximo; nan fora da grade"""
    li, ci = np.rint(lin).astype(int), np.rint(col).astype(int)
    n = campo.shape[0]
    ok = (li >= 0) & (li < n) & (ci >= 0) & (ci < n)
    out = np.full(np.shape(lin), np.nan, np.float32)
    out[ok] = campo[li[ok], ci[ok]]
    return out


def hora_pixel(d, lin, col):
    """instante (datetime) de varredura do pixel: interpola os 5 tempos da linha, tomados como centrados na
    coluna central e espacados de NOMOBSTimeGridSpace da linha (suposicao; o espalhamento na linha e < 1 min)"""
    li = int(np.rint(lin))
    ts = d["t_lin"][li]
    cols = (d["n"] - 1) / 2.0 + (np.arange(5) - 2) * float(d["gs"][li])
    ok = ts > 0
    if not ok.any():
        return None
    return mjd2dt(np.interp(col, cols[ok], ts[ok]))
