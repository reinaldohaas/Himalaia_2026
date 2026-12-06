# -*- coding: utf-8 -*-
"""
Baixa do LAADS o granulo Aqua MODIS de 26/08/2026 22:30 UTC (dia 237), o unico de 1 km dentro do 1o episodio do
colapso da bigorna: MYD021KM (radiancias, 36 bandas), MYD03 (geolocalizacao), MYD06_L2 (fase, topo e propriedades da
nuvem) e MYD35_L2 (mascara). Token pelo earthdata_chave.py. Destino: data/raw/modis_2230/ (fora do repositorio).
Uso: python modis_2230_baixar.py [HHMM ...]   (padrao: 2230)
"""
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from earthdata_chave import sessao  # noqa: E402

BASE = "https://ladsweb.modaps.eosdis.nasa.gov/archive/allData/61/%s/2026/237/"
PRODUTOS = ["MYD03", "MYD35_L2", "MYD06_L2", "MYD021KM"]
DEST = r"C:\Users\haas\github\Himalaia_2026\data\raw\modis_2230"


def main(horas):
    s = sessao()
    os.makedirs(DEST, exist_ok=True)
    for p in PRODUTOS:
        r = s.get(BASE % p + ".json", timeout=120)
        if r.status_code != 200:
            print(p, "listagem recusada:", r.status_code)
            continue
        nomes = [x["name"] for x in r.json().get("content", [])] if isinstance(r.json(), dict) else [x["name"] for x in r.json()]
        for hhmm in horas:
            alvo = [n for n in nomes if re.match(r"%s\.A2026237\.%s\." % (re.escape(p), hhmm), n)]
            for n in alvo:
                f = os.path.join(DEST, n)
                if os.path.exists(f):
                    print("ja existe", n)
                    continue
                with s.get(BASE % p + n, stream=True, timeout=600) as g:
                    if g.status_code != 200 or "html" in g.headers.get("Content-Type", ""):
                        print(n, "recusado:", g.status_code, g.headers.get("Content-Type"))
                        continue
                    with open(f + ".part", "wb") as h:
                        for b in g.iter_content(1 << 20):
                            h.write(b)
                os.replace(f + ".part", f)
                print("baixado", n, "%.1f MB" % (os.path.getsize(f) / 1e6), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["2230"])
