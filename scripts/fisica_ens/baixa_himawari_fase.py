# -*- coding: utf-8 -*-
"""
Baixa do bucket publico da NOAA (noaa-himawari9) o segmento S03 (S0310, 2 km) das bandas do AHI usadas nos
experimentos de fisica, de 25/08 22:00 a 26/08 03:00 UTC, a cada 10 min:
  B08, B09, B13 (as do filter, que faltam depois de 01:00) e B11 (8,6 um) e B15 (12,4 um), sensiveis a fase no topo.
Arquivos ja presentes em qualquer pasta de data/raw/ nao sao baixados de novo.
Uso, na raiz do repositorio: python -I scripts/fisica_ens/baixa_himawari_fase.py
"""
import glob
import os
import urllib.request
from datetime import datetime, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(os.path.dirname(os.path.dirname(AQUI)), "data", "raw")
DST = os.path.join(RAW, "himawari_fase")
BUCKET = "https://noaa-himawari9.s3.amazonaws.com"
BANDAS = ("B08", "B09", "B11", "B13", "B15")
INI, FIM = datetime(2026, 8, 25, 22, 0), datetime(2026, 8, 26, 3, 0)


def main():
    os.makedirs(DST, exist_ok=True)
    novos = ja = falhas = 0
    t = INI
    while t <= FIM:
        for b in BANDAS:
            nome = "HS_H09_%s_%s_FLDK_R20_S0310.DAT.bz2" % (t.strftime("%Y%m%d_%H%M"), b)
            if glob.glob(os.path.join(RAW, "*", nome)):
                ja += 1
                continue
            dst = os.path.join(DST, nome)
            url = "%s/AHI-L1b-FLDK/%s/%s" % (BUCKET, t.strftime("%Y/%m/%d/%H%M"), nome)
            try:
                urllib.request.urlretrieve(url, dst + ".part")
                os.replace(dst + ".part", dst)
                novos += 1
            except Exception as e:                       # noqa: BLE001
                falhas += 1
                print("falhou %s: %s" % (nome, e))
                if os.path.exists(dst + ".part"):
                    os.remove(dst + ".part")
        t += timedelta(minutes=10)
    print("baixados %d, ja existiam %d, falhas %d, em %s" % (novos, ja, falhas, DST))


if __name__ == "__main__":
    main()
