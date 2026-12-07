# -*- coding: utf-8 -*-
"""
IMERG V07 Late (0,1 grau, 30 min) de 25/08 03:00 a 26/08 03:00 UTC na caixa do gelo2d (84,9-86,2 E; 27,7-28,9 N), por
OPeNDAP em texto (poucos kB por horario). Token lido por earthdata_chave.py, sem imprimir; certificado TLS verificado.
Saida: data/processed/chuva_noite/imerg_noite.npz (mm por meia hora [t, lon, lat], centros das celulas, qualidade).
  python imerg_noite.py
"""
import datetime as dt, os, re, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, "..", "polares"))
from earthdata_chave import sessao
OUT = os.path.join(AQUI, "..", "..", "data", "processed", "chuva_noite"); os.makedirs(OUT, exist_ok=True)
I0, I1, J0, J1 = 2649, 2661, 1177, 1188
B = "https://gpm1.gesdisc.eosdis.nasa.gov/opendap/GPM_L3/GPM_3IMERGHHL.07/%d/%03d/3B-HHR-L.MS.MRG.3IMERG.%s-S%s00-E%s59.%04d.V07C.HDF5"
s = sessao(); P, H = [], []
for k in range(48):
    t = dt.datetime(2026, 8, 25, 3) + dt.timedelta(minutes=30 * k); e = t + dt.timedelta(minutes=29)
    u = B % (t.year, t.timetuple().tm_yday, t.strftime("%Y%m%d"), t.strftime("%H%M"), e.strftime("%H%M"), t.hour * 60 + t.minute)
    q = u + ".ascii?precipitation%%5B0%%5D%%5B%d:%d%%5D%%5B%d:%d%%5D" % (I0, I1, J0, J1)
    for n in range(3):
        r = s.get(q, timeout=120)
        if r.status_code == 200: break
        time.sleep(5)
    if r.status_code != 200: print(t, "FALHA", r.status_code); raise SystemExit(1)
    v = [[float(x) for x in l.split(",")[1:]] for l in r.text.splitlines() if re.match(r".*precipitation.*\]\[?.*,", l) and "[" in l and len(l.split(",")) == J1 - J0 + 2]
    a = np.array(v); assert a.shape == (I1 - I0 + 1, J1 - J0 + 1), a.shape
    P.append(np.where(a < 0, np.nan, a * 0.5)); H.append(t.strftime("%Y-%m-%d_%H:%M"))
lon = -180 + 0.1 * (np.arange(I0, I1 + 1) + 0.5); lat = -90 + 0.1 * (np.arange(J0, J1 + 1) + 0.5)
np.savez_compressed(os.path.join(OUT, "imerg_noite.npz"), mm=np.array(P, "f4"), hora=np.array(H), lon=lon, lat=lat)
print("ok", np.array(P).shape, "nan", int(np.isnan(P).sum()))
