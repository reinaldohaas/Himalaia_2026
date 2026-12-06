# -*- coding: utf-8 -*-
"""
Baixa do NSIDC (Earthdata Cloud) os granulos ICESat-2 que cruzam a caixa do sitio (28,15-28,40 N; 85,40-85,65 E)
de jun/2025 a dez/2026: ATL06 (gelo terrestre, segmentos de 40 m) e ATL08 (terreno e dossel, 100 m) de todas as
passagens, e ATL03 (fotons) so das passagens escolhidas em ATL03_ESCOLHIDOS. A lista vem do CMR na hora; nada e
fixado no codigo alem da caixa e do periodo. Token pelo earthdata_chave.py. Destino: data/raw/icesat2/<produto>/
(fora do repositorio). Grava data/raw/icesat2/granulos_cmr_<produtos>.json com a lista consultada.
Uso: python icesat2_baixar.py [ATL06 ATL08 ATL03 ...]
"""
import json
import os
import sys

import requests

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from earthdata_chave import sessao  # noqa: E402

CAIXA = "85.40,28.15,85.65,28.40"                      # O,S,L,N
PERIODO = "2025-06-01T00:00:00Z,2026-12-31T23:59:59Z"
DEST = r"C:\Users\haas\github\Himalaia_2026\data\raw\icesat2"
# ATL03 (centenas de MB a GB por granulo): so a ultima passagem antes do evento na trilha 1369 (a mesma da passagem
# pos-evento de 11/09/2026) e a ultima passagem antes do evento em qualquer trilha (13/08/2026).
ATL03_ESCOLHIDOS = ["ATL03_20260612200708_13693102", "ATL03_20260813171106_09273202"]
# A busca espacial do CMR perde granulos (ex.: 29/08/2026, trilha 1163, e 13/08/2026, trilha 0927, ambos ausentes da
# busca por caixa). Por isso tambem se busca pelo nome: trilha (RGT) + regiao do granulo das trilhas que cruzam a caixa
# (1163 e 0218 na regiao 06, 0927 na regiao 02), de qualquer ciclo dentro do PERIODO.
TRILHAS_NOME = ["*_1163??06_*", "*_0218??06_*", "*_0927??02_*"]


def cmr(produto):
    es = []
    for extra in [{"bounding_box": CAIXA}] + [{"readable_granule_name": p, "options[readable_granule_name][pattern]": "true"}
                                              for p in TRILHAS_NOME]:
        r = requests.get("https://cmr.earthdata.nasa.gov/search/granules.json",
                         params=dict({"short_name": produto, "provider": "NSIDC_CPRD", "temporal": PERIODO,
                                      "page_size": 500, "sort_key": "start_date"}, **extra), timeout=120)
        r.raise_for_status()
        es += r.json()["feed"]["entry"]
    out, vistos = [], set()
    for e in sorted(es, key=lambda e: e["time_start"]):
        if e["producer_granule_id"] in vistos:
            continue
        vistos.add(e["producer_granule_id"])
        url = [l["href"] for l in e.get("links", []) if l["href"].startswith("https") and l["href"].endswith(".h5")]
        if url:
            out.append({"nome": e["producer_granule_id"], "inicio": e["time_start"], "mb": float(e.get("granule_size", 0)),
                        "url": url[0]})
    return out


def main(produtos):
    s = sessao()
    lista = {}
    for p in produtos:
        gs = cmr(p)
        if p == "ATL03":
            gs = [g for g in gs if any(g["nome"].startswith(a) for a in ATL03_ESCOLHIDOS)]
        lista[p] = gs
        print(p, len(gs), "granulos, %.0f MB" % sum(g["mb"] for g in gs), flush=True)
    os.makedirs(DEST, exist_ok=True)
    json.dump(lista, open(os.path.join(DEST, "granulos_cmr_%s.json" % "_".join(produtos)), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    for p, gs in lista.items():
        d = os.path.join(DEST, p)
        os.makedirs(d, exist_ok=True)
        for g in gs:
            f = os.path.join(d, g["nome"])
            if os.path.exists(f):
                print("ja existe", g["nome"], flush=True)
                continue
            with s.get(g["url"], stream=True, timeout=1200) as r:
                if r.status_code != 200 or "html" in r.headers.get("Content-Type", ""):
                    print(g["nome"], "recusado:", r.status_code, r.headers.get("Content-Type"), flush=True)
                    continue
                with open(f + ".part", "wb") as h:
                    for b in r.iter_content(1 << 22):
                        h.write(b)
            os.replace(f + ".part", f)
            print("baixado", g["nome"], "%.1f MB" % (os.path.getsize(f) / 1e6), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["ATL06", "ATL08", "ATL03"])
