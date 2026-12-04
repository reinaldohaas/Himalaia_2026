# -*- coding: utf-8 -*-
"""
Altura geometrica dos topos de nuvem por estereoscopia FY-2H (subsatelite real ~0,4 N 79,2 E) x Himawari-9 (140,7 E),
sobre o macico do Tsangbu Ri / Lhende Khola, noite de 25-26/08/2026. Nao usa a temperatura de brilho para a altura.

Geometria (A = 28,29 N 85,53 E): um topo a h km aparece deslocado no chao (elipsoide) de ~(+0,64 N, +0,15 E) km/km no
FY-2H e de ~(+0,77 N, -2,35 E) km/km no Himawari. A diferenca entre as duas visadas e ~2,45 km por km de altura, quase
toda leste-oeste. Um pixel do FY-2H (~5 km) vale ~2 km de altura antes do refinamento subpixel.

Metodo (varredura de planos, "plane sweep"):
 1. Navegacao do FY-2H. Para cada imagem, as duas imagens IR 10,8 um sao projetadas no chao verdadeiro (DEM regional,
    paralaxe de relevo de cada satelite) e o deslocamento (linha, coluna) do FY-2H e o que maximiza a correlacao dos
    campos passa-alta sobre o planalto limpo (z > 3,5 km, Tb > 268 K nos dois). Conferido de dia, de forma
    independente, com os contornos dos lagos do planalto no visivel (FY-2H 1 km x Himawari B03 0,5 km). Em A, o lago
    mais proximo (Paiku Tso) da +1,5 a +1,75 coluna; o IR do planalto da +1,6. A planicie do Ganges da valores
    dispersos (+1 a +5,75): ficou fora. Incerteza adotada: +-0,4 coluna, o que da ~+-1 km na altura.
 2. Para cada altura z de 0 a 18 km (passo 0,25 km) e cada ponto (lat, lon) da grade, amostra-se o que cada satelite
    ve de um topo em (lat, lon, z). Os dois campos coincidem na altura certa. O custo e a correlacao normalizada
    local (janela gaussiana de sigma 0,08 grau). O Himawari e suavizado para a resolucao do FY-2H.
 3. Adveccao: a varredura e feita contra os dois quadros do Himawari que cercam a hora do FY-2H no macico. As duas
    alturas sao interpoladas no tempo; um deslocamento linear da nuvem se cancela.
 4. Altura so onde ha textura e o maximo de correlacao e nitido (r >= 0,8, desvio local do FY-2H >= 2 K).
    O DEM e a validacao no chao limpo.
Perfil: ERA5 EDA (media dos 10 membros) no ponto de grade mais proximo de A, para os niveis de 0 C, -38 C e a
tropopausa (lapse rate < 2 K/km e ponto frio), e para a "altura de Tb" (onde o perfil tem a temperatura de brilho), que serve de
comparacao: nuvem opaca da estereo ~ altura de Tb + 0-1,5 km; cirro fino da estereo bem acima da altura de Tb.

Uso: python estereo_fy2h_himawari.py [AAAAMMDD_HHMM ...]   (sem argumento: todas as imagens do FY-2H baixadas)
     python estereo_fy2h_himawari.py --resumir   (refaz o resumo a partir dos npz)
Saida: data/processed/estereo_fy2h_himawari/{estereo_AAAAMMDD_HHMM.npz, estereo_resumo.json, estereo_*.png}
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
import fy2h_nom as fy  # noqa: E402
hsd = fy.hsd

RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
DADOS = r"C:\Users\haas\github\Himalaia_2026\data\raw"
FY = os.path.join(DADOS, "fy2h", "FY2H_FDI_ALL_NOM_%s.hdf")
HIM = [os.path.join(DADOS, "himawari_10min", "HS_H09_%s_B13_FLDK_R20_S0310.DAT.bz2"),
       os.path.join(DADOS, "himawari_b13", "HS_H09_%s_B13_FLDK_R20_S0310.DAT.bz2")]
DEM = os.path.join(DADOS, "dem_regional_himalaia.tif")          # 24-33 N, 78-93 E, 0,02 grau, linha 0 = 33 N
ERA5 = os.path.join(DADOS, "era5_eda", "eda_pl.grib")
SAIDA = os.path.join(RAIZ, "data", "processed", "estereo_fy2h_himawari")

EVENTOS = {"A": (28.292, 85.527), "C": (28.328, 85.480)}
BOX = (26.8, 30.2, 83.3, 87.7)            # lat0, lat1, lon0, lon1 da grade de alturas
DG = 0.02
ZS = np.arange(0.0, 18.01, 0.25)
SIG = 4                                   # sigma da janela (celulas de 0,02 grau)
HIM_ATRASO = timedelta(seconds=153)       # linha do macico varrida ~2 min 33 s apos a hora nominal (bloco 9 do HSD)

A_E, B_E = 6378.137, 6356.7523
E2 = 1 - B_E ** 2 / A_E ** 2


# ---------------------------------------------------------------- geometria
def _ecef(lat, lon, h):
    la, lo = np.radians(lat), np.radians(lon)
    N = A_E / np.sqrt(1 - E2 * np.sin(la) ** 2)
    return np.array([(N + h) * np.cos(la) * np.cos(lo), (N + h) * np.cos(la) * np.sin(lo), (N * (1 - E2) + h) * np.sin(la)])


def aparente(lat, lon, h, slat, slon):
    """ponto do elipsoide onde o satelite em (slat, slon) ve um objeto em (lat, lon, h km)"""
    lat, lon, h = np.broadcast_arrays(np.asarray(lat, float), np.asarray(lon, float), np.asarray(h, float))
    P = _ecef(lat, lon, h)
    sl, so = np.radians(slat), np.radians(slon)
    S = np.array([hsd.H_SAT * np.cos(sl) * np.cos(so), hsd.H_SAT * np.cos(sl) * np.sin(so), hsd.H_SAT * np.sin(sl)])
    S = S.reshape((3,) + (1,) * (P.ndim - 1))
    k = np.array([1.0, 1.0, A_E / B_E]).reshape(S.shape)
    d = P - S
    s_, d_ = S * k, d * k
    a = (d_ * d_).sum(0); b = 2 * (s_ * d_).sum(0); c = (s_ * s_).sum(0) - A_E ** 2
    t = (-b - np.sqrt(b * b - 4 * a * c)) / (2 * a)
    G = S + t * d
    return np.degrees(np.arctan2(G[2], np.hypot(G[0], G[1]) * (1 - E2))), np.degrees(np.arctan2(G[1], G[0]))


def km(la1, lo1, la2, lo2):
    return 6371.0 * np.hypot(np.radians(la2 - la1), np.radians(lo2 - lo1) * np.cos(np.radians(la1)))


def dem_em(LA, LO):
    import rasterio
    d = rasterio.open(DEM).read(1).astype(float)
    return ndimage.map_coordinates(d, [(33 - LA) / 0.02 - 0.5, (LO - 78) / 0.02 - 0.5], order=1) / 1000.0


# ---------------------------------------------------------------- leitores com amostragem 3D
class ImagemFY:
    def __init__(self, hhmm):
        self.arq = FY % hhmm
        self.d = fy.ler(self.arq, canais=("IR1", "IR2"))
        self.slat, self.slon = fy.subsatelite(self.arq)
        self.dl, self.dc = 0.0, 0.0
        lp, cp = fy.ll2lc(EVENTOS["A"][0], EVENTOS["A"][1], self.d)
        self.t = fy.hora_pixel(self.d, lp, cp)

    def amostra(self, LA, LO, Z, canal="IR1", dl=None, dc=None):
        la, lo = aparente(LA, LO, Z, self.slat, self.slon)
        L, C = fy.ll2lc(la, lo, self.d)
        return ndimage.map_coordinates(self.d["tb"][canal], [L + (self.dl if dl is None else dl), C + (self.dc if dc is None else dc)],
                                       order=1, cval=np.nan)


class ImagemHim:
    def __init__(self, t_nom):
        self.t_nom = t_nom
        self.arq = None
        for p in HIM:
            if os.path.exists(p % t_nom.strftime("%Y%m%d_%H%M")):
                self.arq = p % t_nom.strftime("%Y%m%d_%H%M"); break
        if self.arq is None:
            raise FileNotFoundError(t_nom)
        self.s = hsd.ler_segmento(self.arq)
        self.t = t_nom + HIM_ATRASO

    def amostra(self, LA, LO, Z):
        s = self.s
        la, lo = aparente(LA, LO, Z, 0.0, s["sub_lon"])
        c, l = hsd.ll2cl(la, lo, s["sub_lon"], s["cfac"], s["lfac"], s["coff"], s["loff"])
        return ndimage.map_coordinates(s["tb"], [l - s["lin0"], c - 1], order=1, cval=np.nan)


def quadros_him(t):
    """quadros do Himawari (hora nominal) que cercam t: o ultimo varrido antes de t e o primeiro depois (ate 40 min)"""
    base = t.replace(second=0, microsecond=0) - timedelta(minutes=t.minute % 10)
    cands = [base + timedelta(minutes=10 * k) for k in range(-4, 5)]
    cands = [c for c in cands if any(os.path.exists(p % c.strftime("%Y%m%d_%H%M")) for p in HIM)]
    antes = [c for c in cands if c + HIM_ATRASO <= t]
    depois = [c for c in cands if c + HIM_ATRASO > t]
    return (antes[-1] if antes else None), (depois[0] if depois else None)


# ---------------------------------------------------------------- navegacao do FY-2H
def _corr(a, b):
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def _hp(x, s=4):
    m = np.isfinite(x); x0 = np.where(m, x, 0.0)
    return x - ndimage.gaussian_filter(x0, s) / np.maximum(ndimage.gaussian_filter(m.astype(float), s), 1e-6)


def _parab(v, k, dx):
    if 0 < k < len(v) - 1 and np.all(np.isfinite(v[k - 1:k + 2])):
        den = v[k - 1] - 2 * v[k] + v[k + 1]
        if den < 0:
            return dx * 0.5 * (v[k - 1] - v[k + 1]) / den
    return 0.0


def calibrar(fyi, him):
    la = np.arange(32.5, 27.5, -0.04); lo = np.arange(79.0, 92.5, 0.04)
    LO, LA = np.meshgrid(lo, la)
    Z = dem_em(LA, LO)
    hi = him.amostra(LA, LO, Z); hh = _hp(hi)
    reg = Z > 3.5
    dls = np.arange(0.0, 3.01, 0.25); dcs = np.arange(-1.0, 5.01, 0.25)
    R = np.full((len(dls), len(dcs)), np.nan); N = np.zeros_like(R)
    for i, dl in enumerate(dls):
        for j, dc in enumerate(dcs):
            fv = fyi.amostra(LA, LO, Z, dl=dl, dc=dc)
            m = ndimage.binary_erosion(np.isfinite(fv) & np.isfinite(hi) & (fv > 268) & (hi > 268), iterations=2) & reg
            N[i, j] = m.sum()
            if m.sum() >= 800:
                R[i, j] = _corr(_hp(fv)[m], hh[m])
    if not np.isfinite(R).any():
        return None
    i, j = np.unravel_index(np.nanargmax(R), R.shape)
    return {"dl": float(dls[i] + _parab(R[:, j], i, 0.25)), "dc": float(dcs[j] + _parab(R[i, :], j, 0.25)),
            "r": float(R[i, j]), "n": int(N[i, j]), "borda": bool(i in (0, len(dls) - 1) or j in (0, len(dcs) - 1))}


# ---------------------------------------------------------------- varredura de planos
def _ncc_local(f, h, sig):
    mf, mh = np.isfinite(f), np.isfinite(h)
    m = (mf & mh).astype(float)
    f0, h0 = np.where(mf, f, 0.0), np.where(mh, h, 0.0)
    g = lambda x: ndimage.gaussian_filter(x, sig)
    w = np.maximum(g(m), 1e-6)
    ef, eh = g(f0 * m) / w, g(h0 * m) / w
    vf = g(f0 * f0 * m) / w - ef ** 2; vh = g(h0 * h0 * m) / w - eh ** 2
    cv = g(f0 * h0 * m) / w - ef * eh
    r = cv / np.sqrt(np.maximum(vf * vh, 1e-9))
    r[g(m) < 0.7] = np.nan
    return r, np.sqrt(np.maximum(vf, 0))


def varrer(fyi, him, LA, LO):
    """altura (km) do maximo de correlacao em cada ponto, o maximo e o desvio local do FY-2H na altura escolhida"""
    R = np.empty((len(ZS),) + LA.shape, np.float32); S = np.empty_like(R)
    for k, z in enumerate(ZS):
        f = fyi.amostra(LA, LO, np.full(LA.shape, z))
        h = ndimage.gaussian_filter(him.amostra(LA, LO, np.full(LA.shape, z)), 1.2)
        R[k], S[k] = _ncc_local(f, h, SIG)
    Rf = np.where(np.isfinite(R), R, -2)
    k = Rf.argmax(0)
    ii, jj = np.indices(k.shape)
    rmax = Rf[k, ii, jj]
    km1, kp1 = np.clip(k - 1, 0, len(ZS) - 1), np.clip(k + 1, 0, len(ZS) - 1)
    a, b, c = Rf[km1, ii, jj], rmax, Rf[kp1, ii, jj]
    den = a - 2 * b + c
    dz = np.where((den < 0) & (k > 0) & (k < len(ZS) - 1), 0.5 * (a - c) / np.where(den == 0, -1, den), 0.0)
    z = ZS[k] + dz * (ZS[1] - ZS[0])
    return z.astype(np.float32), rmax.astype(np.float32), S[k, ii, jj]


# ---------------------------------------------------------------- perfil ERA5
def perfil_era5():
    import xarray as xr
    ds = xr.open_dataset(ERA5, engine="cfgrib", backend_kwargs={"indexpath": ""})
    p = ds.sel(latitude=28.5, longitude=85.5, method="nearest").mean("number")
    out = {}
    for it, t in enumerate(p["valid_time"].values):
        T = p["t"].isel(time=it).values.astype(float)
        zz = p["z"].isel(time=it).values.astype(float) / 9.80665 / 1000.0
        o = np.argsort(zz); T, zz = T[o], zz[o]
        u = p["u"].isel(time=it).values.astype(float)[o]; v = p["v"].isel(time=it).values.astype(float)[o]
        lap = -np.gradient(T, zz)
        trop = None
        for i in range(len(zz)):
            if zz[i] > 8 and lap[i] < 2.0 and np.all(lap[i:i + 3] < 2.0):
                trop = float(zz[i]); break
        def nivel(Tc):
            ok = np.where((T[:-1] - Tc) * (T[1:] - Tc) <= 0)[0]
            ok = [i for i in ok if zz[i] > 3]
            if not ok:
                return None
            i = ok[0]
            return float(zz[i] + (Tc - T[i]) * (zz[i + 1] - zz[i]) / (T[i + 1] - T[i]))
        cp = (zz > 12) & (zz < 22)
        frio = float(zz[cp][np.argmin(T[cp])])
        out[str(t)[:16]] = {"z_km": zz, "T": T, "u": u, "v": v, "z0C": nivel(273.15), "z_m38C": nivel(235.15), "tropopausa": trop,
                            "ponto_frio": frio}
    return out


def altura_tb(tb, pf):
    """altura (km) em que o perfil (abaixo da tropopausa) tem a temperatura tb"""
    zz, T = pf["z_km"], pf["T"]
    m = (zz > 4) & (zz <= (pf["tropopausa"] or 17.0) + 0.5)
    zz, T = zz[m], T[m]
    o = np.argsort(T)
    return np.interp(tb, T[o], zz[o], left=np.nan, right=np.nan)


# ---------------------------------------------------------------- principal
def processar(hhmm, era, LA, LO, Zdem):
    fyi = ImagemFY(hhmm)
    ta, td = quadros_him(fyi.t)
    hims = [ImagemHim(t) for t in (ta, td) if t is not None]
    cal = calibrar(fyi, min(hims, key=lambda h: abs((h.t - fyi.t).total_seconds())))
    if cal is None or cal["r"] < 0.5 or cal["borda"]:
        return {"arquivo": hhmm, "status": "navegacao nao calibrada", "cal": cal}
    fyi.dl, fyi.dc = cal["dl"], cal["dc"]
    res = []
    for h in hims:
        z, r, sd = varrer(fyi, h, LA, LO)
        res.append((h, z, r, sd))
    if len(res) == 2:
        (h1, z1, r1, s1), (h2, z2, r2, s2) = res
        w = (fyi.t - h1.t).total_seconds() / (h2.t - h1.t).total_seconds()
        ok1, ok2 = (r1 >= 0.8) & (s1 >= 2), (r2 >= 0.8) & (s2 >= 2)
        ambos = ok1 & ok2 & (np.abs(z1 - z2) < 3)
        z = np.where(ambos, (1 - w) * z1 + w * z2, np.where(ok1 & ~ok2, z1, np.where(ok2 & ~ok1, z2, np.nan)))
        z[ok1 & ok2 & ~ambos] = np.nan
        r = np.where(ambos, np.minimum(r1, r2), np.maximum(np.where(ok1, r1, 0), np.where(ok2, r2, 0)))
        zpar = (z1, z2, r1, r2)
    else:
        h1, z1, r1, s1 = res[0]
        ok = (r1 >= 0.8) & (s1 >= 2)
        z = np.where(ok, z1, np.nan); r = r1; zpar = (z1, None, r1, None); w = None
    z[(z > ZS[-1] - 0.3) | (z < -0.5)] = np.nan              # maximo na borda da busca: sem altura
    # Tb do FY-2H na posicao verdadeira, na altura encontrada
    zf = np.where(np.isfinite(z), z, Zdem)
    tb = fyi.amostra(LA, LO, zf); btd = tb - fyi.amostra(LA, LO, zf, canal="IR2")
    chave = min(era, key=lambda k: abs((datetime.strptime(k, "%Y-%m-%dT%H:%M") - fyi.t).total_seconds()))
    ztb = altura_tb(tb, era[chave])
    np.savez_compressed(os.path.join(SAIDA, "estereo_%s.npz" % hhmm), z=z, r=r, tb=tb, btd=btd, ztb=ztb,
                        z1=zpar[0], z2=zpar[1] if zpar[1] is not None else np.zeros(0), la=LA[:, 0], lo=LO[0])
    base = {"arquivo": hhmm, "fy_varredura_em_A": fyi.t.strftime("%Y-%m-%d %H:%M:%S"), "sat_fy": [round(fyi.slat, 2), round(fyi.slon, 2)],
            "navegacao": {k: (round(v, 2) if isinstance(v, float) else v) for k, v in cal.items()},
            "himawari": [h.t.strftime("%H:%M:%S") for h, *_ in res], "peso_interp": None if w is None else round(w, 2), "era5": chave}
    return resumir(base, z, r, tb, btd, ztb, Zdem, era[chave], LA, LO)


def resumir(base, z, r, tb, btd, ztb, Zdem, pf, LA, LO):
    """estatisticas por evento e na caixa do macico; validacao no chao do planalto"""
    z = np.where((z > ZS[-1] - 0.3) | (z < -0.5), np.nan, z)
    # chao: planalto (DEM > 3,5 km), Tb > 270 K (a noite, nuvem baixa no planalto ja e mais fria), longe de nuvem fria
    limpo = np.isfinite(z) & (r >= 0.9) & (Zdem > 3.5) & (tb > 270) & ~ndimage.binary_dilation(tb < 255, iterations=10)
    dz_chao = (z - Zdem)[limpo]
    out = dict(base)
    out.update({"z0C_km": pf["z0C"], "z_m38C_km": pf["z_m38C"], "tropopausa_wmo_km": pf["tropopausa"], "ponto_frio_km": pf["ponto_frio"],
                "chao_planalto": {"n": int(limpo.sum()), "mediana_z_menos_dem_km": round(float(np.median(dz_chao)), 2) if limpo.sum() > 50 else None,
                                  "p16_p84_km": [round(float(x), 2) for x in np.percentile(dz_chao, [16, 84])] if limpo.sum() > 50 else None},
                "eventos": {}})
    def est(nuv):
        zz = z[nuv]
        return {"nuvem_com_altura": int(nuv.sum()), "z_mediana_km": round(float(np.median(zz)), 1),
                "z_p90_km": round(float(np.percentile(zz, 90)), 1), "z_max_km": round(float(zz.max()), 1),
                "z_tb_mediana_km": round(float(np.nanmedian(ztb[nuv])), 1),
                "estereo_menos_ztb_mediana_km": round(float(np.nanmedian((z - ztb)[nuv])), 1),
                "btd_mediana_K": round(float(np.median(btd[nuv])), 1), "tb_mediana_K": round(float(np.median(tb[nuv])), 1),
                "frac_acima_0C": round(float(np.mean(zz > pf["z0C"])), 2) if pf["z0C"] else None,
                "frac_acima_m38C": round(float(np.mean(zz > pf["z_m38C"])), 2) if pf["z_m38C"] else None}
    for nome, (la0, lo0) in EVENTOS.items():
        dist = km(la0, lo0, LA, LO)
        for raio in (15, 30):
            m = dist < raio
            nuv = m & (tb < 253) & np.isfinite(z)
            e = {"pontos": int(m.sum()), "nuvem_tb253": int((m & (tb < 253)).sum()), "tb_min_K": round(float(np.nanmin(np.where(m, tb, np.nan))), 1)}
            if nuv.sum() >= 3:
                e.update(est(nuv))
            out["eventos"].setdefault(nome, {})["%d km" % raio] = e
    caixa = (LA > 27.9) & (LA < 28.8) & (LO > 84.8) & (LO < 86.2)
    mac = caixa & (tb < 253) & np.isfinite(z)
    out["macico_27.9-28.8N_84.8-86.2E"] = {"frac_nuvem_tb253": round(float(np.mean(tb[caixa] < 253)), 2),
                                            "frac_nuvem_com_altura": round(float(mac.sum() / max((caixa & (tb < 253)).sum(), 1)), 2)}
    if mac.sum() >= 5:
        out["macico_27.9-28.8N_84.8-86.2E"].update(est(mac))
    return out


def refazer_resumos(era, LA, LO, Zdem):
    """recalcula o estereo_resumo.json a partir dos npz, sem refazer a varredura"""
    arq_res = os.path.join(SAIDA, "estereo_resumo.json")
    todos = json.load(open(arq_res, encoding="utf-8"))
    for hhmm, v in todos.items():
        if "fy_varredura_em_A" not in v:
            continue
        d = np.load(os.path.join(SAIDA, "estereo_%s.npz" % hhmm))
        base = {k: v[k] for k in ("arquivo", "fy_varredura_em_A", "sat_fy", "navegacao", "himawari", "peso_interp", "era5")}
        todos[hhmm] = resumir(base, d["z"], d["r"], d["tb"], d["btd"], d["ztb"], Zdem, era[v["era5"]], LA, LO)
    json.dump(todos, open(arq_res, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)


def main():
    os.makedirs(SAIDA, exist_ok=True)
    refazer = "--resumir" in sys.argv
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    if args:
        lista = args
    else:
        lista = sorted(os.path.basename(p)[17:30] for p in glob.glob(FY.replace("%s", "*")))
    la = np.arange(BOX[1], BOX[0], -DG); lo = np.arange(BOX[2], BOX[3], DG)
    LO, LA = np.meshgrid(lo, la)
    Zdem = dem_em(LA, LO)
    era = perfil_era5()
    if refazer:
        refazer_resumos(era, LA, LO, Zdem); return
    arq_res = os.path.join(SAIDA, "estereo_resumo.json")
    todos = json.load(open(arq_res, encoding="utf-8")) if os.path.exists(arq_res) else {}
    for hhmm in lista:
        try:
            r = processar(hhmm, era, LA, LO, Zdem)
        except FileNotFoundError as e:
            r = {"arquivo": hhmm, "status": "sem Himawari %s" % e}
        todos[hhmm] = r
        print(json.dumps(r, ensure_ascii=False, default=str)[:900], flush=True)
        json.dump(todos, open(arq_res, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    json.dump({k: {kk: vv for kk, vv in v.items() if kk in ("z0C", "z_m38C", "tropopausa", "ponto_frio")}
               for k, v in era.items()}, open(os.path.join(SAIDA, "era5_niveis.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
