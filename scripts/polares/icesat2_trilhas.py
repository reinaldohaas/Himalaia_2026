# -*- coding: utf-8 -*-
"""
ICESat-2 sobre a ruptura do Tsangbu Ri (A), o deposito e o 2o deslizamento (C): onde cada feixe passou e o que mediu,
antes e depois de 26/08/2026.

* ATL06 (h_li, segmentos de 40 m, atl06_quality_summary == 0) e ATL08 (h_te_best_fit, terreno em 100 m) de
  data/raw/icesat2/ (icesat2_baixar.py). Alturas elipsoidais WGS84 -> ortometricas com o geoide EGM2008 que o proprio
  ATL06 traz (dem/geoid_h, interpolado no ATL08), e comparadas com o Copernicus GLO-30 (EGM2008):
  dh = h_ICESat-2 - GLO-30.
* Zonas: mascaras do Sentinel-2 de cicatriz_e_lago.py (deposito; perda de neve/gelo junto da cicatriz), distancia a
  A, a C e a linha da cicatriz de Adhikari et al. (Fig. 2). Terreno "estavel": fora do deposito e a mais de 1 km de
  A, C e da cicatriz.
* Nuvem: um segmento cuja altura fica mais de 100 m acima do GLO-30 e marcado como nuvem/ruido e sai das medianas
  (o ruido do GLO-30 em encosta e de dezenas de m; mais que isso e retorno de nuvem). A contagem fica na saida.
Saidas: data/processed/icesat2/icesat2_trilhas.json, .txt e icesat2_trilhas.png.
"""
import glob
import json
import os
import re
from datetime import datetime, timedelta

import h5py
import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.transform import Affine
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator, RegularGridInterpolator

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
DADOS = r"C:\Users\haas\github\Himalaia_2026\data\raw\icesat2"
DEM = r"C:\Users\haas\github\Himalaia_2026\data\raw\neve_erosao\dem\dem_glo30_himalaia_2026.tif"
MASC = os.path.join(RAIZ, "data", "processed", "cicatriz_lago", "mascaras.npz")
SAIDA = os.path.join(RAIZ, "data", "processed", "icesat2")
CAIXA = (28.15, 28.40, 85.40, 85.65)                    # S N O L
REGIAO = (27.90, 28.70, 85.10, 85.95)                   # S N O L, mapa regional das passagens
A = (28.292, 85.527)
C = (28.328, 85.480)
CICATRIZ = [(28.2830, 85.5225), (28.2870, 85.5300), (28.2950, 85.5300)]   # lat, lon (Adhikari et al., Fig. 2)
EVENTO = datetime(2026, 8, 26)
T0 = datetime(2018, 1, 1)                               # epoca do delta_time do ATLAS (GPS; 18 s de diferenca ignorados)
FEIXES = ["gt1l", "gt1r", "gt2l", "gt2r", "gt3l", "gt3r"]
NUVEM_M = 100.0
UTM = Transformer.from_crs("EPSG:4326", "EPSG:32645", always_xy=True)


def ler_dem():
    with rasterio.open(DEM) as r:
        z = r.read(1).astype(float)
        T = r.transform
        if r.nodata is not None:
            z[z == r.nodata] = np.nan
    lat = T.f + T.e * (np.arange(z.shape[0]) + 0.5)
    lon = T.c + T.a * (np.arange(z.shape[1]) + 0.5)
    return z, lat, lon, RegularGridInterpolator((lat[::-1], lon), z[::-1], bounds_error=False, fill_value=np.nan)


def ler_mascaras():
    z = np.load(MASC)
    T = Affine.from_gdal(*z["transform"])   # gravado na ordem do GDAL (c, a, b, f, d, e)
    inv = ~T

    def em(nome, x, y):
        c, l = inv * (x, y)
        c, l = np.floor(c).astype(int), np.floor(l).astype(int)
        m = z[nome]
        ok = (l >= 0) & (l < m.shape[0]) & (c >= 0) & (c < m.shape[1])
        out = np.zeros(x.shape, bool)
        out[ok] = m[l[ok], c[ok]]
        return out
    return em, z


def dist_ponto(x, y, p):
    px, py = UTM.transform(p[1], p[0])
    return np.hypot(x - px, y - py)


def dist_linha(x, y, pts):
    xy = [UTM.transform(lo, la) for la, lo in pts]
    d = np.full(x.shape, np.inf)
    for (x0, y0), (x1, y1) in zip(xy[:-1], xy[1:]):
        vx, vy = x1 - x0, y1 - y0
        t = np.clip(((x - x0) * vx + (y - y0) * vy) / (vx * vx + vy * vy), 0, 1)
        d = np.minimum(d, np.hypot(x - (x0 + t * vx), y - (y0 + t * vy)))
    return d


def ler_granulo(f, produto):
    out, perto = [], []
    with h5py.File(f, "r") as h:
        rgt = int(h["orbit_info/rgt"][0])
        ciclo = int(h["orbit_info/cycle_number"][0])
        orient = int(h["orbit_info/sc_orient"][0])      # 0: feixes l fortes; 1: feixes r fortes
        for b in FEIXES:
            g = "%s/%s" % (b, "land_ice_segments" if produto == "ATL06" else "land_segments")
            if g not in h:
                continue
            s = h[g]
            la, lo = s["latitude"][:], s["longitude"][:]
            # segmento do granulo inteiro mais perto de A (com ou sem altura valida), para as passagens fora da caixa
            x, y = UTM.transform(lo, la)
            d = dist_ponto(np.asarray(x), np.asarray(y), A)
            k = int(np.argmin(d))
            reg = (la > REGIAO[0]) & (la < REGIAO[1]) & (lo > REGIAO[2]) & (lo < REGIAO[3])
            perto.append({"feixe": b, "dist_min_A_km": round(float(d[k]) / 1000, 1), "lat": round(float(la[k]), 3),
                          "lon": round(float(lo[k]), 3), "_reg": (la[reg][::5], lo[reg][::5])})
            m = (la > CAIXA[0]) & (la < CAIXA[1]) & (lo > CAIXA[2]) & (lo < CAIXA[3])
            if not m.any():
                continue
            if produto == "ATL06":
                hh = s["h_li"][:][m].astype(float)
                ok = s["atl06_quality_summary"][:][m] == 0
                sig = s["h_li_sigma"][:][m].astype(float)
                geo = s["dem/geoid_h"][:][m].astype(float)
                nuv = s["geophysical/cloud_flg_atm"][:][m]
            else:
                hh = s["terrain/h_te_best_fit"][:][m].astype(float)
                sig = s["terrain/h_te_uncertainty"][:][m].astype(float)
                ok = hh < 1e30
                geo = np.full(hh.shape, np.nan)
                nuv = s["cloud_flag_atm"][:][m]
            hh[~ok] = np.nan
            forte = (b.endswith("l") and orient == 0) or (b.endswith("r") and orient == 1)
            dt = s["delta_time"][:][m]
            out.append({"feixe": b, "forte": bool(forte), "lat": la[m], "lon": lo[m], "h": hh, "sigma": sig, "geoide": geo,
                        "nuvem_atm": nuv, "t": T0 + timedelta(seconds=float(np.nanmedian(dt)))})
    return rgt, ciclo, out, perto


def main():
    os.makedirs(SAIDA, exist_ok=True)
    zdem, dlat, dlon, idem = ler_dem()
    em, M = ler_mascaras()
    # geoide EGM2008 (do ATL06) interpolado para todo ponto
    pts, vals = [], []
    granulos, passagens = {}, []
    for p in ("ATL06", "ATL08"):
        for f in sorted(glob.glob(os.path.join(DADOS, p, "%s_*.h5" % p))):
            rgt, ciclo, bs, perto = ler_granulo(f, p)
            granulos[(p, os.path.basename(f))] = (rgt, ciclo, bs)
            if p == "ATL06":
                data = datetime.strptime(re.search(r"_(\d{14})_", os.path.basename(f)).group(1), "%Y%m%d%H%M%S")
                pp = min(perto, key=lambda q: q["dist_min_A_km"]) if perto else None
                passagens.append({"granulo": os.path.basename(f), "data": data.strftime("%Y-%m-%d %H:%M"), "rgt": rgt,
                                  "ciclo": ciclo, "pos_evento": data >= EVENTO, "feixes_na_caixa": len(bs),
                                  "feixe_mais_perto_de_A": pp, "todos": perto})
            if p == "ATL06":
                for b in bs:
                    v = np.isfinite(b["geoide"]) & (np.abs(b["geoide"]) < 200)
                    pts.append(np.c_[b["lat"][v], b["lon"][v]]); vals.append(b["geoide"][v])
    P, V = np.concatenate(pts), np.concatenate(vals)
    gl, gn = LinearNDInterpolator(P, V), NearestNDInterpolator(P, V)

    def geoide(la, lo):
        g = gl(la, lo)
        return np.where(np.isfinite(g), g, gn(la, lo))

    linhas, res = [], []
    tracos = []
    for (p, nome), (rgt, ciclo, bs) in sorted(granulos.items(), key=lambda kv: kv[0][1].split("_")[1] + kv[0][0]):
        data = datetime.strptime(re.search(r"_(\d{14})_", nome).group(1), "%Y%m%d%H%M%S")
        for b in bs:
            x, y = UTM.transform(b["lon"], b["lat"])
            x, y = np.asarray(x), np.asarray(y)
            ho = b["h"] - geoide(b["lat"], b["lon"])
            zd = idem(np.c_[b["lat"], b["lon"]])
            dh = ho - zd
            nuvem = dh > NUVEM_M
            val = np.isfinite(dh) & ~nuvem
            dA, dC, dK = dist_ponto(x, y, A), dist_ponto(x, y, C), dist_linha(x, y, CICATRIZ)
            dep, perda = em("deposito", x, y), em("perda", x, y)
            estavel = ~dep & (dA > 1000) & (dC > 1000) & (dK > 1000)

            def med(m):
                m = m & val
                return [int(m.sum()), round(float(np.median(dh[m])), 2) if m.any() else None,
                        round(float(1.4826 * np.median(np.abs(dh[m] - np.median(dh[m])))), 2) if m.sum() > 2 else None]
            r = {"produto": p, "granulo": nome, "data": data.strftime("%Y-%m-%d %H:%M"), "rgt": rgt, "ciclo": ciclo,
                 "pos_evento": data >= EVENTO, "feixe": b["feixe"], "forte": b["forte"],
                 "n_caixa": int(len(dh)), "n_validos": int(val.sum()), "n_nuvem_acima_100m": int(nuvem.sum()),
                 "n_sem_altura": int((~np.isfinite(dh)).sum()),
                 "dist_min_A_m": round(float(dA.min())), "dist_min_C_m": round(float(dC.min())),
                 "dist_min_cicatriz_m": round(float(dK.min())),
                 "lon_media": round(float(np.mean(b["lon"])), 4),
                 "estavel_n_med_dh_nmad": med(estavel), "deposito_n_med_dh_nmad": med(dep),
                 "perda_neve_n_med_dh_nmad": med(perda), "ate_500m_cicatriz_n_med_dh_nmad": med(dK <= 500),
                 "ate_500m_C_n_med_dh_nmad": med(dC <= 500)}
            res.append(r)
            tracos.append({"p": p, "data": data, "pos": data >= EVENTO, "rgt": rgt, "forte": b["forte"], "feixe": b["feixe"],
                           "lat": b["lat"], "lon": b["lon"], "ho": ho, "zd": zd, "dh": dh, "val": val, "dep": dep, "dK": dK,
                           "dC": dC})
            linhas.append("%s %s %s rgt%04d c%02d %-4s %s n=%4d val=%4d nuv=%3d | A %5.0f C %5.0f cic %5.0f m | "
                          "estavel %s | deposito %s | cicatriz<=500 %s | C<=500 %s"
                          % (p, r["data"], "POS" if r["pos_evento"] else "pre", rgt, ciclo, b["feixe"], "F" if b["forte"] else "f",
                             r["n_caixa"], r["n_validos"], r["n_nuvem_acima_100m"], r["dist_min_A_m"], r["dist_min_C_m"],
                             r["dist_min_cicatriz_m"], r["estavel_n_med_dh_nmad"], r["deposito_n_med_dh_nmad"],
                             r["ate_500m_cicatriz_n_med_dh_nmad"], r["ate_500m_C_n_med_dh_nmad"]))
    out = {"fonte": "NSIDC ATL06/ATL08 v007; GLO-30 (EGM2008); mascaras S2 de cicatriz_e_lago.py",
           "nota": "dh = h_ICESat-2 (ortometrica, EGM2008 do ATL06) - GLO-30; medianas sem os segmentos > %d m acima do GLO-30"
                   % NUVEM_M, "passagens_atl06": passagens, "feixes": res}
    cab = ["Passagens ATL06 (segmento mais perto de A no granulo inteiro, com ou sem altura valida):"]
    for q in passagens:
        pp = q["feixe_mais_perto_de_A"] or {}
        cab.append("  %s %s rgt%04d c%02d feixes na caixa %d | mais perto de A: %s %s km em (%s, %s)"
                   % (q["data"], "POS" if q["pos_evento"] else "pre", q["rgt"], q["ciclo"], q["feixes_na_caixa"],
                      pp.get("feixe"), pp.get("dist_min_A_km"), pp.get("lat"), pp.get("lon")))
    linhas = cab + ["", "Feixes na caixa (n, mediana de dh, NMAD em m):"] + linhas
    for q in passagens:
        q["todos_sem_pontos"] = [{k: v for k, v in b.items() if k != "_reg"} for b in q["todos"]]
        if q["feixe_mais_perto_de_A"]:
            q["feixe_mais_perto_de_A"] = {k: v for k, v in q["feixe_mais_perto_de_A"].items() if k != "_reg"}
    out["passagens_atl06"] = [{k: v for k, v in q.items() if k != "todos"} for q in passagens]
    json.dump(out, open(os.path.join(SAIDA, "icesat2_trilhas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(SAIDA, "icesat2_trilhas.txt"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
    print("\n".join(linhas))
    figura(tracos, zdem, dlat, dlon, M, passagens)


def figura(tracos, zdem, dlat, dlon, M, passagens):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(16, 9.5))
    # (1) mapa da caixa: feixes ATL08 sobre relevo, deposito e cicatriz
    ax = fig.add_axes([0.03, 0.07, 0.40, 0.86])
    gy, gx = np.gradient(zdem)
    som = np.clip(0.5 + 0.5 * (-gx + gy) / (np.hypot(gx, gy) + 1e-6) * np.tanh(np.hypot(gx, gy) / 15), 0, 1)
    ax.imshow(som, extent=[dlon[0], dlon[-1], dlat[-1], dlat[0]], cmap="gray", vmin=0, vmax=1)
    cs = ax.contour(dlon, dlat, zdem, levels=np.arange(1000, 7000, 500), colors="k", linewidths=0.3, alpha=0.5)
    ax.clabel(cs, fontsize=5, fmt="%d")
    T = Affine.from_gdal(*M["transform"])
    ny, nx = M["deposito"].shape
    xx, yy = np.meshgrid(np.arange(nx) + 0.5, np.arange(ny) + 0.5)
    X, Y = T * (xx, yy)
    lo, la = Transformer.from_crs("EPSG:32645", "EPSG:4326", always_xy=True).transform(X, Y)
    ax.contourf(lo, la, M["deposito"].astype(float), levels=[0.5, 1.5], colors=["orange"], alpha=0.45)
    ax.contourf(lo, la, M["perda"].astype(float), levels=[0.5, 1.5], colors=["magenta"], alpha=0.6)
    cores = {218: "tab:green", 927: "tab:blue", 1163: "tab:purple"}
    for t in tracos:
        if t["p"] != "ATL08":
            continue
        ax.plot(t["lon"], t["lat"], ".", ms=1.4 if t["forte"] else 0.7, color=cores.get(t["rgt"], "0.6"), zorder=2)
    for rgt, c in cores.items():
        ax.plot([], [], ".", color=c, ms=6, label="trilha %04d (antes do evento)" % rgt)
    for ax_ in (ax,):
        ax_.plot(A[1], A[0], "k*", ms=12, mfc="yellow", zorder=5)
        ax_.annotate("A", (A[1], A[0]), xytext=(4, 4), textcoords="offset points")
        ax_.plot(C[1], C[0], "k*", ms=12, mfc="cyan", zorder=5)
        ax_.annotate("C", (C[1], C[0]), xytext=(4, 4), textcoords="offset points")
    ax.plot([p[1] for p in CICATRIZ], [p[0] for p in CICATRIZ], "m-", lw=2, zorder=5)
    ax.set_xlim(CAIXA[2], CAIXA[3]); ax.set_ylim(CAIXA[0], CAIXA[1]); ax.set_aspect(1 / np.cos(np.radians(28.28)))
    ax.legend(fontsize=7, loc="lower left")
    ax.set_title("ICESat-2 ATL08 com terreno valido, jun/2025 a set/2026 (nenhum depois de 26/08 nesta caixa)\n"
                 "laranja = deposito (S2), magenta = perda de neve/gelo; linha magenta = cicatriz (Adhikari et al.)",
                 fontsize=8)
    # (2) mapa regional: onde passaram os feixes das passagens depois do evento
    a2 = fig.add_axes([0.47, 0.42, 0.25, 0.52])
    for q in passagens:
        for b in q["todos"]:
            la_, lo_ = b["_reg"]
            if q["pos_evento"]:
                a2.plot(lo_, la_, ".", ms=1.2, color="red" if q["data"].startswith("2026-08-29") else "darkorange", zorder=3)
            else:
                a2.plot(lo_, la_, ".", ms=0.4, color="0.75", zorder=1)
    a2.plot([], [], ".", c="red", ms=6, label="29/08/2026, trilha 1163")
    a2.plot([], [], ".", c="darkorange", ms=6, label="11/09/2026, trilha 1369")
    a2.plot([], [], ".", c="0.75", ms=6, label="antes do evento")
    a2.add_patch(plt.Rectangle((CAIXA[2], CAIXA[0]), CAIXA[3] - CAIXA[2], CAIXA[1] - CAIXA[0], fill=False, ec="k", lw=0.8))
    a2.plot(A[1], A[0], "k*", ms=10, mfc="yellow", zorder=5)
    a2.plot(C[1], C[0], "k*", ms=10, mfc="cyan", zorder=5)
    a2.set_xlim(REGIAO[2], REGIAO[3]); a2.set_ylim(REGIAO[0], REGIAO[1]); a2.set_aspect(1 / np.cos(np.radians(28.28)))
    a2.tick_params(labelsize=6)
    a2.legend(fontsize=6, loc="lower left")
    a2.set_title("Passagens depois do evento (ATL06, segmentos com altura)", fontsize=8)
    # (3) perfis de base sobre o deposito: trilha 0927 (fev e mai/2026), ATL06 contra GLO-30
    a3 = fig.add_axes([0.77, 0.42, 0.21, 0.52])
    a4 = fig.add_axes([0.47, 0.07, 0.51, 0.27])
    for t in tracos:
        if t["p"] == "ATL06" and t["dep"].any() and t["val"].any():
            rot = "%s %04d %s" % (t["data"].strftime("%d/%m/%y"), t["rgt"], t["feixe"])
            a3.plot(t["lon"][t["val"]], t["lat"][t["val"]], ".", ms=1.5, label=rot)
            l, = a4.plot(t["lat"][t["val"]], t["dh"][t["val"]], ".", ms=2.5, label=rot)
            dv = t["val"] & t["dep"]
            a4.plot(t["lat"][dv], t["dh"][dv], "o", mfc="none", mec=l.get_color(), ms=5)
    a3.contourf(lo, la, M["deposito"].astype(float), levels=[0.5, 1.5], colors=["orange"], alpha=0.45)
    a3.plot(C[1], C[0], "k*", ms=10, mfc="cyan")
    a3.set_xlim(85.43, 85.57); a3.set_ylim(28.26, 28.37); a3.plot(A[1], A[0], "k*", ms=10, mfc="yellow"); a3.set_aspect(1 / np.cos(np.radians(28.28)))
    a3.tick_params(labelsize=6); a3.legend(fontsize=5, loc="upper right")
    a3.set_title("Feixes ATL06 que cruzam o deposito", fontsize=8)
    a4.axhline(0, c="k", lw=0.6)
    a4.set_ylim(-60, 60); a4.set_xlabel("latitude", fontsize=7); a4.set_ylabel("ATL06 - GLO-30 (m)", fontsize=7)
    a4.tick_params(labelsize=6); a4.legend(fontsize=5, ncol=4, loc="upper left")
    a4.set_title("Linha de base antes do evento: ATL06 - GLO-30 ao longo dos feixes (circulos = dentro do deposito)", fontsize=8)
    fig.savefig(os.path.join(SAIDA, "icesat2_trilhas.png"), dpi=150)


if __name__ == "__main__":
    main()
