# -*- coding: utf-8 -*-
"""
Observacoes do Himawari-9 para JULGAR os experimentos de fisica (fisica_ens.sh), nao para o filter.

Mesmas regras do himawari_obs_seq.py dos ciclos (superobservacao de 5 x 5 pixels de 0,02 grau, paralaxe pela altura de
emissao, erro de 2 K em ceu claro e 6 K com nuvem, zenite < 75 graus), com duas diferencas:
  * janela de 25/08 22:00 a 26/08 03:00 UTC (os ciclos param em 00:40);
  * alem de B08, B09 e B13, as bandas B11 (8,6 um) e B15 (12,4 um), nas mesmas superobservacoes do B13 (so com nuvem,
    Tb13 < 250 K). As diferencas B11 - B13 e B13 - B15 sao sensiveis a fase e ao tamanho das particulas no topo:
    gelo tende a dar B11 - B13 maior (menos negativo) que agua, e particulas pequenas dao B13 - B15 maior
    (Strabala et al. 1994; Inoue 1987). Valem de noite, quando o T-re nao funciona.
Os arquivos tem outro nome (obs_fisica_himawari_<T>.npz) e vao para outra pasta, para nao entrar no filter por engano.
O fo_himawari ja aceita qualquer banda do AHI (o canal do RTTOV e a banda, 1-16); nao precisa recompilar.

Uso, na raiz do repositorio: python -I scripts/fisica_ens/obs_fisica_himawari.py <data/raw> <dir_saida>
"""
import glob
import os
import sys
from datetime import datetime, timedelta

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "tre_nepal"))
import ahi_hsd as hsd  # noqa: E402

DG, N = 0.02, 5
LAT, LON = np.arange(26.8, 30.2001, DG), np.arange(83.6, 88.8001, DG)    # a mesma grade aparente dos ciclos
T_NUVEM = 250.0
H_PICO = {"B08": 9.0, "B09": 7.5, "B11": 0.0, "B13": 0.0, "B15": 0.0}   # km
SO_NUVEM = ("B11", "B13", "B15")
ERRO_CLARO, ERRO_NUVEM = 2.0, 6.0
INI, FIM = datetime(2026, 8, 25, 22, 0), datetime(2026, 8, 26, 3, 0)


def arquivo(raw, t, b):
    a = glob.glob(os.path.join(raw, "*", "HS_H09_%s_%s_FLDK_R20_S0310.DAT.bz2" % (t.strftime("%Y%m%d_%H%M"), b)))
    return sorted(a)[0] if a else None


def grade(s, glat, glon):
    c, l = hsd.ll2cl(glat, glon, s["sub_lon"], s["cfac"], s["lfac"], s["coff"], s["loff"])
    i = np.rint(l).astype(int) - 1 - (s["lin0"] - 1); j = np.rint(c).astype(int) - 1
    ok = (i >= 0) & (i < s["tb"].shape[0]) & (j >= 0) & (j < s["tb"].shape[1])
    out = np.full(glat.shape, np.nan, np.float64)
    out[ok] = s["tb"][i[ok], j[ok]]
    out[out < 150] = np.nan
    return out


def blocos(tb):
    n0, n1 = tb.shape[0] // N, tb.shape[1] // N
    x = tb[:n0 * N, :n1 * N].reshape(n0, N, n1, N)
    ok = np.isfinite(x).all(axis=(1, 3))
    return np.where(ok, np.nanmean(x, axis=(1, 3)), np.nan)


def h_topo(tb13):
    return float(np.clip(5.8 + (273.15 - tb13) / 6.5, 0.0, 16.0))


def p_padrao(h_km):
    return 101325.0 * (1.0 - 2.25577e-5 * h_km * 1000.0) ** 5.25588


def geometria(lat, lon, sub_lon):
    S = np.array([hsd.H_SAT * np.cos(np.radians(sub_lon)), hsd.H_SAT * np.sin(np.radians(sub_lon)), 0.0])
    v = S - hsd._ecef(lat, lon)
    la, lo = np.radians(lat), np.radians(lon)
    up = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    le = np.array([-np.sin(lo), np.cos(lo), 0.0])
    no = np.array([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)])
    vu = v / np.linalg.norm(v)
    return float(np.degrees(np.arccos(vu @ up))), float((np.degrees(np.arctan2(vu @ le, vu @ no)) + 360) % 360)


def dart_tempo(t):
    d = t - datetime(1601, 1, 1)
    return d.seconds, d.days


def main():
    raw, saida = sys.argv[1:3]
    os.makedirs(saida, exist_ok=True)
    glat, glon = np.meshgrid(LAT, LON, indexing="ij")
    cut = lambda g: g[:(len(LAT) // N) * N, :(len(LON) // N) * N].reshape(len(LAT) // N, N, len(LON) // N, N).mean(axis=(1, 3))
    blat, blon = cut(glat), cut(glon)
    resumo = ["Observacoes para os experimentos de fisica (superobs 5x5 de 0,02 grau; B11, B13 e B15 so com nuvem)",
              "UTC        banda      n   Tb_media  Tb_min"]
    t = INI
    while t <= FIM:
        f13 = arquivo(raw, t, "B13")
        if not f13:
            resumo.append("%s  sem B13" % t.strftime("%d %H:%M")); t += timedelta(minutes=10); continue
        s13 = hsd.ler_segmento(f13); sub = s13["sub_lon"]
        b13 = blocos(grade(s13, glat, glon))
        obs = []
        for b in ("B08", "B09", "B11", "B13", "B15"):
            fb = arquivo(raw, t, b)
            if not fb:
                resumo.append("%s  %s  falta o arquivo" % (t.strftime("%d %H:%M"), b)); continue
            tb = b13 if b == "B13" else blocos(grade(hsd.ler_segmento(fb), glat, glon))
            vals = []
            for i, j in zip(*np.where(np.isfinite(tb) & np.isfinite(b13))):
                nuvem = b13[i, j] < T_NUVEM
                if b in SO_NUVEM and not nuvem:
                    continue
                h = max(H_PICO[b], h_topo(b13[i, j]) if nuvem else 0.0)
                la, lo = hsd.paralaxe(float(blat[i, j]), float(blon[i, j]), h, sub)
                ze, az = geometria(la, lo, sub)
                if ze > 75.0:
                    continue
                obs.append({"tb": float(tb[i, j]), "lat": la, "lon": lo, "p": p_padrao(h), "ze": ze, "az": az,
                            "canal": int(b[1:]), "erro": ERRO_NUVEM if nuvem else ERRO_CLARO, "nuvem": int(nuvem),
                            "caixa": i * 10000 + j})
                vals.append(tb[i, j])
            if vals:
                resumo.append("%s  %s  %6d   %6.1f  %6.1f" % (t.strftime("%d %H:%M"), b, len(vals), np.mean(vals), np.min(vals)))
        seg, dia = dart_tempo(t)
        chaves = ("tb", "lat", "lon", "p", "ze", "az", "canal", "erro", "nuvem", "caixa")
        np.savez(os.path.join(saida, "obs_fisica_himawari_%s.npz" % t.strftime("%Y%m%d%H%M")), segundos=seg, dias=dia,
                 **{k: np.array([o[k] for o in obs]) for k in chaves})
        t += timedelta(minutes=10)
    open(os.path.join(saida, "obs_fisica_resumo.txt"), "w", encoding="utf-8").write("\n".join(resumo) + "\n")
    print("\n".join(resumo))


if __name__ == "__main__":
    main()
