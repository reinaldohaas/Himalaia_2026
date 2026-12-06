# -*- coding: utf-8 -*-
"""
GK-2A (KMA, 128,2 E) AMI L1B de disco completo, lido direto do bucket aberto da NOAA (noaa-gk2a-pds) sem baixar o disco
inteiro: o NetCDF/HDF5 vem em blocos de 1375 x 1375 pixels, entao so os blocos que cobrem o Nepal central sao lidos.

Para cada hora (10 em 10 min) e cada banda infravermelha, grava o recorte em
data/raw/gk2a/gk2a_AAAAMMDD_HHMM.npz, com a navegacao (cfac, lfac, coff, loff, sub_lon), a origem do recorte no
disco e o inicio e o fim da varredura do disco (o Nepal e varrido ~1 min 40 s depois do inicio).

Grava a radiancia (DN -> radiancia pelo ganho e offset do arquivo, mW m-2 sr-1 (cm-1)-1; os 2 bits altos do DN sao
bandeira de qualidade, 2 e 3 = fora da varredura ou erro) e os coeficientes Te -> Tb. A Tb sai de tb(), pela inversa de
Planck no comprimento de onda central da tabela BANDAS, seguida de Tb = c0 + c1 Te + c2 Te^2.
Uso: python gk2a_recorte.py 20260825_2130 20260826_0220
"""
import os
import sys
from datetime import datetime, timedelta

import fsspec
import h5py
import numpy as np

BUCKET = "https://noaa-gk2a-pds.s3.amazonaws.com/AMI/L1B/FD"
# comprimento de onda central (um). O atributo do arquivo vem arredondado ("10.5"); estes sao os centrais das funcoes de
# resposta do AMI publicados pelo NMSC/KMA. A escolha e conferida contra o Himawari-9 no chao limpo (gk2a_confere em
# colapso_tres_satelites.py).
BANDAS = {"sw038": 3.83, "wv063": 6.21, "wv069": 6.94, "wv073": 7.33, "ir087": 8.59, "ir096": 9.62, "ir105": 10.35,
          "ir112": 11.23, "ir123": 12.36, "ir133": 13.29}
RAW = r"C:\Users\haas\github\Himalaia_2026\data\raw\gk2a"
CAIXA = (26.5, 30.5, 83.0, 88.0)        # lat_min, lat_max, lon_min, lon_max
J2000 = datetime(2000, 1, 1, 12)
R_EQ, R_POL, H_SAT = 6378.137, 6356.7523, 42164.0


def ll2cl(lat, lon, sub_lon, cfac, lfac, coff, loff):
    """lat/lon -> coluna, linha (1-based) na projecao geoestacionaria (mesma formula do HSD do Himawari). O GK-2A grava
    lfac negativo (y positivo para o norte); aqui y ja e positivo para o sul, entao entra o modulo de cfac e lfac."""
    cfac, lfac = abs(cfac), abs(lfac)
    la = np.radians(lat); lo = np.radians(np.asarray(lon) - sub_lon)
    c_lat = np.arctan((R_POL ** 2 / R_EQ ** 2) * np.tan(la))
    rl = R_POL / np.sqrt(1 - ((R_EQ ** 2 - R_POL ** 2) / R_EQ ** 2) * np.cos(c_lat) ** 2)
    r1 = H_SAT - rl * np.cos(c_lat) * np.cos(lo); r2 = -rl * np.cos(c_lat) * np.sin(lo); r3 = rl * np.sin(c_lat)
    rn = np.sqrt(r1 * r1 + r2 * r2 + r3 * r3)
    x = np.degrees(np.arctan(-r2 / r1)); y = np.degrees(np.arcsin(-r3 / rn))
    return coff + x * 2.0 ** -16 * cfac, loff + y * 2.0 ** -16 * lfac


def radiancia(dn, at):
    """DN (16 bits: 2 de qualidade + ate 14 de valor) -> radiancia em mW m-2 sr-1 (cm-1)-1; NaN fora da varredura ou erro"""
    qf = dn >> 14
    v = (dn & 0x3FFF).astype(np.float64)
    rad = v * float(at["DN_to_Radiance_Gain"][0]) + float(at["DN_to_Radiance_Offset"][0])
    rad[qf >= 2] = np.nan
    return rad.astype(np.float32)


def tb(rad, banda, coef):
    """radiancia (mW m-2 sr-1 (cm-1)-1) -> temperatura de brilho (K)"""
    c, h, k = 2.99792458e8, 6.62606957e-34, 1.3806488e-23
    nu = 1.0 / (BANDAS[banda] * 1e-6)                             # m-1
    r = np.asarray(rad, np.float64) * 1e-5                        # W m-2 sr-1 (m-1)-1
    with np.errstate(invalid="ignore", divide="ignore"):
        te = h * c * nu / (k * np.log(1.0 + 2.0 * h * c ** 2 * nu ** 3 / r))
        t = coef[0] + coef[1] * te + coef[2] * te ** 2
    t[~np.isfinite(t) | ~(r > 0)] = np.nan
    return t


def recorte(t, fs):
    dst = os.path.join(RAW, "gk2a_%s.npz" % t.strftime("%Y%m%d_%H%M"))
    if os.path.exists(dst):
        return "ja"
    out, meta = {}, None
    for b in BANDAS:
        u = "%s/%s/gk2a_ami_le1b_%s_fd020ge_%s.nc" % (BUCKET, t.strftime("%Y%m/%d/%H"), b, t.strftime("%Y%m%d%H%M"))
        try:
            with fs.open(u, "rb") as fo, h5py.File(fo, "r") as f:
                at = f.attrs
                if meta is None:
                    nav = [float(at[k][0]) for k in ("cfac", "lfac", "coff", "loff")]
                    sub = float(np.degrees(at["sub_longitude"][0]))
                    la, lo = np.meshgrid(np.linspace(CAIXA[0], CAIXA[1], 41), np.linspace(CAIXA[2], CAIXA[3], 51), indexing="ij")
                    c, l = ll2cl(la, lo, sub, *nav)
                    c0, c1 = int(np.floor(c.min())) - 3, int(np.ceil(c.max())) + 3
                    l0, l1 = int(np.floor(l.min())) - 3, int(np.ceil(l.max())) + 3
                    meta = dict(cfac=nav[0], lfac=nav[1], coff=nav[2], loff=nav[3], sub_lon=sub, col0=c0, lin0=l0,
                                ini=(J2000 + timedelta(seconds=float(at["observation_start_time"][0]))).isoformat(),
                                fim=(J2000 + timedelta(seconds=float(at["observation_end_time"][0]))).isoformat(),
                                nlin_disco=int(at["number_of_lines"][0]))
                dn = f["image_pixel_values"][meta["lin0"] - 1:l1, meta["col0"] - 1:c1]
                out[b] = radiancia(dn, at)
                meta["coef_" + b] = [float(at["Teff_to_Tbb_c%d" % i][0]) for i in range(3)]
        except Exception as e:      # banda ausente nesta hora
            meta = meta or {}
            meta["erro_" + b] = str(e)[:200]
    if not out:
        return "nada"
    np.savez_compressed(dst, **out, meta=np.array(repr(meta)))
    return "ok %d bandas" % len(out)


def main():
    a = datetime.strptime(sys.argv[1], "%Y%m%d_%H%M"); b = datetime.strptime(sys.argv[2], "%Y%m%d_%H%M")
    os.makedirs(RAW, exist_ok=True)
    fs = fsspec.filesystem("https", block_size=2 ** 20)
    t = a
    while t <= b:
        print(t.strftime("%Y%m%d_%H%M"), recorte(t, fs), flush=True)
        t += timedelta(minutes=10)


if __name__ == "__main__":
    main()
