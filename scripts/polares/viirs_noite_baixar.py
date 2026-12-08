# -*- coding: utf-8 -*-
"""
Baixa do LAADS as cinco passagens noturnas do VIIRS (375 m) sobre a tempestade de 25/08/2026 (dia 237): radiancias das
bandas I (02IMG) e geolocalizacao (03IMG). Token pelo earthdata_chave.py. Destino: data/raw/viirs_noite/ (fora do repositorio).
Uso: python -E -s viirs_noite_baixar.py [--listar]
"""
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from earthdata_chave import sessao  # noqa: E402

BASE = "https://ladsweb.modaps.eosdis.nasa.gov/archive/allData/%s/%s/2026/237/"
PASSES = [("VNP", "1906"), ("VJ1", "1924"), ("VJ2", "2012"), ("VNP", "2048"), ("VJ1", "2106")]
COLECOES = ["5201", "5200", "5202"]
DEST = r"C:\Users\haas\github\Himalaia_2026\data\raw\viirs_noite"


def listar(s, prod):
    for c in COLECOES:
        r = s.get(BASE % (c, prod) + ".json", timeout=120)
        if r.status_code == 200 and "json" in r.headers.get("Content-Type", ""):
            j = r.json()
            j = j.get("content", []) if isinstance(j, dict) else j
            if j:
                return c, j
    return None, []


def main(so_listar):
    s = sessao()
    os.makedirs(DEST, exist_ok=True)
    falta = 0
    for sat in ("VNP", "VJ1", "VJ2"):
        for tipo in ("03IMG", "02IMG"):
            prod = sat + tipo
            col, lista = listar(s, prod)
            for hhmm in [h for p, h in PASSES if p == sat]:
                alvo = [x for x in lista if re.match(r"%s\.A2026237\.%s\.\d+\.\d+\.nc$" % (prod, hhmm), x["name"])]
                if not alvo:
                    print("FALTA", prod, hhmm, "colecao", col, "itens", len(lista), flush=True)
                    falta += 1
                for x in alvo:
                    n, tam = x["name"], int(x.get("size") or 0)
                    f = os.path.join(DEST, n)
                    if so_listar or os.path.exists(f):
                        print("listado" if so_listar else "ja existe", col, n, "%.0f MB" % (tam / 1e6), flush=True)
                        continue
                    with s.get(BASE % (col, prod) + n, stream=True, timeout=600) as g:
                        if g.status_code != 200 or "html" in g.headers.get("Content-Type", ""):
                            print("FALTA", n, "recusado:", g.status_code, g.headers.get("Content-Type"), flush=True)
                            falta += 1
                            continue
                        with open(f + ".part", "wb") as h:
                            for b in g.iter_content(1 << 20):
                                h.write(b)
                    if tam and os.path.getsize(f + ".part") != tam:
                        print("FALTA", n, "incompleto", os.path.getsize(f + ".part"), "de", tam, flush=True)
                        falta += 1
                        continue
                    os.replace(f + ".part", f)
                    print("baixado", n, "%.0f MB" % (os.path.getsize(f) / 1e6), flush=True)
    print("fim; faltas:", falta)


if __name__ == "__main__":
    main("--listar" in sys.argv)
