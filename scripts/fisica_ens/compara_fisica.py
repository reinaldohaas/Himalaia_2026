# -*- coding: utf-8 -*-
"""
Compara os sub-ensembles de fisica (fisica_ens.sh) com o Himawari e entre si (so leitura).

Entram so os experimentos com <ens_fis>/<EXP>/OK. Para cada tempo hx_<T>/hx/hx.npz (gravado pelo hx_himawari.py):
  d = O - media(Hx); s = espalhamento dos membros; R = erro da observacao.
  R e o MESMO para todos os experimentos: o erro do controle (A0_controle) na mesma observacao. O erro simetrico do hx
  depende da nuvem do proprio ensemble; com R proprio, um experimento com nuvem espuria aumentaria o proprio R e seria
  menos penalizado.
  So entram as observacoes presentes em todos os experimentos naquele tempo (mesma amostra).
  Por canal (8, 9, 13) e nuvem (0 ceu limpo / 1 nuvem no Himawari): vies, rms, espalhamento, consistencia
  rms / sqrt(media(R^2 + s^2)), log-verossimilhanca gaussiana media ll = -0,5 [ln(2 pi v) + d^2 / v], v = R^2 + s^2,
  e o CRPS do ensemble (nao depende de R).
Diferenca para o controle: media por tempo e intervalo de 90 % por bootstrap circular em blocos moveis de BLOCO tempos
consecutivos (os tempos sao saidas a cada 20 min da mesma rodada e sao autocorrelacionados).
Sobre o sitio, por tempo, a partir dos recortes (recorta_sitio.py): SLW, GR, gelo pequeno (QICE + QSNOW) e a
temperatura de glaciacao dos topos (T da camada mais baixa, entre os topos, em que o gelo passa de 50 % da agua
condensada), para comparar com o T-re do amanhecer (~ -40 C).

  python3 compara_fisica.py <ens_fis> <saida.txt>
"""
import glob
import os
import sys

import numpy as np

CONTROLE = "A0_controle"
NBOOT, BLOCO = 2000, 3
SITIO = (28.271, 85.515)
G, KAPPA, T0 = 9.81, 287.04 / 1004.5, 273.15


def carrega(ens_fis):
    exps = {}
    for d in sorted(glob.glob(os.path.join(ens_fis, "*"))):
        if not os.path.exists(os.path.join(d, "OK")):
            continue
        tempos = {}
        for h in sorted(glob.glob(os.path.join(d, "hx_*", "hx", "hx.npz"))):
            z = np.load(h)
            tempos[h.split(os.sep)[-3][3:]] = {k: z[k] for k in ("idx", "o", "hx", "erro", "canal", "nuvem", "lat", "lon")}
        if tempos:
            exps[os.path.basename(d)] = tempos
    return exps


def alinha(exps, t):
    """para o tempo t: idx comum e, por experimento, a posicao dessas observacoes nos arrays dele"""
    comum = set.intersection(*[set(e[t]["idx"].tolist()) for e in exps.values()])
    comum = np.array(sorted(comum))
    pos = {}
    for n, e in exps.items():
        mapa = {v: k for k, v in enumerate(e[t]["idx"].tolist())}
        pos[n] = np.array([mapa[v] for v in comum], dtype=int)
    return comum, pos


def crps(hx, o):
    """CRPS do ensemble por observacao: E|X - o| - 0,5 E|X - X'|"""
    a = np.abs(hx - o[:, None]).mean(axis=1)
    b = np.abs(hx[:, :, None] - hx[:, None, :]).mean(axis=(1, 2))
    return a - 0.5 * b


def bootstrap(dif, rng):
    n = len(dif)
    if n == 0:
        return np.nan, np.nan
    L = min(BLOCO, n)
    nb = int(np.ceil(n / L))
    med = []
    for _ in range(NBOOT):
        ini = rng.integers(0, n, nb)
        idx = np.concatenate([(np.arange(L) + s) % n for s in ini])[:n]
        med.append(dif[idx].mean())
    return np.percentile(med, [5, 95])


GRUPOS = {"filtro": (8, 9, 13), "fase": (11, 15)}       # as bandas do filter e as novas, sensiveis a fase
R_BTD = 1.5     # K: erro de uma diferenca de bandas na superobservacao (ruido e heterogeneidade 5x5); valor inicial
CLASSES_TB13 = ((0, 220), (220, 235), (235, 250))           # K: topos muito frios, frios e medios


def trincas(lat, lon, can, o, hx):
    """superobservacoes com B11, B13 e B15 na mesma posicao (mesma caixa e mesma paralaxe, pela Tb13):
    (Tb13 obs, BTD11-13 obs, BTD13-15 obs, BTD11-13 dos membros, BTD13-15 dos membros)"""
    chave = {}
    for k, (a, b, c) in enumerate(zip(np.round(lat, 4), np.round(lon, 4), can)):
        if c in (11, 13, 15):
            chave.setdefault((a, b), {})[int(c)] = k
    out = []
    for d in chave.values():
        if len(d) == 3:
            i11, i13, i15 = d[11], d[13], d[15]
            out.append((o[i13], o[i11] - o[i13], o[i13] - o[i15], hx[i11] - hx[i13], hx[i13] - hx[i15]))
    return out


def secao_fase(btd):
    L = ["4) Fase no topo a noite: BTD11-13 = Tb(8,6 um) - Tb(10,4 um) e BTD13-15 = Tb(10,4) - Tb(12,4 um), nas superobservacoes "
         "com nuvem, por classe de Tb13 observada. Gelo tende a dar BTD11-13 maior que agua; particulas pequenas, BTD13-15 maior.",
         "   obs = media observada; mod = media da media do ensemble; rms = rms(obs - mod); crps do ensemble (menor = melhor)",
         "   Ressalva: o RTTOV usa o proprio tamanho de particula (nao o do NSSL); o que vem do modelo e a divisao entre agua e gelo.",
         "%-22s %-10s %6s | %7s %7s %6s %6s | %7s %7s %6s %6s" % ("experimento", "Tb13 (K)", "n", "obs11", "mod11", "rms", "crps",
                                                                "obs15", "mod15", "rms", "crps")]
    for n, tr in btd.items():
        if not tr:
            L.append("   %-22s sem trincas B11/B13/B15" % n)
            continue
        t13 = np.array([x[0] for x in tr]); o1 = np.array([x[1] for x in tr]); o2 = np.array([x[2] for x in tr])
        m1 = np.array([x[3] for x in tr]); m2 = np.array([x[4] for x in tr])
        for a, b in CLASSES_TB13:
            k = (t13 >= a) & (t13 < b)
            if not k.any():
                continue
            r1 = np.sqrt(((o1[k] - m1[k].mean(axis=1)) ** 2).mean()); r2 = np.sqrt(((o2[k] - m2[k].mean(axis=1)) ** 2).mean())
            L.append("%-22s %3d-%-6d %6d | %7.2f %7.2f %6.2f %6.2f | %7.2f %7.2f %6.2f %6.2f" % (
                n, a, b, k.sum(), o1[k].mean(), m1[k].mean(), r1, crps(m1[k], o1[k]).mean(),
                o2[k].mean(), m2[k].mean(), r2, crps(m2[k], o2[k]).mean()))
    return L


def temperatura(z):
    mu = z["MU"] + z["MUB"]
    p = z["ZNU"][:, None, None] * mu[None] + float(np.ravel(z["P_TOP"])[0])
    th = z["THM"] if "THM" in z else z["T"]
    return (th + 300.0) * (p / 1e5) ** KAPPA, mu


def sitio(z):
    t, mu = temperatura(z)
    dm = mu[None] * np.abs(z["DNW"])[:, None, None] / G
    area = float(z["DX"]) ** 2
    lat, lon = z["XLAT"], z["XLONG"]
    dist = np.hypot((lon - SITIO[1]) * 111.195 * np.cos(np.radians(SITIO[0])), (lat - SITIO[0]) * 111.195)
    j, i = np.unravel_index(np.argmin(dist), dist.shape)
    anfi = np.zeros_like(dist, bool); anfi[j - 1:j + 2, i - 1:i + 2] = True
    zero = np.zeros_like(z["QCLOUD"])
    liq = z["QCLOUD"] + z["QRAIN"]
    gelo_p = z["QICE"] + z.get("QSNOW", zero)
    gr = z["QGRAUP"] + (z["QHAIL"] if "QHAIL" in z else zero)
    r = {}
    for nome, w in (("anfi", anfi), ("15km", dist <= 15.0)):
        r[nome + "_SLW"] = (liq * (t < T0) * dm)[:, w].sum() * area
        r[nome + "_GR"] = (gr * dm)[:, w].sum() * area
        r[nome + "_GP"] = (gelo_p * dm)[:, w].sum() * area
    # temperatura de glaciacao, no sentido do T-re: so particulas de nuvem (QCLOUD contra QICE + QSNOW), sem chuva nem
    # graupel, que caem e poriam "gelo" perto de 0 C. Por faixa de 5 K de 0 a -50 C no disco de 15 km, onde ha > 1e-5 kg/kg:
    # a faixa mais quente em que o gelo passa de 50 %
    w = dist <= 15.0
    cond = (z["QCLOUD"] + gelo_p)[:, w]; gel = gelo_p[:, w]; tc = t[:, w] - T0
    ok = cond > 1e-5
    tg = np.nan
    for t1 in np.arange(0, -50, -5.0):                      # faixas de 5 K, como as do T-re
        k = ok & (tc <= t1) & (tc > t1 - 5)
        if k.sum() >= 5 and gel[k].sum() / cond[k].sum() > 0.5:
            tg = t1 - 2.5
            break
    r["Tglac"] = tg
    r.update(pistao(z, gelo_p + gr, dm, area, anfi, dist <= 15.0))
    return r


def pistao(z, gelo, dm, area, anfi, d15):
    """Sinais do pistao de gelo descendo a encosta, a partir do vento vertical e do gelo (QICE + QSNOW + QGRAUP + QHAIL):
      gelo_baixo: massa de gelo (kg) nos primeiros 2 km acima do terreno, na janela anfi e no disco de 15 km;
      w_min: a descendente mais forte (m/s) nos primeiros 3 km acima do terreno, no disco de 15 km;
      F_desc: fluxo de gelo carregado pelas descendentes (kg/s, negativo = para baixo) entre 1 e 2 km acima do terreno,
              no disco de 15 km, so a parte advectiva (q rho w com w < 0); a queda propria das particulas nao entra,
              porque o recorte nao guarda a velocidade terminal.
    Sem W, PH ou HGT no recorte, devolve NaN."""
    nan = {"anfi_gelo_baixo": np.nan, "15km_gelo_baixo": np.nan, "w_min": np.nan, "F_desc": np.nan}
    if not all(k in z for k in ("W", "PH", "PHB", "HGT")):
        return nan
    zw = (z["PH"] + z["PHB"]) / G                            # niveis W (nz + 1)
    dz = np.diff(zw, axis=0)
    agl = 0.5 * (zw[:-1] + zw[1:]) - z["HGT"][None]
    wm = 0.5 * (z["W"][:-1] + z["W"][1:])
    m = gelo * dm * area                                     # kg por celula
    r = {"anfi_gelo_baixo": m[:, anfi][agl[:, anfi] < 2000].sum(),
         "15km_gelo_baixo": m[:, d15][agl[:, d15] < 2000].sum()}
    k3 = (agl < 3000)[:, d15]
    r["w_min"] = float(wm[:, d15][k3].min()) if k3.any() else np.nan
    camada = ((agl >= 1000) & (agl < 2000))[:, d15]
    if camada.any():
        fl = (m / dz * np.minimum(wm, 0.0))[:, d15]           # kg/s por celula e nivel: massa / espessura * w
        nniv = max(int(round(camada.sum() / d15.sum())), 1)   # niveis por coluna na camada, em media
        r["F_desc"] = float(fl[camada].sum() / nniv)
    else:
        r["F_desc"] = np.nan
    return r


def secao_pistao(series):
    """Quando cada experimento esvazia o reservatorio e solta o gelo: na media dos membros, o tempo da maior queda de SLW
    entre duas saidas (janela anfi), o do maximo de gelo nos 2 km de baixo (15 km), o da descendente mais forte e o do
    fluxo descendente mais forte; e quantos membros tem o maximo de gelo baixo entre 02:00 e 03:00 (colapso 02:52)."""
    L = ["5) Pistao de gelo (media dos membros): maior queda de SLW anfi entre saidas, maximo de gelo nos 2 km de baixo "
         "(15 km), descendente mais forte e fluxo descendente mais forte; sinal sismico precursor ~02:35, colapso 02:52:16",
         "%-22s %-24s %-24s %-20s %-22s %s" % ("experimento", "queda SLW (kg, hora)", "max gelo<2km (kg, hora)",
                                             "w_min (m/s, hora)", "F_desc (kg/s, hora)", "membros c/ max 02-03")]
    for n, s in series.items():
        if len(s) < 2:
            L.append("   %-22s menos de 2 saidas" % n)
            continue
        datas = [x[0] for x in s]
        slw = np.array([x[1]["anfi_SLW"] for x in s]); gb = np.array([x[1]["15km_gelo_baixo"] for x in s])
        wmn = np.array([x[1]["w_min"] for x in s]); fd = np.array([x[1]["F_desc"] for x in s])
        dq = np.diff(slw); iq = int(np.argmin(dq))
        hora = lambda i: datas[i][-4:-2] + ":" + datas[i][-2:]
        ig = int(np.nanargmax(gb)) if np.isfinite(gb).any() else None
        iw = int(np.nanargmin(wmn)) if np.isfinite(wmn).any() else None
        idf = int(np.nanargmin(fd)) if np.isfinite(fd).any() else None
        # por membro: hora do maximo de gelo baixo
        nm = len(s[0][2]); c = 0
        for m in range(nm):
            g = np.array([x[2][m]["15km_gelo_baixo"] if m < len(x[2]) else np.nan for x in s])
            if np.isfinite(g).any() and "0200" <= datas[int(np.nanargmax(g))][-4:] <= "0300":
                c += 1
        f = lambda v, i, fmt: (fmt % v[i] + " " + hora(i)) if i is not None else "-"
        L.append("%-22s %-24s %-24s %-20s %-22s %d/%d" % (
            n, "%9.2e %s" % (dq[iq], hora(iq + 1)), f(gb, ig, "%9.2e"), f(wmn, iw, "%6.2f"), f(fd, idf, "%9.2e"), c, nm))
    return L


def main():
    ens_fis, saida = sys.argv[1:3]
    exps = carrega(ens_fis)
    if CONTROLE not in exps:
        sys.exit("falta o controle %s completo (com OK) em %s" % (CONTROLE, ens_fis))
    L = ["Sub-ensembles de fisica contra o Himawari-9 (so experimentos completos)"]
    for n, e in exps.items():
        ts = sorted(e)
        L.append("   %-22s %2d tempos (%s a %s)" % (n, len(ts), ts[0], ts[-1]))
    tempos = sorted(set.intersection(*[set(e) for e in exps.values()]))
    L += ["   tempos comuns a todos: %d" % len(tempos), ""]

    acum = {n: {} for n in exps}            # (canal, nuvem) -> listas
    serie = {n: {g: {"ll": [], "crps": []} for g in GRUPOS} for n in exps}
    btd = {n: [] for n in exps}             # trincas B11/B13/B15 de cada superobservacao com nuvem
    for t in tempos:
        comum, pos = alinha(exps, t)
        if len(comum) == 0:
            continue
        rc = exps[CONTROLE][t]
        R = rc["erro"][pos[CONTROLE]]
        can = rc["canal"][pos[CONTROLE]]; nuv = rc["nuvem"][pos[CONTROLE]]; o = rc["o"][pos[CONTROLE]]
        for n, e in exps.items():
            hx = e[t]["hx"][pos[n]]
            d = o - hx.mean(axis=1); s2 = hx.var(axis=1, ddof=1); v = R ** 2 + s2
            ll = -0.5 * (np.log(2 * np.pi * v) + d ** 2 / v); cr = crps(hx, o)
            k = np.isin(can, GRUPOS["filtro"])
            serie[n]["filtro"]["ll"].append(ll[k].mean() if k.any() else np.nan)
            serie[n]["filtro"]["crps"].append(cr[k].mean() if k.any() else np.nan)
            # grupo "fase": sobre as DIFERENCAS B11-B13 e B13-B15 das trincas, nao sobre a Tb absoluta de B11 e B15, que
            # segue a do B13 e mediria de novo a posicao e a cobertura da nuvem; erro fixo R_BTD nas diferencas
            tr = trincas(rc["lat"][pos[CONTROLE]], rc["lon"][pos[CONTROLE]], can, o, hx)
            btd[n].extend(tr)
            if tr:
                ob = np.concatenate([[x[1] for x in tr], [x[2] for x in tr]])
                mb = np.concatenate([[x[3] for x in tr], [x[4] for x in tr]])
                db = ob - mb.mean(axis=1); vb = R_BTD ** 2 + mb.var(axis=1, ddof=1)
                serie[n]["fase"]["ll"].append((-0.5 * (np.log(2 * np.pi * vb) + db ** 2 / vb)).mean())
                serie[n]["fase"]["crps"].append(crps(mb, ob).mean())
            else:
                serie[n]["fase"]["ll"].append(np.nan); serie[n]["fase"]["crps"].append(np.nan)
            for c in (8, 9, 11, 13, 15):
                for u in (0, 1):
                    k = (can == c) & (nuv == u)
                    if k.any():
                        a = acum[n].setdefault((c, u), {"d": [], "s": [], "v": [], "ll": [], "cr": []})
                        a["d"].append(d[k]); a["s"].append(np.sqrt(s2[k])); a["v"].append(v[k]); a["ll"].append(ll[k]); a["cr"].append(cr[k])

    L.append("1) Juntando os tempos (R do controle em todos): vies = media(O - Hx), rms, esp, cons = rms / sqrt(media(R2+s2)), "
             "ll (maior = melhor), crps (menor = melhor)")
    L.append("%-22s %-4s %-5s %7s %7s %7s %6s %6s %8s %7s" % ("experimento", "can", "nuvem", "n", "vies", "rms", "esp", "cons", "ll", "crps"))
    for n in exps:
        for (c, u), a in sorted(acum[n].items()):
            d, s, v, ll, cr = (np.concatenate(a[x]) for x in ("d", "s", "v", "ll", "cr"))
            rms = np.sqrt((d ** 2).mean())
            L.append("%-22s B%02d  %-5d %7d %7.2f %7.2f %6.2f %6.2f %8.3f %7.2f" % (
                n, c, u, len(d), d.mean(), rms, s.mean(), rms / np.sqrt(v.mean()), ll.mean(), cr.mean()))
    L.append("")
    L.append("2) Diferenca para o controle por tempo (ll: > 0 = melhor; crps: < 0 = melhor), com intervalo de 90 %% por bootstrap "
             "circular em blocos de %d tempos" % BLOCO)
    rng = np.random.default_rng(20260826)
    for n in exps:
        if n == CONTROLE:
            continue
        for g in GRUPOS:
            for m, melhor in (("ll", 1), ("crps", -1)):
                dif = np.array(serie[n][g][m]) - np.array(serie[CONTROLE][g][m])
                dif = dif[np.isfinite(dif)]
                if len(dif) == 0:
                    L.append("   %-22s %-6s %-4s sem observacoes" % (n, g, m))
                    continue
                lo, hi = bootstrap(dif, rng)
                if melhor * lo > 0 and melhor * hi > 0:
                    sig = "melhor"
                elif melhor * lo < 0 and melhor * hi < 0:
                    sig = "pior"
                else:
                    sig = "indistinguivel"
                L.append("   %-22s %-6s %-4s %+9.4f  [%+9.4f, %+9.4f]  %s" % (n, g, m, dif.mean(), lo, hi, sig))
    L.append("   filtro = Tb das bandas 8, 9, 13 (R do controle); fase = diferencas B11-B13 e B13-B15 nas trincas com nuvem "
             "(R = %.1f K)" % R_BTD)
    L.append("")
    L += secao_fase(btd)
    L.append("")
    L.append("3) Sobre o sitio, por tempo (media dos membros [min - max]): SLW e GR na janela anfi (kg) e Tglac (C) = "
             "temperatura de glaciacao no disco de 15 km; o T-re do amanhecer (01:30-02:50) deu ~ -40 C")
    series = {}
    for n in sorted(exps):
        L.append("   %s" % n)
        arqs = sorted(glob.glob(os.path.join(ens_fis, n, "recortes", "m*", "*.npz")))
        datas = sorted(set(os.path.basename(a)[:-4] for a in arqs))
        series[n] = []
        for dt in datas:
            rs = [sitio(dict(np.load(a))) for a in sorted(glob.glob(os.path.join(ens_fis, n, "recortes", "m*", dt + ".npz")))]
            q = lambda k: "%8.2e [%8.2e-%8.2e]" % (np.mean([r[k] for r in rs]), min(r[k] for r in rs), max(r[k] for r in rs))
            tg = np.array([r["Tglac"] for r in rs])
            tgs = "%6.1f (%d/%d membros com glaciacao)" % (np.nanmedian(tg), np.isfinite(tg).sum(), len(tg)) if np.isfinite(tg).any() else "     - (nenhum membro glacia)"
            L.append("     %s  SLW %s  GR %s  Tglac %s" % (dt, q("anfi_SLW"), q("anfi_GR"), tgs))
            med = {k: float(np.nanmean([r[k] for r in rs])) for k in rs[0]}
            L.append("     %s  pistao: gelo<2km anfi %8.2e  15km %8.2e kg | w_min %6.2f m/s | F_desc %9.2e kg/s" % (
                " " * len(dt), med["anfi_gelo_baixo"], med["15km_gelo_baixo"], med["w_min"], med["F_desc"]))
            series[n].append((dt, med, rs))
    L.append("")
    L += secao_pistao(series)
    txt = "\n".join(L) + "\n"
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    open(saida, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
