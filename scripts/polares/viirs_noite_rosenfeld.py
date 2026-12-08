# -*- coding: utf-8 -*-
"""
T-re de Rosenfeld a noite com o VIIRS de 375 m: cinco passagens sobre a tempestade de 25/08/2026 (19:06-21:12 UTC).

e37 = L(I4) / B_I4(T da I5); I4 = 3,74 um, I5 = 11,45 um. A B_I4(T) sai da propria tabela radiancia-temperatura do produto.
  < 0,90: gotas pequenas; 0,90-1,05: gelo, gota grande ou mistura; > 1,05: semitransparente.
Leitura igual a de scripts/himawari/rosenfeld_noite.py (Lensky & Rosenfeld 2003).
Nao ha o canal de 12 um em 375 m: opacidade so pela propria e37.
Ruido: desvio da L(I4) em blocos 3 x 3 uniformes na I5 (desvio < 0,5 K), topos de 240-250 K. Por isso a contagem e
feita na media 3 x 3 das radiancias, em grupos de >= 4 pixels vizinhos. O mesmo no controle (planalto do Tibete,
30-35 N, 82-95 E, 243-258 K). Simetria: conta-se tambem e37 de 1,00 a 1,10 para ver se ha populacao, nao so cauda.
Paralaxe: a geolocalizacao ja e corrigida pelo relevo; o topo e levado a altura de (273 - T)/6,5 + 5,8 km.
Torres: minimo da I5 e area < 215 K / < 225 K em 60 km. Falhas: pixels > 255 K a menos de 20 km da fonte.
As passagens de 19:06 (S-NPP) e 21:06 (NOAA-20) ficam fora da fonte depois da paralaxe (borda da varredura, zenite 70).
Uso: python -E -s viirs_noite_rosenfeld.py   -> data/processed/rosenfeld_noite/viirs_noite.{json,png}
"""
import glob
import json
import os
from datetime import datetime, timedelta

import h5py
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "..", "..", "data", "processed", "rosenfeld_noite")
BRUTO = r"C:\Users\haas\github\Himalaia_2026\data\raw\viirs_noite"
FONTE = (28.28, 85.52)
SAT = {"VNP": "S-NPP", "VJ1": "NOAA-20", "VJ2": "NOAA-21"}
FAIXAS = np.arange(200, 291, 5.0)


def km(la, lo):
    return 6371.0 * np.hypot(np.radians(la - FONTE[0]), np.radians(lo - FONTE[1]) * np.cos(np.radians(FONTE[0])))


def media3(a):
    ok = np.isfinite(a)
    s = ndimage.uniform_filter(np.where(ok, a, 0.0), 3, mode="constant")
    n = ndimage.uniform_filter(ok.astype(float), 3, mode="constant")
    return np.where(ok & (n > 0.6), s / np.maximum(n, 1e-9), np.nan)


def abrir(f3):
    b = os.path.basename(f3)
    f2 = glob.glob(os.path.join(BRUTO, b[:3] + "02IMG." + ".".join(b.split(".")[1:3]) + ".*.nc"))[0]
    with h5py.File(f3, "r") as h:
        g = h["geolocation_data"]
        la, lo = g["latitude"][:], g["longitude"][:]
        zs, az, alt = (g[k][:] * e for k, e in (("sensor_zenith", 0.01), ("sensor_azimuth", 0.01), ("height", 1.0)))
        sza = g["solar_zenith"][:] * 0.01
        t = h["scan_line_attributes/ev_mid_time"][:]
    with h5py.File(f2, "r") as h:
        o = h["observation_data"]
        L, tab = {}, {}
        for k in ("I04", "I05"):
            dn, q = o[k][:], o[k + "_quality_flags"][:]
            e, d = float(o[k].attrs["scale_factor"][0]), float(o[k].attrs["add_offset"][0])
            L[k] = np.where((dn < 65528) & ((q & 0xFFFD) == 0), dn * e + d, np.nan)     # bit 2 (fora da faixa) fica: topos frios
            bt = o[k + "_brightness_temperature_lut"][:65528]
            m = bt > 100
            tab[k] = (np.arange(65528)[m] * e + d, bt[m])
    return dict(b=b, la=la, lo=lo, zs=zs, az=az, alt=alt, sza=sza, t=t, L=L, tab=tab)


def e37(L4, T, tab):
    return L4 / np.interp(T, tab[1], tab[0], left=np.nan)


def grupos(m):
    lb, n = ndimage.label(m, np.ones((3, 3)))
    tam = np.bincount(lb.ravel())[1:]
    return int(tam[tam >= 4].sum()), int(tam.max()) if n else 0


def passe(f3):
    P = abrir(f3)
    tL = P["tab"]["I05"]
    T = np.interp(P["L"]["I05"], *tL, left=np.nan, right=np.nan)
    L4 = P["L"]["I04"]
    Tm = np.interp(media3(P["L"]["I05"]), *tL, left=np.nan, right=np.nan)
    L4m = media3(L4)
    e1, e9 = e37(L4, T, P["tab"]["I04"]), e37(L4m, Tm, P["tab"]["I04"])
    h = np.clip((273 - T) / 6.5 + 5.8, P["alt"] / 1000, 17.5)
    des = np.where(T < 268, (h - P["alt"] / 1000) * np.tan(np.radians(P["zs"])), 0)
    la = P["la"] + des * np.cos(np.radians(P["az"])) / 111.2
    lo = P["lo"] + des * np.sin(np.radians(P["az"])) / (111.2 * np.cos(np.radians(P["la"])))
    d = km(la, lo)
    i0, j0 = np.unravel_index(np.nanargmin(np.where(np.isfinite(d), d, 1e9)), d.shape)
    t = datetime(1993, 1, 1) + timedelta(seconds=float(P["t"][i0 // 32]) - 10)       # TAI93 -> UTC (10 s desde 1993)
    r = {"sat": SAT[P["b"][:3]], "granulo": P["b"].split(".")[2], "hora_fonte": t.strftime("%H:%M:%S"),
         "dist_min_km": round(float(np.nanmin(d)), 2), "zenite": round(float(P["zs"][i0, j0]), 1), "sza": round(float(P["sza"][i0, j0]), 1)}
    r["cobre_fonte"] = bool(((d < 5) & np.isfinite(T)).sum() > 50)
    if not r["cobre_fonte"]:
        return r, None
    # ruido da I4 em blocos uniformes
    s5 = ndimage.generic_gradient_magnitude(np.nan_to_num(T), ndimage.sobel)
    u = (d < 300) & (T > 240) & (T < 250) & (s5 < 4)
    res = (L4 - L4m)[u] * np.sqrt(9 / 8)
    b245 = float(np.interp(245.0, P["tab"]["I04"][1], P["tab"]["I04"][0]))
    r["ruido_e37_245K_1px"] = round(float(1.4826 * np.nanmedian(np.abs(res - np.nanmedian(res))) / b245), 3) if u.sum() > 50 else None
    for nome, raio in (("r5", 5), ("r10", 10), ("r60", 60)):
        m = (d < raio) & np.isfinite(T)
        q = {"n": int(m.sum()), "T_med": round(float(np.median(T[m])), 1), "T_min": round(float(T[m].min()), 1), "T_max": round(float(T[m].max()), 1),
             "pct_lt215": round(100 * float((T[m] < 215).mean()), 1), "pct_lt225": round(100 * float((T[m] < 225).mean()), 1),
             "pct_gt255": round(100 * float((T[m] > 255).mean()), 1), "perfil": []}
        for a in FAIXAS:
            k = m & (T >= a) & (T < a + 5) & np.isfinite(L4)
            if k.sum() >= 20:
                q["perfil"].append({"T": a + 2.5, "n": int(k.sum()), "e37": round(float(L4[k].mean() / np.interp(T[k], P["tab"]["I04"][1], P["tab"]["I04"][0]).mean()), 3)})
        r[nome] = q
    for nome, reg, a, b in (("gotas_60km", d < 60, 240, 268), ("gotas_60km_243_258", d < 60, 243, 258), ("gotas_150km_243_258", d < 150, 243, 258),
                            ("tibete_243_258", (la > 30) & (la < 35) & (lo > 82) & (lo < 95), 243, 258)):
        f = reg & (Tm >= a) & (Tm < b) & np.isfinite(e9)
        n, mx = grupos(f & (e9 < 0.90))
        r[nome] = {"n": int(f.sum()), "n_gotas_em_grupos": n, "maior_grupo_px": mx, "n_1px_lt090": int((reg & (T >= a) & (T < b) & (e1 < 0.90)).sum()),
                   "pct_090_105": round(100 * float(((e9 >= 0.9) & (e9 < 1.05))[f].mean()), 1) if f.any() else None,
                   "e37_p1_p50": [round(float(x), 3) for x in np.percentile(e9[f], [1, 50])] if f.any() else None}
    c = (d < 75)
    return r, (la[c], lo[c], T[c], (Tm[c] >= 240) & (Tm[c] < 268) & (e9[c] < 0.90))


def main():
    os.makedirs(SAIDA, exist_ok=True)
    R = []
    for f in glob.glob(os.path.join(BRUTO, "*03IMG*.nc")):
        r, g = passe(f)
        R.append((r, g))
        print(json.dumps({k: ({a: b for a, b in v.items() if a != "perfil"} if isinstance(v, dict) else v) for k, v in r.items()}, ensure_ascii=False), flush=True)
    R.sort(key=lambda x: x[0]["hora_fonte"])
    json.dump([r for r, _ in R], open(os.path.join(SAIDA, "viirs_noite.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    R = [x for x in R if x[1] is not None]
    if not R:
        return
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(R)
    fig, ax = plt.subplots(1, n + 1, figsize=(3.7 * n + 4, 4.2), gridspec_kw={"width_ratios": [1] * n + [1.1]}, constrained_layout=True)
    for a, (r, (la, lo, T, g)) in zip(ax, R):
        ok = np.isfinite(T)
        X, Y = np.meshgrid(np.arange(84.9, 86.141, 0.004), np.arange(27.73, 28.831, 0.0035))
        di, ix = cKDTree(np.c_[lo[ok] * 0.88, la[ok]]).query(np.c_[X.ravel() * 0.88, Y.ravel()])
        Z = np.where(di < 0.025, T[ok][ix], np.nan).reshape(X.shape)
        s = a.pcolormesh(X, Y, Z, cmap="Greys", vmin=195, vmax=285, rasterized=True)
        if g.any():
            a.scatter(lo[g], la[g], s=3, color="#cf222e", lw=0)
        a.plot(FONTE[1], FONTE[0], "o", mfc="none", mec="#bc4c00", ms=11, mew=2)
        a.set_xlim(84.9, 86.14); a.set_ylim(27.73, 28.83); a.set_aspect(1 / np.cos(np.radians(28.28)))
        a.set_title("%s  %s UTC" % (r["sat"], r["hora_fonte"][:5]), fontsize=10)
        a.tick_params(labelsize=7)
    fig.colorbar(s, ax=ax[:n], shrink=0.75, label="K (11,45 µm)", pad=0.005)
    cor = ["#9ec5ee", "#6ba3dc", "#3f80c4", "#1f5fa8", "#0b3a70"]
    for c, (r, _) in zip(cor[-n:], R):
        p = [x for x in r["r60"]["perfil"] if x["T"] >= 235]
        ax[n].plot([x["e37"] for x in p], [x["T"] for x in p], "-", lw=2, color=c, label=r["hora_fonte"][:5])
    ax[n].axvspan(0.6, 0.9, color="#fde8d4", lw=0); ax[n].text(0.75, 238, "gotas", ha="center", fontsize=9)
    ax[n].set_xlim(0.6, 3); ax[n].set_ylim(275, 235); ax[n].set_xlabel("emissividade aparente em 3,74 µm"); ax[n].set_ylabel("temperatura do topo (K)")
    ax[n].legend(frameon=False, fontsize=8); ax[n].set_title("60 km em torno da fonte", fontsize=10)
    fig.savefig(os.path.join(SAIDA, "viirs_noite.png"), dpi=110)


if __name__ == "__main__":
    main()
