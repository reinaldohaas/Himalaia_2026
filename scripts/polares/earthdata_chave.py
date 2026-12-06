# -*- coding: utf-8 -*-
"""
Leitura do token do Earthdata (NASA EDL) a cada execucao, sem imprimir nem gravar. Serve ao LAADS (MODIS/VIIRS) e ao
NSIDC (ICESat-2).

Ordem de procura:
  1. variavel de ambiente EARTHDATA_TOKEN do processo;
  2. variavel de usuario EARTHDATA_TOKEN no registro do Windows (HKCU\\Environment);
  3. arquivo %USERPROFILE%\\.earthdata\\token (uma linha), fora do repositorio.

Gravacao (feita pelo pesquisador, uma vez): gerar o token em https://urs.earthdata.nasa.gov (menu "Generate Token") e,
no PowerShell, colar no prompt (nao fica no historico):
  $k = Read-Host 'Token do Earthdata' -AsSecureString
  [Environment]::SetEnvironmentVariable('EARTHDATA_TOKEN', [Net.NetworkCredential]::new('', $k).Password, 'User')

Uso:
  from earthdata_chave import sessao
  s = sessao()                 # requests.Session com "Authorization: Bearer <token>"
  python earthdata_chave.py    # so diz se o token foi achado e se o LAADS aceita, sem mostrar o token
"""
import os


def token():
    k = os.environ.get("EARTHDATA_TOKEN")
    if not k and os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                k = winreg.QueryValueEx(h, "EARTHDATA_TOKEN")[0]
        except OSError:
            k = None
    if not k:
        f = os.path.join(os.path.expanduser("~"), ".earthdata", "token")
        if os.path.exists(f):
            k = open(f, encoding="utf-8").read().strip()
    if not k:
        raise RuntimeError("token do Earthdata nao encontrado (EARTHDATA_TOKEN ou ~/.earthdata/token)")
    return k


def sessao():
    import requests
    s = requests.Session()
    s.headers["Authorization"] = "Bearer " + token()
    return s


if __name__ == "__main__":
    try:
        s = sessao()
    except RuntimeError as e:
        print(e)
        raise SystemExit(1)
    u = "https://ladsweb.modaps.eosdis.nasa.gov/archive/allData/61/MYD35_L2/2026/237/"
    r = s.get(u, timeout=60, headers={"Range": "bytes=0-0"})
    print("token encontrado; resposta do LAADS:", r.status_code, "(200/206 = aceito)")
