# -*- coding: utf-8 -*-
"""
Recorte de um wrfinput_d02 de saida dos experimentos de fisica: so a caixa de RAIO_KM em volta do sitio, em float32
comprimido, com tudo o que precisa para as massas sobre o sitio (agua super-resfriada, graupel, granizo), a temperatura
de glaciacao dos topos e um futuro operador de satelite na caixa. O original (~0,5 GB) pode ser apagado depois.

  python3 recorta_sitio.py <dir_saida> <wrfinput_d02_AAAA-MM-DD_HH:MM:SS> [...]
Grava <dir_saida>/<AAAA-MM-DD_HHMM>.npz e confere a releitura antes de terminar.
"""
import os
import sys

import numpy as np
from scipy.io import netcdf_file

SITIO = (28.271, 85.515)
RAIO_KM = 60.0
V3 = ("MU", "MUB", "THM", "T", "P", "PB", "PH", "PHB", "QVAPOR", "QCLOUD", "QRAIN", "QICE", "QSNOW", "QGRAUP", "QHAIL",
      "QNCLOUD", "QNRAIN", "QNICE", "QNSNOW", "QNGRAUPEL", "QNHAIL", "QVGRAUPEL", "QVHAIL", "QNCCN", "W", "PSFC", "HGT")
V1 = ("ZNU", "DNW", "P_TOP")


def recorta(arq, saida):
    f = netcdf_file(arq, "r", mmap=False)
    lat = np.array(f.variables["XLAT"][0]); lon = np.array(f.variables["XLONG"][0])
    dist = np.hypot((lon - SITIO[1]) * 111.195 * np.cos(np.radians(SITIO[0])), (lat - SITIO[0]) * 111.195)
    jj, ii = np.where(dist <= RAIO_KM)
    j0, j1, i0, i1 = jj.min(), jj.max() + 1, ii.min(), ii.max() + 1
    out = {"XLAT": lat[j0:j1, i0:i1].astype(np.float32), "XLONG": lon[j0:j1, i0:i1].astype(np.float32),
           "caixa": np.array([j0, j1, i0, i1]), "DX": np.array(float(f.DX))}
    for n in V1:
        if n in f.variables:
            out[n] = np.array(f.variables[n][0], dtype=np.float64)
    for n in V3:
        if n not in f.variables:
            continue
        v = f.variables[n]
        a = np.array(v[0])
        dims = v.dimensions[1:]
        # a ultima e a penultima dimensao sao sempre (sul-norte, oeste-leste), com ou sem estagger vertical
        if dims[-1].startswith("west_east") and dims[-2].startswith("south_north"):
            a = a[..., j0:j1, i0:i1]
        out[n] = a.astype(np.float32)
    f.close()
    nome = os.path.basename(arq)[len("wrfinput_d02_"):][:16].replace(":", "")    # AAAA-MM-DD_HHMM, sem ':'
    destino = os.path.join(saida, nome + ".npz")
    np.savez_compressed(destino, **out)
    z = np.load(destino)
    for n in ("QCLOUD", "QGRAUP", "PH"):
        if n in out and not np.array_equal(z[n], out[n]):
            sys.exit("releitura diferente em %s (%s)" % (destino, n))
    return destino, len(out)


def main():
    saida = sys.argv[1]
    os.makedirs(saida, exist_ok=True)
    for arq in sys.argv[2:]:
        d, n = recorta(arq, saida)
        print("%s -> %s (%d campos, %.1f MB)" % (arq, d, n, os.path.getsize(d) / 1e6))


if __name__ == "__main__":
    main()
