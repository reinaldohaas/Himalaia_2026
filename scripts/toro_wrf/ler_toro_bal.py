# -*- coding: utf-8 -*-
"""
Junta as linhas "toro_bal" (modulo toro_wrf 4.4, ibal = 1) de todos os rsl.error.* de uma rodada e escreve um CSV com a massa
trocada por processo em cada 5 min, media nas colunas a ate raio_bal_km da fonte (mm = kg/m2).
A hora e o FIM da faixa, em horas desde 25/08 00 UTC. A ultima faixa da rodada nao sai (so e escrita no passo seguinte).
  python3 ler_toro_bal.py <pasta da rodada> <dominio> <saida.csv>
"""
import glob, os, sys
P = ["chuva_de_goticulas", "contato", "bigg", "qiihr", "riming_gelo", "riming_neve", "riming_graupel", "riming_granizo",
     "chuva_congela", "agua_solta", "deposicao", "sublimacao", "derretimento"]
pasta, dom, saida = sys.argv[1], int(sys.argv[2]), sys.argv[3]
S = {}
for f in sorted(glob.glob(os.path.join(pasta, "rsl.error.*"))):
    for l in open(f, errors="replace"):
        if l.startswith("toro_bal "):
            # largura fixa: id i2, hora f9.4, ncol i6, 13 valores es12.4
            x = l.rstrip("\n")[9:]
            if int(x[:2]) != dom: continue
            h, n, v = round(float(x[2:11]), 4), int(x[11:17]), [float(x[17 + 12 * k:29 + 12 * k]) for k in range(13)]
            a = S.setdefault(h, [0, [0.0] * 13]); a[0] += n; a[1] = [p + q for p, q in zip(a[1], v)]
if not S: sys.exit("nenhuma linha toro_bal do d%02d em %s" % (dom, pasta))
if len({a[0] for a in S.values()}) != 1: sys.exit("numero de colunas muda entre as faixas: %s" % sorted({a[0] for a in S.values()}))
with open(saida, "w") as g:
    g.write("hora_fim_UTC,colunas," + ",".join(p + "_mm" for p in P) + "\n")
    for h, (n, v) in sorted(S.items()):
        m = int(round(h * 60)); g.write("%02d:%02d,%d," % (m // 60 % 24, m % 60, n) + ",".join("%.5g" % (q / n) for q in v) + "\n")
tot = [sum(a[1][k] for a in S.values()) / a0 for k in range(13) for a0 in [next(iter(S.values()))[0]]]
print("total (mm):", ", ".join("%s %.3g" % z for z in zip(P, tot)))
