# -*- coding: utf-8 -*-
"""Figura do gelo_ens_da.py: topo da nuvem (modelo x satelites) e gelo na coluna da fonte; membro 19 em destaque.
  python gelo_ens_da_fig.py <pasta com os npz>"""
import os
import sys
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as md
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gelo_ens_da as g

O = g.obs(); fig, ax = plt.subplots(2, 1, figsize=(9, 6.6), sharex=True)
D = lambda x: [datetime.fromtimestamp(v) for v in x]
for n, ini in enumerate(("202608252200", "202608260000", "202608260040")):
    z = np.load(os.path.join(sys.argv[1], "gelo2d_%s.npz" % ini)); f = g.km(z["XLAT"], z["XLONG"], g.FONTE) <= 5
    t = np.array([g.hm(h) for h in z["hora"]]); k = t >= (g.hm("2026-08-26_01:30") if n == 2 else 0); T = D(t[k])
    tb = g.tb_olr(z["OLR"])[..., f].mean(-1)[:, k]
    ge = (z["col_QICE"] + z["col_QSNOW"] + z["col_QGRAUP"] + z["col_QHAIL"])[..., f].mean(-1)[:, k] * g.AREA / 1e6
    for a, y in zip(ax, (tb, ge)):
        a.plot(T, y.T, color="#c9ced4", lw=.8, label=["outros membros"] + [None] * 19 if n == 0 else None)
        a.plot(T, y.mean(0), color="#57606a", lw=2, ls="--", label="média dos 20" if n == 0 else None)
        a.plot(T, y[list(z["membro"]).index("m19")], color="#1f5fa8", lw=2.4, label="membro 19" if n == 0 else None)
to = np.arange(g.hm("2026-08-25_22:00"), g.hm("2026-08-26_02:01"), 300)
ax[0].plot(D(to), O(to)[0], color="#cf222e", lw=2.4, label="satélites (Himawari-9 e GK-2A)")
for a in ax:
    for x, y in (("2026-08-25_22:22", "2026-08-25_22:52"), ("2026-08-26_00:12", "2026-08-26_01:12")):
        a.axvspan(*D([g.hm(x), g.hm(y)]), color="#eaeef2", zorder=0)
    a.spines[["top", "right"]].set_visible(False); a.grid(alpha=.25)
ax[0].invert_yaxis(); ax[0].set_ylabel("temperatura do topo (K)\nfrio para cima"); ax[0].legend(frameon=False, fontsize=8, loc="lower left")
ax[1].set_ylabel("gelo na nuvem (mil toneladas)"); ax[1].set_xlabel("hora UTC, 25–26/08/2026 (faixas: os dois episódios do colapso)")
ax[1].xaxis.set_major_formatter(md.DateFormatter("%H:%M")); ax[1].set_ylim(0)
fig.suptitle("Gelo na nuvem sobre a fonte (raio de 5 km) no WRF assimilado, 3 km", fontsize=11); fig.tight_layout()
fig.savefig(os.path.join(g.OUT, "gelo_ens_da.png"), dpi=130)
