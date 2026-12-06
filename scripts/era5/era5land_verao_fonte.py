# -*- coding: utf-8 -*-
"""
O verao de 2026 foi quente sobre a fonte? Refaz a conta com o ERA5-Land, porque dois artigos discordam:
  Roy et al. (2026): agosto e monção de 2026 entre os mais quentes de 26 anos (climatologia 2001-2025);
  Li et al. (2026): tres meses antes da ruptura com 8,11 C, contra 8,44 C de media em 1951-2025.
Dados: ERA5-Land (0,1 grau) pelo arquivo do Open-Meteo, elevation=nan (sem correcao de altitude), media diaria em UTC.
A chuva do ERA5-Land vem vazia nesse servico e nao e usada.
Uso: python era5land_verao_fonte.py   (guarda a serie em data/raw/era5land_verao/; saida em data/processed/era5land_verao/)
"""
import json
import os
import time

import numpy as np
import pandas as pd
import requests

RAW = r"C:\Users\haas\github\Himalaia_2026\data\raw\era5land_verao"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "processed", "era5land_verao")
CELULAS = [(28.3, 85.5), (28.3, 85.6), (28.2, 85.5), (28.2, 85.6)]
JANELAS = {"3 meses (26/05-25/08)": ("05-26", "08-25"), "junho": ("06-01", "06-30"), "julho": ("07-01", "07-31"),
           "1-25 de agosto": ("08-01", "08-25"), "julho + 1-25/08": ("07-01", "08-25"), "ultimos 7 dias (19-25/08)": ("08-19", "08-25")}


def baixa(la, lo):
    f = os.path.join(RAW, "era5land_%.1f_%.1f.json" % (la, lo))
    if not os.path.exists(f):
        r = None
        for k in range(5):
            r = requests.get("https://archive-api.open-meteo.com/v1/archive", timeout=300, params={
                "latitude": la, "longitude": lo, "start_date": "1951-01-01", "end_date": "2026-08-31", "models": "era5_land",
                "daily": "temperature_2m_mean,precipitation_sum,snowfall_sum", "timezone": "GMT", "elevation": "nan"})
            if r.status_code == 200:
                break
            print(r.status_code, r.text[:200]); time.sleep(65)
        r.raise_for_status()
        os.makedirs(RAW, exist_ok=True)
        open(f, "w").write(r.text)
    j = json.load(open(f))
    d = pd.DataFrame(j["daily"]); d.index = pd.to_datetime(d.pop("time"))
    print("celula pedida %.1f/%.1f, devolvida %.3f/%.3f, altitude %s, faltas %d" % (la, lo, j["latitude"], j["longitude"], j.get("elevation"),
                                                                                  d["temperature_2m_mean"].isna().sum()))
    return d


def janela(s, a, b, f):
    m = s.index.strftime("%m-%d"); x = s[(m >= a) & (m <= b)]
    return getattr(x.groupby(x.index.year), f)()


def main():
    os.makedirs(OUT, exist_ok=True)
    D = {"%.1f/%.1f" % c: baixa(*c) for c in CELULAS}
    T = pd.concat([d["temperature_2m_mean"] for d in D.values()], axis=1); T.columns = list(D); T["media das 4"] = T.mean(axis=1)
    res = {}
    for nome, S, f in (("T (C)", T, "mean"),):
        for c in ("28.3/85.5", "media das 4"):
            print("\n%s, %s\n%-27s %7s %9s %9s %9s  %s" % (nome, c, "janela", "2026", "1951-2025", "1991-2020", "2001-2025", "posto de 2026 (1 = maior)"))
            for j, (a, b) in JANELAS.items():
                y = janela(S[c], a, b, f); v = y[2026]
                m = [y.loc[p:q].mean() for p, q in ((1951, 2025), (1991, 2020), (2001, 2025))]
                p76, p26 = int((y > v).sum() + 1), int((y.loc[2001:2026] > v).sum() + 1)
                x = y.loc[1951:2025]; tend = float(np.polyfit(x.index, x.values, 1)[0] * 10)
                res["%s | %s | %s" % (nome, c, j)] = dict(v2026=round(v, 2), medias=[round(q, 2) for q in m], posto_76=p76, posto_26=p26, tend_dec=round(tend, 3),
                                                          dp_2001_2025=round(float(y.loc[2001:2025].std()), 2))
                print("%-27s %7.2f %9.2f %9.2f %9.2f  %d de 76; %d de 26 (desde 2001); tendencia %+.2f/dec" % (j, v, *m, p76, p26, tend))
    json.dump(res, open(os.path.join(OUT, "era5land_verao.json"), "w"), indent=1)
    print()
    for c in ("28.3/85.5", "media das 4"):
        x = T[c].loc["2026-08-15":"2026-08-26"]
        m = T.index.strftime("%m-%d")
        posto = [int((T[c][(m == d.strftime("%m-%d"))] > v).sum() + 1) for d, v in x.items()]
        print(c, "dia: T (posto em 76)", ", ".join("%d: %.1f (%d)" % (d.day, v, p) for (d, v), p in zip(x.items(), posto)))
        r7 = T[c].rolling(7).mean(); v = r7["2026-08-25"]
        mx = r7[T.index.month.isin([6, 7, 8])].groupby(r7[T.index.month.isin([6, 7, 8])].index.year).max()
        y = janela(T[c], "08-19", "08-25", "mean").sort_values(ascending=False)
        print("  19-25/08: maiores anos", y.head(4).round(2).to_dict(), "; desvio padrao 2001-2025 %.2f" % y[y.index.isin(range(2001, 2026))].std())
        print("  semana de 19-25/08/2026 contra o maximo de 7 dias de cada verao: %d anos tiveram semana mais quente; maximo de 2026 = %.2f" % ((mx.loc[:2025] > v).sum(), mx[2026]))
        res["semana | " + c] = dict(v2026=round(float(v), 2), maiores={int(k): round(float(q), 2) for k, q in y.head(4).items()}, anos_com_semana_mais_quente_no_verao=int((mx.loc[:2025] > v).sum()))
    json.dump(res, open(os.path.join(OUT, "era5land_verao.json"), "w"), indent=1)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    S = T["media das 4"]; m = S.index.strftime("%m-%d"); dias = pd.date_range("2026-05-26", "2026-08-31")
    A = np.array([[S.get(pd.Timestamp(a, d.month, d.day), np.nan) for d in dias] for a in range(2001, 2026)])
    sv = lambda v: pd.Series(v).rolling(5, center=True, min_periods=1).mean()
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.fill_between(dias, sv(np.percentile(A, 10, 0)), sv(np.percentile(A, 90, 0)), color="#d0d7de", label="10% a 90% dos anos, 2001–2025")
    ax.plot(dias, sv(A.mean(0)), color="#57606a", lw=2, label="média 2001–2025")
    ax.plot(dias, S.loc[dias], color="#cf222e", lw=2, label="2026")
    ax.axvline(pd.Timestamp("2026-08-26 02:52"), color="k", ls="--", lw=1); ax.text(pd.Timestamp("2026-08-25"), 0.6, "ruptura", ha="right", fontsize=9)
    ax.set_ylabel("temperatura média diária (°C)"); ax.set_title("ERA5-Land sobre a fonte (média de 4 células): junho frio, julho e agosto quentes", fontsize=11)
    ax.legend(frameon=False, loc="upper left", fontsize=9); ax.grid(alpha=0.25); ax.spines[["top", "right"]].set_visible(False)
    import matplotlib.dates as md; ax.xaxis.set_major_formatter(md.DateFormatter("%d/%m"))
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "era5land_verao.png"), dpi=130)
    T.to_csv(os.path.join(RAW, "T.csv"))


if __name__ == "__main__":
    main()
