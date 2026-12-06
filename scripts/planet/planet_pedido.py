# -*- coding: utf-8 -*-
"""
Pedido (Orders API v2) das cenas PlanetScope do antes/depois sobre a fonte, recortadas na caixa do macico, e download.

Produto: refletancia de superficie 4 bandas + UDM2 (bundle analytic_sr_udm2; se faltar, analytic_udm2).
Recorte: 85,46-85,58 E x 28,23-28,34 N (~143 km2 por cena).
Gasta cota do Planet: so rodar 'pedir' com o acordo do pesquisador (dado em 05/12/2026 para as 6 cenas abaixo).

Uso:
  python planet_pedido.py pedir     # cria o pedido e grava o id em data/raw/planet/pedido_antes_depois.json
  python planet_pedido.py baixar    # espera o pedido ficar pronto e baixa para data/raw/planet/antes_depois/
Os links de download sao assinados: nao sao impressos nem gravados.
"""
import json
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from planet_chave import sessao  # noqa: E402

ORDERS = "https://api.planet.com/compute/ops/orders/v2"
RAW = os.path.join(r"C:\Users\haas\github\Himalaia_2026\data\raw", "planet")
REG = os.path.join(RAW, "pedido_antes_depois.json")
DEST = os.path.join(RAW, "antes_depois")
CENAS = ["20260812_053438_04_24e9", "20260825_050024_11_2558", "20260826_054456_67_251f",
         "20260828_045742_14_2544", "20260929_054029_41_253d", "20260930_053943_14_253b"]
AOI = {"type": "Polygon", "coordinates": [[[85.46, 28.23], [85.58, 28.23], [85.58, 28.34], [85.46, 28.34], [85.46, 28.23]]]}


def pedir(s):
    corpo = {"name": "lhende_antes_depois_gelo",
             "products": [{"item_ids": CENAS, "item_type": "PSScene", "product_bundle": "analytic_sr_udm2,analytic_udm2"}],
             "tools": [{"clip": {"aoi": AOI}}]}
    r = s.post(ORDERS, json=corpo, timeout=120)
    if r.status_code >= 300:
        print("pedido recusado:", r.status_code, r.text[:800])
        raise SystemExit(1)
    o = r.json()
    os.makedirs(RAW, exist_ok=True)
    json.dump({"id": o["id"], "cenas": CENAS, "criado": o.get("created_on")}, open(REG, "w"), indent=1)
    print("pedido criado:", o["id"], "estado:", o.get("state"))


def baixar(s):
    oid = json.load(open(REG))["id"]
    while True:
        o = s.get("%s/%s" % (ORDERS, oid), timeout=120).json()
        st = o.get("state")
        print(time.strftime("%H:%M:%S"), "estado:", st, flush=True)
        if st in ("success", "partial"):
            break
        if st in ("failed", "cancelled"):
            print(json.dumps(o.get("error_hints") or o.get("last_message"), ensure_ascii=False)[:800])
            raise SystemExit(1)
        time.sleep(60)
    os.makedirs(DEST, exist_ok=True)
    for res in o["_links"].get("results", []):
        nome = res["name"]
        f = os.path.join(DEST, nome.replace("/", "__"))
        if os.path.exists(f):
            continue
        with s.get(res["location"], stream=True, timeout=600) as r:
            r.raise_for_status()
            with open(f + ".part", "wb") as g:
                for b in r.iter_content(1 << 20):
                    g.write(b)
        os.replace(f + ".part", f)
        print("baixado", os.path.basename(f), "%.1f MB" % (os.path.getsize(f) / 1e6), flush=True)
    print("fim; estado", o.get("state"), o.get("last_message"))


if __name__ == "__main__":
    s = sessao()
    {"pedir": pedir, "baixar": baixar}[sys.argv[1]](s)
