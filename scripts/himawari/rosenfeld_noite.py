# -*- coding: utf-8 -*-
"""
T-re de Rosenfeld A NOITE, com quatro satelites, no desenvolvimento e no colapso da tempestade de 25-26/08/2026.

De noite nao ha Sol para a r39, mas a mesma fisica aparece na emissao: gota pequena emite menos em 3,9 um que em 10,8 um;
gelo e gota grande emitem quase como corpo negro (Lensky & Rosenfeld 2003, J. Appl. Meteor., diagrama T x BTD). Aqui:
  e39 = L39 / B39(T10,8)   (emissividade aparente; e39 = 1 - r39 numa nuvem opaca)
  opaca com e39 < 0,90      -> gotas pequenas;  0,90-1,05 -> gelo, gota grande ou mistura (nao separa);
  e39 > 1,05                -> semitransparente (o chao quente soma em 3,9 um): sem leitura de fase.
A radiancia e promediada por faixa de 5 K antes da razao, porque o ruido de 3,9 um num topo frio e grande.
Nuvem opaca: BTD(10,8 - 12) < corte do satelite. Nos quadros sem o canal de 12 um nao ha selecao (marcados "sem split").
Piso de ruido: em T < ~235 K o 3,9 um do Himawari, GK-2A e FY-2H nao serve (contagem perto de zero).
Valido so com Sol abaixo do horizonte do topo (ate ~23:30 UTC; a 10 km o Sol aparece ~3 graus antes).
Contagem de gotas: pixels de 240-268 K com e39 < 0,90, em 60 km. Controle positivo: a mesma conta no planalto do Tibete, no
mesmo quadro do Himawari, so em 243-258 K (mais frio que o chao em agosto), em grupos de >= 4 pixels vizinhos.
Depois do nascer do Sol (00:03-02:00), FY-4B GHI (105 E) a cada ~5 min: refletancia em 1,38 um / cos(sza) = gelo alto (o chao nao
aparece, o vapor o esconde); razao 1,61/0,645 um = fase (gelo ~0,5; gotas ~0,8-0,9; chao nu > 1).
FY-2H: o 3,75 um nao serve para isto. Passos de 1-8 K nos topos frios, deslocado para cima dos outros tres, e as 16:30-17:00
cai em todos os pixels e temperaturas de uma vez (defeito do canal, nao gotas). Fica no JSON, fora da figura.
O GHI zera os sinais mais fracos: antes de ~00:20 a refletancia em 1,38 um sai baixa demais.
Uso: python -E -s rosenfeld_noite.py
"""
import json
import os
import sys
from datetime import datetime, timedelta

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "polares"))
sys.path.insert(0, os.path.join(AQUI, "..", "fengyun"))
import colapso_fy_him as C  # noqa: E402
import modis_2230_colapso as M  # noqa: E402
from nuvem_antes_c_multibanda import planck, zenite_solar  # noqa: E402
est = C.est
SAIDA = os.path.join(C.RAIZ, "data", "processed", "rosenfeld_noite")
FAIXAS = np.arange(215, 291, 5.0)
SPLIT = 1.5
LAM = {"Himawari": None, "GK-2A": 3.83, "FY-2H": 3.75, "MODIS": 3.788}


def perfil(T, t39, lam, m, nmin=8):
    L = planck(lam, t39)
    out = []
    for a, b in zip(FAIXAS[:-1], FAIXAS[1:]):
        k = m & (T >= a) & (T < b) & np.isfinite(L)
        if k.sum() >= nmin:
            e = L[k] / planck(lam, T[k])
            eb = L[k].mean() / planck(lam, T[k]).mean()
            out.append({"T": float((a + b) / 2), "n": int(k.sum()), "e39": round(float(eb), 3),
                        "p25": round(float(np.percentile(e, 25)), 3), "p75": round(float(np.percentile(e, 75)), 3),
                        "btd": round(float(np.median(t39[k] - T[k])), 2)})
    return out


def nativo(sat, ref):
    """pixels nativos (sem reamostrar) num raio de 60 km da posicao aparente de um topo a 9 km sobre a fonte"""
    if sat == "Himawari":
        im = C.Him(ref); s = im.s["B13"]
        if "B07" not in im.s:
            return None
        sub = (0.0, s["sub_lon"]); lam = im.s["B07"]["lambda_um"]
        f = lambda la, lo: C.hsd.ll2cl(la, lo, s["sub_lon"], s["cfac"], s["lfac"], s["coff"], s["loff"])
        c0, l0 = 1, s["lin0"]
        T, t39 = s["tb"], C.tb_39(im.s["B07"]["rad"].astype(float), lam)
        t12 = im.s["B15"]["tb"] if "B15" in im.s else None
    elif sat == "GK-2A":
        im = C.GK(ref); m = im.m; sub = (0.0, m["sub_lon"]); lam = 3.83
        f = lambda la, lo: C.gkr.ll2cl(la, lo, m["sub_lon"], m["cfac"], m["lfac"], m["coff"], m["loff"])
        c0, l0 = m["col0"], m["lin0"]
        T, t39, t12 = im.tb["ir105"], im.tb.get("sw038"), im.tb.get("ir123")
    else:
        im = C.FY(ref[0], ref[1]); sub = (im.slat, im.slon); lam = 3.75
        f = lambda la, lo: C.fy.ll2lc(la, lo, im.d, im.dl, im.dc)[::-1]
        c0, l0 = 0, 0
        T, t39, t12 = (im.d["tb"][k] for k in ("IR1", "IR4", "IR2"))
    if t39 is None:
        return None
    # lat/lon verdadeira (topo a 9 km) -> pixel; pixels unicos da grade fina
    la, lo = np.meshgrid(np.arange(27.6, 28.96, 0.008), np.arange(84.75, 86.29, 0.008), indexing="ij")
    d = est.km(C.CENTRO[0], C.CENTRO[1], la, lo)
    ap = est.aparente(la, lo, np.full(la.shape, 9.0), *sub)
    c, l = f(*ap)
    ci = np.rint(c - c0).astype(int); li = np.rint(l - l0).astype(int)
    ok = (d < 60) & (li >= 0) & (ci >= 0) & (li < T.shape[0]) & (ci < T.shape[1])
    _, u = np.unique(li[ok] * 100000 + ci[ok], return_index=True)
    li, ci, d = li[ok][u], ci[ok][u], d[ok][u]
    g = lambda a: None if a is None else np.asarray(a, float)[li, ci]
    return im.t, lam, g(T), g(t39), g(t12), d


def gotas(T, t39, lam, m):
    e = planck(lam, t39) / planck(lam, T)
    k = m & (T >= 240) & (T < 268) & np.isfinite(e)
    return {"n": int(k.sum()), "n_gotas": int((e[k] < 0.90).sum()), "e39_min": round(float(e[k].min()), 2) if k.any() else None}


def controle_tibete(t):
    from scipy import ndimage
    im = C.Him(t); s = im.s["B13"]; lam = im.s["B07"]["lambda_um"]
    la, lo = np.meshgrid([30.0, 35.0], [82.0, 95.0], indexing="ij")
    c, l = C.hsd.ll2cl(la, lo, s["sub_lon"], s["cfac"], s["lfac"], s["coff"], s["loff"])
    i0, i1 = int(max(l.min() - s["lin0"], 0)), int(l.max() - s["lin0"]); j0, j1 = int(c.min()), int(c.max())
    T = s["tb"][i0:i1, j0:j1].astype(float)
    e = planck(lam, C.tb_39(im.s["B07"]["rad"][i0:i1, j0:j1].astype(float), lam)) / planck(lam, T)
    f = (T >= 243) & (T < 258) & np.isfinite(e)
    lb, n = ndimage.label(f & (e < 0.90))
    tam = np.bincount(lb.ravel())[1:]
    return {"hora": im.t.strftime("%H:%M"), "n": int(f.sum()), "n_gotas_em_grupos": int(tam[tam >= 4].sum()),
            "maior_grupo_px": int(tam.max()) if n else 0}


def ghi():
    import h5py
    la, lo = np.meshgrid(np.arange(27.6, 28.96, .01), np.arange(84.75, 86.29, .01), indexing="ij")
    d = est.km(C.CENTRO[0], C.CENTRO[1], la, lo)
    out = []
    for f in C.glob.glob(os.path.join(C.GHI_DIR, "*_FDI-_*.HDF")):
        if not "20260826000200" <= os.path.basename(f).split("_")[9] <= "20260826020000":
            continue
        im = C.GHI(f)
        with h5py.File(f, "r") as h:
            for k in (4, 5, 6):
                dn = h["Data/NOMChannel%02d" % k][:].astype(int); cal = h["Calibration/CALChannel%02d" % k][:].astype(float)
                v = np.full(dn.shape, np.nan); ok = (dn >= 0) & (dn < cal.size); v[ok] = cal[dn[ok]]
                im.tb["c%d" % k] = v
        g = {k: im.amostra(la, lo, np.full(la.shape, 9.0), k) for k in im.tb}
        mu = np.cos(np.radians(zenite_solar(28.28, 85.52, im.t)))
        e = {"hora": im.t.strftime("%H:%M:%S"), "mu": round(float(mu), 3)}
        for nome, m in (("fonte", d < 5), ("gelo", (d < 75) & (g["t11"] < 235))):
            if m.sum() > 20:
                q = {k: float(np.nanmedian(g[k][m])) for k in g}
                e[nome] = {"t11": round(q["t11"], 1), "r138": round(q["c5"] / mu, 4), "razao": round(q["c6"] / q["c4"], 2) if q["c4"] > 0.01 else None}
        out.append(e)
    return sorted(out, key=lambda e: e["hora"])


def modis():
    S = M.carregar()
    d = est.km(C.CENTRO[0], C.CENTRO[1], S["lat"], S["lon"])
    return S, d


def main():
    os.makedirs(SAIDA, exist_ok=True)
    resumo = json.load(open(os.path.join(C.RAIZ, "data", "processed", "estereo_fy2h_himawari", "estereo_resumo.json"), encoding="utf-8"))
    im = []
    t = datetime(2026, 8, 25, 17, 0)
    while t <= datetime(2026, 8, 26, 0, 50):
        if C.arq_him(t, "B13"):
            im.append(("Himawari", t))
        if os.path.exists(os.path.join(C.GK_DIR, "gk2a_%s.npz" % t.strftime("%Y%m%d_%H%M"))):
            im.append(("GK-2A", t))
        t += timedelta(minutes=10)
    for k, v in sorted(resumo.items()):
        if "20260825_1600" <= k <= "20260826_0030":
            nv = v.get("navegacao") or {}
            im.append(("FY-2H", (k, (nv.get("dl", 1.75), nv.get("dc", 1.5)))))
    res = []
    for sat, ref in im:
        r = nativo(sat, ref)
        if r is None:
            continue
        tt, lam, T, t39, t12, d = r
        sp = None if t12 is None else T - t12
        e = {"sat": sat, "hora": tt.strftime("%Y-%m-%d %H:%M:%S"), "sza": round(float(zenite_solar(28.28, 85.52, tt)), 1), "split": sp is not None}
        for nome, raio in (("r10", 10), ("r60", 60)):
            m = (d < raio) & np.isfinite(T)
            e[nome] = {"n": int(m.sum()), "Tb_med": round(float(np.median(T[m])), 1), "Tb_min": round(float(T[m].min()), 1),
                       "todos": perfil(T, t39, lam, m, 4 if raio == 10 else 8)}
            if sp is not None:
                o = m & (sp < SPLIT)
                e[nome]["split_med"] = round(float(np.nanmedian(sp[m])), 2)
                e[nome]["opacos"] = perfil(T, t39, lam, o, 4 if raio == 10 else 8)
        e["gotas_60km"] = gotas(T, t39, lam, d < 60)
        res.append(e)
    try:
        S, d = modis()
        T, t39, t12 = S["b31"], S["b20"], S["b32"]
        e = {"sat": "MODIS", "hora": "2026-08-25 22:34:17", "sza": 108.0, "split": True}
        for nome, raio in (("r10", 10), ("r60", 60)):
            m = (d < raio) & np.isfinite(T)
            e[nome] = {"n": int(m.sum()), "Tb_med": round(float(np.median(T[m])), 1), "Tb_min": round(float(T[m].min()), 1),
                       "split_med": round(float(np.nanmedian((T - t12)[m])), 2),
                       "todos": perfil(T, t39, 3.788, m), "opacos": perfil(T, t39, 3.788, m & (T - t12 < SPLIT))}
        e["gotas_60km"] = gotas(T, t39, 3.788, d < 60)
        res.append(e)
    except Exception as x:
        print("MODIS:", repr(x))
    res.sort(key=lambda e: e["hora"])
    tib = [controle_tibete(datetime(2026, 8, 25, h, m)) for h in range(17, 24) for m in (0, 30) if (h, m) <= (23, 0)]
    G = ghi()
    json.dump({"noite": res, "controle_tibete": tib, "ghi": G}, open(os.path.join(SAIDA, "rosenfeld_noite.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    N = [e for e in res if e["hora"] < "2026-08-25 23:25"]
    for sat in LAM:
        L = [e for e in N if e["sat"] == sat]
        q = [e["gotas_60km"] for e in L]
        print(sat, "imagens", len(L), "pixels 240-268 K", sum(x["n"] for x in q), "gotas", sum(x["n_gotas"] for x in q),
              "e39 min", min(x["e39_min"] for x in q if x["e39_min"] is not None), L[0]["hora"][11:16], L[-1]["hora"][11:16])
    print("Tibete", [(x["hora"], x["n"], x["n_gotas_em_grupos"], x["maior_grupo_px"]) for x in tib])
    for e in G[::4]:
        print(e)
    figura(N, G)


def figura(N, G):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.6))
    cor = {"Himawari": "#1f5fa8", "GK-2A": "#1a7f37", "FY-2H": "#cf222e", "MODIS": "#1f2328"}
    vistos = set()
    for e in N:
        if e["sat"] == "FY-2H":
            continue
        p = [x for x in e["r60"]["todos"] if x["T"] >= 235]
        ax[0].plot([x["e39"] for x in p], [x["T"] for x in p], "-", color=cor[e["sat"]], lw=2.5 if e["sat"] == "MODIS" else 0.7,
                   alpha=1 if e["sat"] == "MODIS" else 0.5, label=None if e["sat"] in vistos else e["sat"])
        vistos.add(e["sat"])
    ax[0].axvspan(0.6, 0.9, color="#fde8d4", lw=0); ax[0].text(0.75, 237, "gotas", ha="center", fontsize=9)
    ax[0].set_xlim(0.6, 3); ax[0].set_ylim(275, 234); ax[0].set_xlabel("emissividade aparente em 3,9 µm"); ax[0].set_ylabel("temperatura do topo (K)")
    ax[0].set_title("Noite, 60 km em torno da fonte (17:00-23:20)", fontsize=10); ax[0].legend(frameon=False, fontsize=8)
    h = lambda e: int(e["hora"][:2]) * 60 + int(e["hora"][3:5]) + int(e["hora"][6:]) / 60
    for a, k, tit in ((ax[1], "r138", "Gelo alto: refletância em 1,38 µm (GHI)"), (ax[2], "razao", "Fase: razão 1,61 / 0,645 µm (GHI)")):
        for nome, c, r in (("fonte", "#bc4c00", "fonte (5 km)"), ("gelo", "#1f5fa8", "nuvem < 235 K (75 km)")):
            L = [e for e in G if nome in e and e[nome][k] is not None and e["mu"] > 0.06]
            a.plot([h(e) for e in L], [e[nome][k] for e in L], "-", color=c, lw=2, label=r)
        a.axvspan(12, 72, color="#eaeef2", zorder=0); a.set_title(tit, fontsize=10); a.set_xlabel("UTC, 26/08 (faixa: colapso da bigorna)")
        a.set_xticks(range(0, 121, 30)); a.set_xticklabels(["00:00", "00:30", "01:00", "01:30", "02:00"]); a.set_ylim(0); a.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(SAIDA, "rosenfeld_noite.png"), dpi=120)


if __name__ == "__main__":
    main()
