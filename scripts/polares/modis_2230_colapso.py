# -*- coding: utf-8 -*-
"""
Aqua MODIS de 26/08/2026 22:30 UTC (granulo noturno 22:30-22:35) sobre a fonte, dentro do 1o episodio do colapso da
bigorna (22:22-22:52). Unica visada de 1 km da noite; serve de referencia independente para os geoestacionarios
(Himawari, GK-2A, FY-2H, FY-4B GHI) a 2-5 km; foi ele que corrigiu a navegacao do GHI (modis_ghi_deslocamento.py).

Leitura: HDF4 pelo GDAL do OSGeo4W (gdal_translate para GeoTIFF em data/raw/modis_2230/tif, cache).
Bandas emissivas (radiancia -> Tb por Planck na onda central do Aqua): 20 (3,79), 27 (6,77), 29 (8,53), 31 (11,02),
32 (12,03), 33 (13,36) um. MYD06: fase IR, topo (altura, temperatura, pressao), emissividade, flag de nuvem
na alta troposfera/estratosfera (UTLS). MYD35: mascara.

Posicao verdadeira: o MYD03 geolocaliza no relevo; um topo a h km visto com zenite th e azimute do sensor phi aparece
deslocado (h - z) tan(th) na direcao oposta ao satelite. Para cada celula de 0,01 grau, iteramos h pela Tb de 11 um
no perfil do ERA5 (mesma rotina do colapso_fy_him.altura_iterada), buscamos o ponto aparente e interpolamos o swath
(triangulacao em km locais).

Saidas: data/processed/modis_2230/{modis_2230.json, modis_2230.txt, modis_2230_mapas.png}
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta

import numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from scipy.spatial import Delaunay

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "fengyun"))
import colapso_fy_him as C  # noqa: E402
est = C.est

GDAL = r"C:\OSGeo4W\bin"
DIR = r"C:\Users\haas\github\Himalaia_2026\data\raw\modis_2230"
CACHE = os.path.join(DIR, "tif")
SAIDA = os.path.join(C.RAIZ, "data", "processed", "modis_2230")
ARQ = {"03": "MYD03.A2026237.2230.061.2026238210032.hdf", "02": "MYD021KM.A2026237.2230.061.2026238211021.hdf",
       "06": "MYD06_L2.A2026237.2230.061.2026238213353.hdf", "35": "MYD35_L2.A2026237.2230.061.2026238211122.hdf"}
# ondas centrais efetivas do Aqua MODIS (um) e posicao em EV_1KM_Emissive (bandas 20-25, 27-36)
BANDAS = {"b20": (3.788, 0), "b27": (6.765, 6), "b29": (8.527, 8), "b31": (11.019, 10), "b32": (12.032, 11), "b33": (13.362, 12)}
TAI93 = datetime(1993, 1, 1) - timedelta(seconds=10)   # 10 segundos intercalados entre 1993 e 2017
RAIO_SWATH_KM = 140


def nome_sds(chave, grupo, var, geol=False):
    return 'HDF4_EOS:EOS_SWATH%s:"%s":%s:%s' % ("_GEOL" if geol else "", os.path.join(DIR, ARQ[chave]).replace("\\", "/"), grupo, var)


def ler(chave, grupo, var, geol=False):
    """(array cru, metadados) de um SDS; GeoTIFF em cache"""
    import rasterio
    os.makedirs(CACHE, exist_ok=True)
    s = nome_sds(chave, grupo, var, geol)
    f = os.path.join(CACHE, "%s_%s.tif" % (chave, var))
    if not os.path.exists(f):
        subprocess.run([os.path.join(GDAL, "gdal_translate.exe"), "-q", "-of", "GTiff", s, f], check=True,
                       stderr=subprocess.DEVNULL)
    md =json.loads(subprocess.run([os.path.join(GDAL, "gdalinfo.exe"), "-json", "-nogcp", s], capture_output=True,
                                   text=True).stdout).get("metadata", {}).get("", {})
    with rasterio.open(f) as r:
        a = r.read()
    return (a[0] if a.shape[0] == 1 else a), md


def escalar(a, md):
    """convencao MODIS L2: valor = scale * (cru - offset); fill -> nan"""
    a = a.astype(float)
    fill = md.get("_FillValue")
    if fill is not None:
        a[a == float(fill)] = np.nan
    return float(md.get("scale_factor", 1)) * (a - float(md.get("add_offset", 0)))


def planck_inv(rad, lam):
    c1, c2 = 1.191042e8, 1.4387752e4
    with np.errstate(invalid="ignore", divide="ignore"):
        return c2 / (lam * np.log(1 + c1 / (lam ** 5 * rad)))


def carregar():
    lat, _ = ler("03", "MODIS_Swath_Type_GEO", "Latitude", geol=True)
    lon, _ = ler("03", "MODIS_Swath_Type_GEO", "Longitude", geol=True)
    d = est.km(C.CENTRO[0], C.CENTRO[1], lat, lon)
    ii, jj = np.where(d < RAIO_SWATH_KM)
    sl = (slice(ii.min(), ii.max() + 1), slice(jj.min(), jj.max() + 1))
    S = {"lat": lat[sl], "lon": lon[sl], "linhas": (int(ii.min()), int(ii.max())), "colunas": (int(jj.min()), int(jj.max()))}
    for v in ("Height", "SensorZenith", "SensorAzimuth"):
        a, md = ler("03", "MODIS_Swath_Type_GEO", v)
        S[v] = escalar(a, md)[sl]
    ev, md = ler("02", "MODIS_SWATH_Type_L1B", "EV_1KM_Emissive")
    esc = [float(x) for x in md["radiance_scales"].split(",")]
    off = [float(x) for x in md["radiance_offsets"].split(",")]
    for b, (lam, k) in BANDAS.items():
        dn = ev[k][sl].astype(float)
        dn[dn > 32767] = np.nan
        S[b] = planck_inv(esc[k] * (dn - off[k]), lam)
    for v in ("Cloud_Phase_Infrared_1km", "cloud_top_height_1km", "cloud_top_temperature_1km", "cloud_top_pressure_1km",
              "cloud_emissivity_1km", "os_top_flag_1km", "cloud_top_method_1km"):
        a, md = ler("06", "mod06", v)
        S[v] = escalar(a, md)[sl] if v not in ("Cloud_Phase_Infrared_1km", "os_top_flag_1km", "cloud_top_method_1km") \
            else a.astype(float)[sl]
    cm, _ = ler("35", "mod35", "Cloud_Mask")
    b0 = cm[0][sl].astype(np.int16) & 0xFF
    S["nuvem35"] = np.where((b0 & 1) == 1, ((b0 >> 1) & 3).astype(float), np.nan)   # 0 nublado .. 3 limpo
    st, md = ler("06", "mod06", "Scan_Start_Time")
    # Scan_Start_Time e de 5 km (1 a cada 5 linhas); linha de 1 km -> linha de 5 km
    i0, j0 = np.unravel_index(np.argmin(d), d.shape)
    S["t_fonte"] = TAI93 + timedelta(seconds=float(escalar(st, md)[i0 // 5, min(j0 // 5, st.shape[1] - 1)]))
    S["zenite_fonte"] = float(escalar(*ler("03", "MODIS_Swath_Type_GEO", "SensorZenith"))[i0, j0])
    S["azimute_fonte"] = float(escalar(*ler("03", "MODIS_Swath_Type_GEO", "SensorAzimuth"))[i0, j0])
    S["pixel_fonte"] = (int(i0), int(j0))
    return S


def main():
    os.makedirs(SAIDA, exist_ok=True)
    S = carregar()
    print("passagem sobre a fonte: %s UTC, zenite %.1f, azimute do sensor %.1f, pixel (linha %d, coluna %d)" % (
        S["t_fonte"].strftime("%H:%M:%S"), S["zenite_fonte"], S["azimute_fonte"], *S["pixel_fonte"]), flush=True)
    la0, lo0 = C.CENTRO
    cx = 111.2 * np.cos(np.radians(la0))
    xs, ys = (S["lon"] - lo0) * cx, (S["lat"] - la0) * 111.2
    tri = Delaunay(np.c_[xs.ravel(), ys.ravel()])
    lin = lambda v: LinearNDInterpolator(tri, v.ravel())
    near = lambda v: NearestNDInterpolator(np.c_[xs.ravel(), ys.ravel()], v.ravel())
    F = {b: lin(S[b]) for b in BANDAS}
    cat = {v: near(S[v]) for v in ("Cloud_Phase_Infrared_1km", "os_top_flag_1km", "cloud_top_method_1km", "nuvem35")}
    cont = {v: lin(S[v]) for v in ("cloud_top_height_1km", "cloud_top_temperature_1km", "cloud_top_pressure_1km",
                                   "cloud_emissivity_1km")}
    th, ph = lin(np.radians(S["SensorZenith"])), lin(np.radians(S["SensorAzimuth"]))

    la = np.arange(C.BOX[1], C.BOX[0] - 1e-9, -C.DG); lo = np.arange(C.BOX[2], C.BOX[3] + 1e-9, C.DG)
    LO, LA = np.meshgrid(lo, la)
    Zdem = est.dem_em(LA, LO)
    X, Y = (LO - lo0) * cx, (LA - la0) * 111.2
    TH, PH = th(X, Y), ph(X, Y)

    def aparente(h):
        """ponto do relevo onde o MODIS ve um objeto a h km sobre (X, Y): 2 iteracoes na altura do chao aparente"""
        xa, ya = X.copy(), Y.copy()
        for _ in range(2):
            za = est.dem_em(la0 + ya / 111.2, lo0 + xa / cx)
            dd = np.maximum(h - za, 0) * np.tan(TH)
            xa, ya = X - dd * np.sin(PH), Y - dd * np.cos(PH)
        return xa, ya

    def amostrar(h, b="b31"):
        return F[b](*aparente(h))

    era = est.perfil_era5()
    pf = era[min(era, key=lambda k: abs((datetime.strptime(k, "%Y-%m-%dT%H:%M") - S["t_fonte"]).total_seconds()))]
    h, tb = C.altura_iterada(amostrar, Zdem, pf)
    xa, ya = aparente(h)
    T = {b: F[b](xa, ya) for b in BANDAS}
    T["b31"] = tb
    P = {v: f(xa, ya) for v, f in {**cat, **cont}.items()}
    # mesmo campo sem corrigir a paralaxe (posicao aparente), para mostrar o tamanho do deslocamento
    tb_sem = F["b31"](X, Y)

    d = est.km(la0, lo0, LA, LO)
    m_fonte, m_ent, m_tex = d <= 5, (d >= 15) & (d <= 40), d <= 10
    e = {"granulo": ARQ["02"], "hora_varredura_fonte": S["t_fonte"].strftime("%Y-%m-%d %H:%M:%S"),
         "zenite_sensor_fonte_graus": round(S["zenite_fonte"], 1), "azimute_sensor_fonte_graus": round(S["azimute_fonte"], 1),
         "pixel_fonte_linha_coluna": S["pixel_fonte"], "h_fonte_km": round(float(np.nanmean(h[m_fonte])), 2),
         "deslocamento_paralaxe_fonte_km": round(float(np.nanmean(np.maximum(h - Zdem, 0)[m_fonte] * np.tan(TH[m_fonte]))), 1)}
    C.estat(tb, m_fonte, m_ent, "tb", e)
    e["textura_10km_K"] = round(float(np.nanstd(tb[m_tex])), 2)
    C.estat(tb_sem, m_fonte, m_ent, "tb_sem_paralaxe", e)
    for p, (a, b) in C.PONTOS.items():
        i, j = np.unravel_index(np.argmin(est.km(a, b, LA, LO)), LA.shape)
        e["tb_" + p] = round(float(tb[i, j]), 2)
    C.estat(T["b20"] - tb, m_fonte, m_ent, "btd39", e)
    C.estat(tb - T["b32"], m_fonte, m_ent, "btd_split", e)
    C.estat(T["b29"] - tb, m_fonte, m_ent, "btd85_11", e)
    C.estat(T["b27"] - tb, m_fonte, m_ent, "vapor_menos_janela", e)
    C.estat(T["b33"] - tb, m_fonte, m_ent, "co2_menos_janela", e)
    # nucleo frio mais proximo: minimo de Tb11 num raio de 25 km
    m25 = d <= 25
    k = np.nanargmin(np.where(m25, tb, np.nan))
    i, j = np.unravel_index(k, tb.shape)
    e["nucleo_frio_25km"] = {"tb": round(float(tb[i, j]), 2), "lat": round(float(LA[i, j]), 3), "lon": round(float(LO[i, j]), 3),
                             "dist_fonte_km": round(float(d[i, j]), 1),
                             "rumo_da_fonte_graus": round(float(np.degrees(np.arctan2(X[i, j], Y[i, j])) % 360), 0)}
    fases = {0: "limpo", 1: "agua", 2: "gelo", 3: "mista", 6: "indeterminada"}
    for nome, m in (("fonte", m_fonte), ("entorno", m_ent)):
        v = P["Cloud_Phase_Infrared_1km"][m]
        e["fase_ir_" + nome] = {fases.get(int(c), str(int(c))): round(float(np.mean(v == c)), 3) for c in np.unique(v[np.isfinite(v)])}
        # os_top_flag_1km: 0 teste nao feito, 1 nuvem estratosferica nao indicada, 2 indicada (BTD banda 35 - banda 33 > 0,5 K)
        e["utls_indicada_frac_" + nome] = round(float(np.nanmean(P["os_top_flag_1km"][m] == 2)), 3)
        e["nublado_myd35_frac_" + nome] = round(float(np.nanmean(P["nuvem35"][m] == 0)), 3)
        for v in ("cloud_top_height_1km", "cloud_top_temperature_1km", "cloud_top_pressure_1km", "cloud_emissivity_1km"):
            e[v + "_" + nome] = round(float(np.nanmean(P[v][m])), 3)
    # geoestacionarios interpolados na hora do MODIS (serie do colapso_fy_him)
    serie = json.load(open(os.path.join(C.SAIDA, "colapso_fy_him.json"), encoding="utf-8"))["imagens"]
    x0 = S["t_fonte"].timestamp()
    geo = {}
    for sat in ("Himawari", "GK-2A", "FY-2H", "GHI"):
        L = [s for s in serie if s["satelite"] == sat]
        tt = np.array([datetime.strptime(s["hora_varredura"], "%Y-%m-%d %H:%M:%S").timestamp() for s in L])
        if not len(L) or not (tt.min() <= x0 <= tt.max()):
            continue
        geo[sat] = {k2: round(float(np.interp(x0, tt, [s[k2] for s in L])), 2)
                    for k2 in ("tb_fonte_media", "tb_fonte_min", "tb_entorno_media", "textura_10km_K", "h_fonte_km")}
        geo[sat]["amostras_vizinhas"] = [s["hora_varredura"][11:] for s in L if abs(datetime.strptime(s["hora_varredura"], "%Y-%m-%d %H:%M:%S").timestamp() - x0) < 700]
    e["geoestacionarios_interp"] = geo
    # MODIS degradado a ~2 km e ~4 km (media movel), para separar resolucao de sinal
    from scipy import ndimage
    for res, s in (("2km", 2), ("4km", 4)):
        tbd = ndimage.uniform_filter(np.nan_to_num(tb, nan=np.nanmean(tb)), size=s)
        e["tb_fonte_media_" + res] = round(float(np.nanmean(tbd[m_fonte])), 2)
        e["tb_fonte_min_" + res] = round(float(np.nanmin(tbd[m_fonte])), 2)
        e["textura_10km_K_" + res] = round(float(np.nanstd(tbd[m_tex])), 2)
    json.dump(e, open(os.path.join(SAIDA, "modis_2230.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    txt = json.dumps(e, ensure_ascii=False, indent=1)
    open(os.path.join(SAIDA, "modis_2230.txt"), "w", encoding="utf-8").write(txt + "\n")
    print(txt)
    np.savez_compressed(os.path.join(SAIDA, "modis_2230_campos.npz"), LA=LA, LO=LO, Zdem=Zdem, h=h, tb31=tb, tb_sem=tb_sem,
                        **{"tb" + b[1:]: T[b] for b in BANDAS if b != "b31"},
                        fase=P["Cloud_Phase_Infrared_1km"], cth=P["cloud_top_height_1km"], t_fonte=str(S["t_fonte"]))
    figura(LA, LO, Zdem, tb, tb_sem, T, P, h, S["t_fonte"])


def figura(LA, LO, Zdem, tb, tb_sem, T, P, h, t):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, BoundaryNorm
    ext = [LO.min(), LO.max(), LA.min(), LA.max()]
    r5 = 5 / (111.2 * np.cos(np.radians(C.CENTRO[0])))
    # geoestacionarios mais proximos em posicao verdadeira
    era = est.perfil_era5()
    pf = era[min(era, key=lambda k: abs((datetime.strptime(k, "%Y-%m-%dT%H:%M") - t).total_seconds()))]
    tn = datetime(2026, 8, 25, 22, 30)
    him = C.Him(tn)
    _, tb_him = C.altura_iterada(lambda z: him.amostra(LA, LO, z, "B13"), Zdem, pf)
    import glob
    gh = sorted(glob.glob(os.path.join(C.GHI_DIR, "*_FDI-_*_20260825223[0-9]00_*.HDF")))
    quadros = [("MODIS 11 um, posicao verdadeira\n%s UTC (1 km)" % t.strftime("%H:%M:%S"), tb, "Greys", 205, 270, "K"),
               ("MODIS 11 um sem corrigir paralaxe", tb_sem, "Greys", 205, 270, "K"),
               ("Himawari B13 %s (2 km)" % him.t.strftime("%H:%M:%S"), tb_him, "Greys", 205, 270, "K")]
    if gh:
        g = C.GHI(gh[0])
        _, tb_g = C.altura_iterada(lambda z: g.amostra(LA, LO, z), Zdem, pf)
        quadros.append(("FY-4B GHI 11,4 um %s (2 km)" % g.t.strftime("%H:%M:%S"), tb_g, "Greys", 205, 270, "K"))
    quadros += [("MODIS 11 - 12 um (split)", tb - T["b32"], "RdBu_r", -3, 3, "K"),
                ("MODIS 8,5 - 11 um (fase)", T["b29"] - tb, "RdBu_r", -3, 3, "K"),
                ("MODIS 6,7 - 11 um (vapor)", T["b27"] - tb, "RdBu_r", -6, 6, "K"),
                ("MYD06 fase IR 1 km", P["Cloud_Phase_Infrared_1km"], None, None, None, "")]
    fig, ax = plt.subplots(2, 4, figsize=(17, 8.8))
    for a, (tit, campo, cmap, v0, v1, un) in zip(ax.flat, quadros):
        if cmap is None:
            cm = ListedColormap(["#ffffff", "#2f6fba", "#e8e8e8", "#e0a030", "#999999"])
            nm = BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5, 6.5], cm.N)
            im = a.imshow(campo, extent=ext, cmap=cm, norm=nm, aspect="auto", interpolation="nearest")
            cb = fig.colorbar(im, ax=a, shrink=0.8, ticks=[0, 1, 2, 3, 5])
            cb.ax.set_yticklabels(["limpo", "agua", "gelo", "mista", "indet."], fontsize=7)
        else:
            im = a.imshow(campo, extent=ext, cmap=cmap, vmin=v0, vmax=v1, aspect="auto")
            fig.colorbar(im, ax=a, shrink=0.8, label=un)
        a.contour(LO[0], LA[:, 0], Zdem, [5, 6.5], colors="#bc4c00", linewidths=0.6)
        a.add_patch(plt.Circle((C.CENTRO[1], C.CENTRO[0]), r5, fill=False, color="#cf222e", lw=1.2))
        for p, (pa, po) in C.PONTOS.items():
            a.plot(po, pa, "+", color="#cf222e", ms=5)
        a.set_title(tit, fontsize=9)
        a.tick_params(labelsize=7)
    fig.suptitle("Colapso da bigorna, 1o episodio (22:22-22:52 UTC): Aqua MODIS 1 km contra os geoestacionarios. "
                 "Circulo = fonte (5 km); contornos = 5 e 6,5 km de relevo", fontsize=10)
    out = os.path.join(SAIDA, "modis_2230_mapas.png")
    fig.savefig(out, dpi=95, bbox_inches="tight")
    print(out)


if __name__ == "__main__":
    main()
