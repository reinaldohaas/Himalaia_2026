# -*- coding: utf-8 -*-
"""
O colapso da bigorna sobre a fonte (25/08 21:30 a 26/08 02:00 UTC) visto por tres satelites juntos: FY-2H (79 E,
zenite de 33 graus em A, pixel IR de 5 km, a cada 30 min), Himawari-9 (140,7 E, 2 km, a cada 10 min) e GK-2A (128,2 E,
zenite de ~57 graus, 2 km, a cada 10 min; recortes de scripts/gk2a/gk2a_recorte.py). O GK-2A varre o Nepal ~20 s antes
do Himawari: nao acrescenta horarios, mas da uma segunda visada quase simultanea; a diferenca GK - Himawari na fonte,
comparada com a do entorno, aponta estrutura menor que o pixel ou dependente do angulo de visada. Quarta serie: FY-4B
GHI (105 E, zenite de ~39 graus, regiao REGX de 2 km, so o canal de 11,4 um no infravermelho), com uma imagem a cada
1-4 min (pedido NSMC C202612052135115357, data/raw/fy4b_ghi/); a navegacao tem um desvio fixo medido contra o Himawari
(GHI_DESVIO). Hipotese do pesquisador: nucleacao secundaria congela a agua super-resfriada, libera calor latente e produz
aquecimento e turbulencia num colapso rapido (< 5 min), talvez menor que um pixel.

O que o script faz:
  * Hora de varredura real do macico em cada imagem: FY-2H pela tabela NOMOBSTIME (~6 min 30 s a 6 min 50 s apos a
    hora nominal), Himawari pela hora nominal + 2 min 33 s (bloco 9 do HSD). Juntas, as duas series dao uma amostra a
    cada 4 a 10 min (:02:33, :06:4x, :12:33, :22:33, :32:33, :36:4x, :42:33, :52:33).
  * Posicao verdadeira: cada celula de uma grade de 0,01 grau e amostrada na posicao aparente de um topo na altura h,
    com h iterado pela "altura de Tb" do perfil ERA5 EDA (o topo e posto onde o perfil tem a Tb medida; no chao limpo,
    h = cota do DEM). A estereoscopia mostrou que, nas nuvens opacas, essa altura e a geometrica coincidem em +-0,5 km;
    de 00:00 a 02:00 a bigorna fina fica 1,3-1,6 km acima (ver sensibilidade +1,5 km no JSON).
  * FY-2H com a correcao de navegacao medida imagem a imagem na estereoscopia (estereo_resumo.json).
  * Regioes em torno do meio caminho entre A e o anfiteatro (28,28 N, 85,52 E): "fonte" = raio de 5 km (cobre A, a
    bacia do ponto do drone, o anfiteatro e o cume do Langtang Lirung, ~1 pixel do FY-2H); "entorno" = anel de 15-40 km.
  * Por imagem: Tb 10,4/10,8 um (media e minima na fonte, media no entorno), textura (desvio padrao em 10 km),
    BTD 3,9-10,8 (fase e tamanho de particula a noite), BTD 10,8-12 (nuvem fina) e vapor menos janela
    (6,7 ou 6,9 um menos 10,8 um; perto de 0 ou positivo = topo que fura ate a camada seca).
  * Concordancia entre os satelites: em cada hora do FY-2H, a Tb do Himawari interpolada no tempo entre os dois
    quadros que a cercam. A diferenca FY - Himawari na fonte, comparada com a do entorno, aponta mudanca rapida ou
    estrutura menor que o pixel (o FY-2H ve outro instante e por outro angulo).
Uso: python colapso_fy_him.py
Saidas em data/processed/colapso_fy_him/: colapso_fy_him.json, .txt, .png
"""
import glob
import json
import os
import sys
from datetime import datetime, timedelta

import numpy as np
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import estereo_fy2h_himawari as est  # noqa: E402
import fy2h_nom as fy  # noqa: E402
hsd = fy.hsd
sys.path.insert(0, os.path.join(AQUI, "..", "himawari"))
from nuvem_antes_c_multibanda import planck  # noqa: E402

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
RAW = est.DADOS
SAIDA = os.path.join(RAIZ, "data", "processed", "colapso_fy_him")
CENTRO = (28.28, 85.52)
PONTOS = {"A": (28.292, 85.527), "anfiteatro": (28.271, 85.515), "cume_LL": (28.256, 85.519)}
BOX = (27.85, 28.75, 85.05, 85.95)
DG = 0.01
INICIO, FIM = datetime(2026, 8, 25, 21, 30), datetime(2026, 8, 26, 2, 0)
HIM_DIRS = {"B13": ["himawari_10min", "himawari_b13", "himawari_colapso"], "B07": ["himawari_10min", "himawari_fase", "himawari_colapso"],
            "B15": ["himawari_fase", "himawari_colapso"], "B09": ["himawari_wv", "himawari_fase", "himawari_colapso"],
            "B08": ["himawari_wv", "himawari_fase", "himawari_colapso"]}
GK_DIR = os.path.join(RAW, "gk2a")
sys.path.insert(0, os.path.join(AQUI, "..", "gk2a"))
import gk2a_recorte as gkr  # noqa: E402
GK_CANAIS = {"B13": "ir105", "t39": "sw038", "t12": "ir123", "tvap": "wv069"}
GHI_DIR = os.path.join(RAW, "fy4b_ghi")
# grade nominal de 2 km do FY-4 (mesma formula do HSD; conferida com Navigation/ColumnNumber e LineNumber do GEO:
# o valor da formula e o indice 0-based da grade do disco)
GHI_NAV = dict(cfac=20466275, lfac=20466275, coff=2747.5, loff=2747.5)
# (linhas, colunas) somados a navegacao nominal. Medido em 06/12/2026 contra o Aqua MODIS de 1 km (22:34:17, MYD03
# geolocalizado no relevo), GHI de 22:33 e 22:34, 26,8-29,8 N x 83,2-87,8 E:
#   chao limpo (MODIS 11 um > 262 K / > 270 K, ~12-18 mil celulas, busca de 0,5 px): (-2,0, -3,5) / (-2,5, -4,0),
#   desvio padrao 3,0-3,5 K contra 4,7-5,4 K na navegacao nominal;
#   campo de nuvem na caixa do colapso (posicao verdadeira, MODIS degradado a 2 km, busca de 1 px): (-2, -2), r = 0,96.
# Controle: o Himawari B13 contra o mesmo chao do MODIS encaixa em (0, 0).
# O valor anterior, (-0,25, +6,0), medido em 05/12 contra o Himawari sobre "chao limpo" (Tb do Himawari > 262 K, com
# muito cirro fino visto a 55 graus de zenite) e numa busca que nao incluia colunas negativas, estava errado: contra o
# MODIS ele da desvio padrao de 8-9 K no chao e r = 0,59 na nuvem, e foi ele que criou o "aquecimento proprio" da fonte
# no GHI. Incerteza ~+-0,5 linha e +-1 coluna (~+-2 km). O arquivo diz "CMA/NSMC post-launch test".
GHI_DESVIO = (-2.25, -3.75)


def arq_him(t, banda):
    for d in HIM_DIRS[banda]:
        f = os.path.join(RAW, d, "HS_H09_%s_%s_FLDK_R20_S0310.DAT.bz2" % (t.strftime("%Y%m%d_%H%M"), banda))
        if os.path.exists(f):
            return f
    return None


def tb_39(rad, lam):
    """temperatura de brilho a partir da radiancia espectral do B07 (inversa de Planck na onda central)"""
    c1, c2 = 1.191042e8, 1.4387752e4          # W m-2 sr-1 um4 ; um K
    with np.errstate(invalid="ignore", divide="ignore"):
        return c2 / (lam * np.log(1 + c1 / (lam ** 5 * rad)))


class Him:
    def __init__(self, t):
        self.t_nom, self.t = t, t + est.HIM_ATRASO
        self.s = {}
        for b in HIM_DIRS:
            f = arq_him(t, b)
            if f:
                self.s[b] = hsd.ler_segmento(f)

    def amostra(self, LA, LO, Z, banda):
        s = self.s[banda]
        la, lo = est.aparente(LA, LO, Z, 0.0, s["sub_lon"])
        c, l = hsd.ll2cl(la, lo, s["sub_lon"], s["cfac"], s["lfac"], s["coff"], s["loff"])
        campo = s["tb"] if banda != "B07" else tb_39(s["rad"].astype(np.float64), s["lambda_um"])
        return ndimage.map_coordinates(np.asarray(campo, float), [l - s["lin0"], c - 1], order=1, cval=np.nan)


class FY:
    def __init__(self, hhmm, nav):
        self.arq = est.FY % hhmm
        self.d = fy.ler(self.arq, canais=("IR1", "IR2", "IR3", "IR4"))
        self.slat, self.slon = fy.subsatelite(self.arq)
        self.dl, self.dc = nav
        lp, cp = fy.ll2lc(CENTRO[0], CENTRO[1], self.d, self.dl, self.dc)
        self.t = fy.hora_pixel(self.d, lp, cp)

    def amostra(self, LA, LO, Z, canal):
        la, lo = est.aparente(LA, LO, Z, self.slat, self.slon)
        L, C = fy.ll2lc(la, lo, self.d, self.dl, self.dc)
        return ndimage.map_coordinates(self.d["tb"][canal], [L, C], order=1, cval=np.nan)


class GK:
    """recorte do GK-2A; hora de varredura da fonte interpolada linearmente na linha entre o inicio e o fim do disco"""
    def __init__(self, t):
        z = np.load(os.path.join(GK_DIR, "gk2a_%s.npz" % t.strftime("%Y%m%d_%H%M")))
        self.m = eval(str(z["meta"]))
        self.tb = {b: gkr.tb(z[b], b, self.m["coef_" + b]) for b in z.files if b != "meta"}
        m = self.m
        _, l = gkr.ll2cl(CENTRO[0], CENTRO[1], m["sub_lon"], m["cfac"], m["lfac"], m["coff"], m["loff"])
        ini, fim = datetime.fromisoformat(m["ini"]), datetime.fromisoformat(m["fim"])
        self.t = (ini + (fim - ini) * float((l - 1) / m["nlin_disco"])).replace(microsecond=0)

    def amostra(self, LA, LO, Z, banda):
        m = self.m
        la, lo = est.aparente(LA, LO, Z, 0.0, m["sub_lon"])
        c, l = gkr.ll2cl(la, lo, m["sub_lon"], m["cfac"], m["lfac"], m["coff"], m["loff"])
        return ndimage.map_coordinates(np.asarray(self.tb[banda], float), [l - m["lin0"], c - m["col0"]], order=1, cval=np.nan)


class GHI:
    """FY-4B GHI, regiao REGX de 2 km (so o canal 7, 11,4 um, no infravermelho). Tb pela tabela CALChannel07;
    hora de varredura da fonte pela NOMObsTime da linha que a contem."""
    def __init__(self, arq, desvio=None):
        import h5py
        with h5py.File(arq, "r") as h:
            dn = h["Data/NOMChannel07"][:].astype(np.int64)
            cal = h["Calibration/CALChannel07"][:].astype(np.float64)
            self.l0 = int(h.attrs["Begin Line Number"][0]) - 1
            self.c0 = int(h.attrs["Begin Pixel Number"][0]) - 1
            self.slon = float(h.attrs["NOMSubSatLon"][0])
            tobs = h["Data_Info/NOMObsTime"][:, 0]
        ok = (dn >= 0) & (dn < cal.size)
        tb = np.full(dn.shape, np.nan)
        tb[ok] = cal[dn[ok]]
        tb[(tb < 150) | (tb > 350)] = np.nan
        self.tb = {"t11": tb}
        self.dl, self.dc = GHI_DESVIO if desvio is None else desvio
        _, l = hsd.ll2cl(CENTRO[0], CENTRO[1], self.slon, **GHI_NAV)
        s = str(int(tobs[int(round(l - self.l0 + self.dl))]))
        self.t = datetime.strptime(s[:14], "%Y%m%d%H%M%S") + timedelta(milliseconds=int(s[14:17] or 0))
        self.t = self.t.replace(microsecond=0)

    def amostra(self, LA, LO, Z, canal="t11"):
        la, lo = est.aparente(LA, LO, Z, 0.0, self.slon)
        c, l = hsd.ll2cl(la, lo, self.slon, **GHI_NAV)
        return ndimage.map_coordinates(self.tb[canal], [l - self.l0 + self.dl, c - self.c0 + self.dc], order=1, cval=np.nan)


def arqs_ghi():
    out = []
    for f in sorted(glob.glob(os.path.join(GHI_DIR, "FY4B-_GHI---_N_REGX_1050E_L1-_FDI-_*.HDF"))):
        tn = datetime.strptime(os.path.basename(f).split("_")[9], "%Y%m%d%H%M%S")
        if INICIO - timedelta(minutes=1) <= tn <= FIM:
            out.append(f)
    return out


MAPA = (datetime(2026, 8, 25, 23, 25), datetime(2026, 8, 26, 1, 0))
MAPAS = []


def altura_iterada(amostrar, Zdem, pf, extra=0.0):
    """h por celula: altura de Tb do perfil (+ extra), nunca abaixo do chao; 5 iteracoes a partir de 10 km"""
    h = np.full(Zdem.shape, 10.0)
    for _ in range(5):
        tb = amostrar(h)
        zt = est.altura_tb(tb, pf)
        h = np.where(np.isfinite(zt) & (zt > Zdem + 0.3), zt + extra, Zdem)
    return h, amostrar(h)


def estat(c, m_fonte, m_ent, nome, out):
    if c is None:
        return
    out[nome + "_fonte_media"] = round(float(np.nanmean(c[m_fonte])), 2)
    out[nome + "_fonte_min"] = round(float(np.nanmin(c[m_fonte])), 2)
    out[nome + "_entorno_media"] = round(float(np.nanmean(c[m_ent])), 2)


def main():
    os.makedirs(SAIDA, exist_ok=True)
    la = np.arange(BOX[1], BOX[0] - 1e-9, -DG); lo = np.arange(BOX[2], BOX[3] + 1e-9, DG)
    LO, LA = np.meshgrid(lo, la)
    Zdem = est.dem_em(LA, LO)
    d = est.km(CENTRO[0], CENTRO[1], LA, LO)
    m_fonte, m_ent, m_tex = d <= 5, (d >= 15) & (d <= 40), d <= 10
    era = est.perfil_era5()
    resumo = json.load(open(os.path.join(RAIZ, "data", "processed", "estereo_fy2h_himawari", "estereo_resumo.json"), encoding="utf-8"))
    imagens = []
    t = INICIO
    while t <= FIM:
        if arq_him(t, "B13"):
            imagens.append(("Himawari", t))
        if os.path.exists(os.path.join(GK_DIR, "gk2a_%s.npz" % t.strftime("%Y%m%d_%H%M"))):
            imagens.append(("GK-2A", t))
        t += timedelta(minutes=10)
    for f in arqs_ghi():
        imagens.append(("GHI", f))
    for k, v in sorted(resumo.items()):
        tn = datetime.strptime(k, "%Y%m%d_%H%M")
        if INICIO <= tn <= FIM:
            nv = v.get("navegacao") or {}
            imagens.append(("FY-2H", (k, (nv.get("dl", 1.75), nv.get("dc", 1.5)))))
    linhas = []
    for sat, ref in imagens:
        if sat == "Himawari":
            im = Him(ref)
            amostrar = lambda h, b="B13": im.amostra(LA, LO, h, b)
            canais = {"t39": "B07", "t12": "B15", "tvap": "B09" if "B09" in im.s else ("B08" if "B08" in im.s else None)}
            tt = im.t
            disp = lambda nome: canais[nome] if canais[nome] in im.s else None
            amost = lambda h, nome: im.amostra(LA, LO, h, disp(nome)) if disp(nome) else None
            vapor_nome = disp("tvap")
        elif sat == "GK-2A":
            im = GK(ref)
            amostrar = lambda h: im.amostra(LA, LO, h, "ir105")
            tt = im.t
            amost = lambda h, nome: im.amostra(LA, LO, h, GK_CANAIS[nome]) if GK_CANAIS[nome] in im.tb else None
            vapor_nome = "wv069"
        elif sat == "GHI":
            im = GHI(ref)
            if not (INICIO <= im.t <= FIM + timedelta(minutes=3)):
                continue
            amostrar = lambda h: im.amostra(LA, LO, h)
            tt = im.t
            amost = lambda h, nome: None      # o GHI so tem o canal de 11,4 um no infravermelho
            vapor_nome = None
        else:
            im = FY(ref[0], ref[1])
            amostrar = lambda h, c="IR1": im.amostra(LA, LO, h, c)
            tt = im.t
            mapa = {"t39": "IR4", "t12": "IR2", "tvap": "IR3"}
            amost = lambda h, nome: im.amostra(LA, LO, h, mapa[nome])
            vapor_nome = "IR3 6,7"
        pf = era[min(era, key=lambda k: abs((datetime.strptime(k, "%Y-%m-%dT%H:%M") - tt).total_seconds()))]
        h, tb = altura_iterada(amostrar, Zdem, pf)
        _, tb15 = altura_iterada(amostrar, Zdem, pf, extra=1.5)
        e = {"satelite": sat, "hora_varredura": tt.strftime("%Y-%m-%d %H:%M:%S"),
             "h_fonte_km": round(float(np.nanmean(h[m_fonte])), 2)}
        estat(tb, m_fonte, m_ent, "tb", e)
        e["tb_fonte_media_h+1,5km"] = round(float(np.nanmean(tb15[m_fonte])), 2)
        e["textura_10km_K"] = round(float(np.nanstd(tb[m_tex])), 2)
        for p, (a, b) in PONTOS.items():
            i, j = np.unravel_index(np.argmin(est.km(a, b, LA, LO)), LA.shape)
            e["tb_" + p] = round(float(tb[i, j]), 2)
        t39, t12, tv = amost(h, "t39"), amost(h, "t12"), amost(h, "tvap")
        estat(None if t39 is None else t39 - tb, m_fonte, m_ent, "btd39", e)
        estat(None if t12 is None else tb - t12, m_fonte, m_ent, "btd_split", e)
        if tv is not None:
            estat(tv - tb, m_fonte, m_ent, "vapor_menos_janela", e)
            e["canal_vapor"] = vapor_nome
        if sat == "FY-2H":
            e["navegacao_dl_dc"] = list(ref[1])
        if sat == "GHI":
            e["navegacao_dl_dc"] = list(GHI_DESVIO)
            e["canal"] = "11,4 um"
        linhas.append(e)
        if MAPA[0] <= tt <= MAPA[1] and sat != "GHI":
            MAPAS.append((tt, sat, tb, h))
        print(e["hora_varredura"][11:], sat, "h %.1f" % e["h_fonte_km"], "Tb fonte %.1f (min %.1f) entorno %.1f" %
              (e["tb_fonte_media"], e["tb_fonte_min"], e["tb_entorno_media"]), "tex %.1f" % e["textura_10km_K"],
              "btd39 %s" % e.get("btd39_fonte_media"), "vap %s" % e.get("vapor_menos_janela_fonte_media"), flush=True)
    linhas.sort(key=lambda e: e["hora_varredura"])
    # concordancia: em cada FY-2H, Himawari interpolado no tempo
    him = [e for e in linhas if e["satelite"] == "Himawari"]
    th = np.array([datetime.strptime(e["hora_varredura"], "%Y-%m-%d %H:%M:%S").timestamp() for e in him])
    for e in linhas:
        if e["satelite"] == "Himawari":
            continue
        x = datetime.strptime(e["hora_varredura"], "%Y-%m-%d %H:%M:%S").timestamp()
        if th.min() <= x <= th.max():
            for k in ("tb_fonte_media", "tb_entorno_media", "tb_fonte_min"):
                e[k + "_himawari_interp"] = round(float(np.interp(x, th, [v[k] for v in him])), 2)
            e["fy_menos_him_fonte"] = round(e["tb_fonte_media"] - e["tb_fonte_media_himawari_interp"], 2)
            e["fy_menos_him_entorno"] = round(e["tb_entorno_media"] - e["tb_entorno_media_himawari_interp"], 2)
    # saltos entre amostras consecutivas do mesmo satelite (calibracao e visada diferentes impedem misturar as series):
    # taxa de variacao da fonte e do contraste fonte - entorno
    pares = []
    for sat in ("Himawari", "GK-2A", "FY-2H", "GHI"):
        L = [e for e in linhas if e["satelite"] == sat]
        pares += list(zip(L[:-1], L[1:]))
    for a, b in pares:
        dt = (datetime.strptime(b["hora_varredura"], "%Y-%m-%d %H:%M:%S") - datetime.strptime(a["hora_varredura"], "%Y-%m-%d %H:%M:%S")).total_seconds() / 60
        b["dt_min_desde_anterior"] = round(dt, 1)
        b["d_tb_fonte_K_por_min"] = round((b["tb_fonte_media"] - a["tb_fonte_media"]) / dt, 3)
        b["d_contraste_K"] = round((b["tb_fonte_media"] - b["tb_entorno_media"]) - (a["tb_fonte_media"] - a["tb_entorno_media"]), 2)
    json.dump({"centro": CENTRO, "raio_fonte_km": 5, "anel_entorno_km": [15, 40], "imagens": linhas},
              open(os.path.join(SAIDA, "colapso_fy_him.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    cab = ("hora(UTC) sat       h_km  Tb_fonte  Tb_min  Tb_ent  fonte-ent  textura  BTD3,9  BTDsplit  vap-jan  "
           "sat-Him(fonte/ent)  dt  dTb/min")
    lin = ["# Fonte = raio de 5 km em 28,28 N 85,52 E (A, bacia do drone, anfiteatro); entorno = anel de 15-40 km.", cab]
    for e in linhas:
        f = lambda k, fmt="%7.1f": (fmt % e[k]) if e.get(k) is not None else "    -  "
        lin.append("%s %-8s %5.1f %8.1f %7.1f %7.1f %9.1f %8.1f %7s %9s %8s  %6s/%-6s %5s %7s" % (
            e["hora_varredura"][11:], e["satelite"], e["h_fonte_km"], e["tb_fonte_media"], e["tb_fonte_min"], e["tb_entorno_media"],
            e["tb_fonte_media"] - e["tb_entorno_media"], e["textura_10km_K"], f("btd39_fonte_media"), f("btd_split_fonte_media"),
            f("vapor_menos_janela_fonte_media"), f("fy_menos_him_fonte", "%.1f"), f("fy_menos_him_entorno", "%.1f"),
            f("dt_min_desde_anterior", "%.1f"), f("d_tb_fonte_K_por_min", "%.2f")))
    txt = "\n".join(lin) + "\n"
    open(os.path.join(SAIDA, "colapso_fy_him.txt"), "w", encoding="utf-8").write(txt)
    print(txt)
    figura(linhas)
    mapas(LA, LO, Zdem)


def mapas(LA, LO, Zdem):
    """Tb na posicao verdadeira, quadro a quadro, de 23:25 a 01:00, os dois satelites em ordem de varredura"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    M = sorted(MAPAS, key=lambda x: x[0])
    nc = 4; nl = int(np.ceil(len(M) / nc))
    fig, axs = plt.subplots(nl, nc, figsize=(3.6 * nc, 3.4 * nl), squeeze=False)
    ext = [LO.min(), LO.max(), LA.min(), LA.max()]
    for a, (tt, sat, tb, h) in zip(axs.flat, M):
        im = a.imshow(tb, extent=ext, cmap="Greys", vmin=215, vmax=280, aspect="auto")
        a.contour(LO[0], LA[:, 0], Zdem, [5, 6.5], colors="#bc4c00", linewidths=0.5)
        circ = plt.Circle((CENTRO[1], CENTRO[0]), 5 / (111.2 * np.cos(np.radians(CENTRO[0]))), fill=False, color="#cf222e", lw=1)
        a.add_patch(circ)
        for p, (y, x) in PONTOS.items():
            a.plot(x, y, "+", color="#cf222e", ms=5)
        a.set_title("%s %s" % (sat, tt.strftime("%H:%M:%S")), fontsize=8,
                    color={"FY-2H": "#cf222e", "GK-2A": "#1a7f37"}.get(sat, "#1f2328"))
        a.tick_params(labelsize=6)
    for a in axs.flat[len(M):]:
        a.axis("off")
    fig.colorbar(im, ax=axs, shrink=0.5, label="Tb 10,4/10,8 um na posicao verdadeira (K)")
    fig.suptitle("Bigorna sobre a fonte, em ordem de varredura. Circulo: 5 km em torno de 28,28 N 85,52 E; cruzes: A, anfiteatro, "
                 "cume do Langtang Lirung; laranja: relevo de 5 e 6,5 km. FY-2H em vermelho e GK-2A em verde no titulo.", fontsize=9)
    fig.savefig(os.path.join(SAIDA, "colapso_fy_him_mapas.png"), dpi=100, bbox_inches="tight")


def figura(linhas):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    fig, axs = plt.subplots(4, 1, figsize=(11, 11), sharex=True)
    est_ = {"Himawari": dict(color="#1f5fa8", marker="o", ls="-"), "FY-2H": dict(color="#cf222e", marker="s", ls="none"),
            "GK-2A": dict(color="#1a7f37", marker="D", ls="none"),
            "GHI": dict(color="#bc4c00", marker=".", ls="-")}
    for sat in ("GHI", "Himawari", "GK-2A", "FY-2H"):
        L = [e for e in linhas if e["satelite"] == sat]
        if not L:
            continue
        t = [datetime.strptime(e["hora_varredura"], "%Y-%m-%d %H:%M:%S") for e in L]
        g = lambda k: [e.get(k, np.nan) if e.get(k) is not None else np.nan for e in L]
        k = est_[sat]
        ms, lw = (3, 0.9) if sat == "GHI" else (5, 1.5)
        axs[0].plot(t, g("tb_fonte_media"), ms=ms, lw=lw, label=sat + ", fonte (5 km)", **k)
        axs[0].plot(t, g("tb_entorno_media"), ms=3, lw=0.8, alpha=0.5, label=sat + ", entorno (15-40 km)",
                    **{**k, "ls": "--" if sat in ("Himawari", "GHI") else "none"})
        axs[1].plot(t, np.array(g("tb_fonte_media")) - np.array(g("tb_entorno_media")), ms=ms, lw=lw, label=sat, **k)
        axs[2].plot(t, g("textura_10km_K"), ms=ms, lw=lw, label=sat, **k)
        axs[3].plot(t, g("btd39_fonte_media"), ms=5, lw=1.5, label=sat + " 3,9-10,8", **k)
        axs[3].plot(t, g("vapor_menos_janela_fonte_media"), ms=4, lw=0.8, alpha=0.6, label=sat + " vapor-janela",
                    **{**k, "ls": ":" if sat == "Himawari" else "none", "marker": "^"})
    axs[0].set_ylabel("Tb 10,4/10,8 um (K)"); axs[0].legend(fontsize=7, frameon=False, ncol=2)
    axs[1].set_ylabel("fonte - entorno (K)"); axs[1].axhline(0, color="#6e7781", lw=0.6)
    axs[2].set_ylabel("textura: desvio\npadrao em 10 km (K)")
    axs[3].set_ylabel("diferencas (K)"); axs[3].axhline(0, color="#6e7781", lw=0.6); axs[3].legend(fontsize=7, frameon=False, ncol=2)
    for a in axs:
        a.grid(axis="y", color="#eaeef2", lw=0.8)
        for x in (datetime(2026, 8, 26, 0, 0), datetime(2026, 8, 26, 1, 20)):
            a.axvline(x, color="#6e7781", lw=0.6, ls=":")
    axs[1].legend(fontsize=7, frameon=False)
    axs[-1].xaxis.set_major_formatter(mdates.DateFormatter("%H:%M")); axs[-1].set_xlabel("UTC, hora real de varredura da fonte (25-26/08/2026)")
    for a in axs:
        for x0, x1 in ((datetime(2026, 8, 25, 22, 22), datetime(2026, 8, 25, 22, 52)), (datetime(2026, 8, 26, 0, 12), datetime(2026, 8, 26, 1, 12))):
            a.axvspan(x0, x1, color="#eaeef2", zorder=0)
    fig.suptitle("Colapso da bigorna sobre a fonte: FY-2H (quadrados, 5 km, zenite 33 graus), Himawari-9 (circulos, 2 km), GK-2A (losangos, 2 km)\n"
                 "e FY-4B GHI (laranja, 2 km, 11,4 um, a cada 1-4 min). Posicao verdadeira pela altura de Tb (perfil ERA5). Faixas cinza: os dois episodios do colapso.", fontsize=9)
    fig.savefig(os.path.join(SAIDA, "colapso_fy_him.png"), dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    main()
