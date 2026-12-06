# -*- coding: utf-8 -*-
"""
Leitura da chave da API do Planet a cada execucao, sem imprimir nem gravar.

Ordem de procura:
  1. variavel de ambiente PL_API_KEY do processo;
  2. variavel de usuario PL_API_KEY no registro do Windows (HKCU\\Environment), para valer sem reiniciar o app;
  3. arquivo %USERPROFILE%\\.planet\\api_key (uma linha), fora do repositorio.

Gravacao (feita pelo pesquisador, uma vez, no PowerShell; a chave e digitada num prompt e nao fica no historico):
  $k = Read-Host 'Chave do Planet' -AsSecureString
  [Environment]::SetEnvironmentVariable('PL_API_KEY', [Net.NetworkCredential]::new('', $k).Password, 'User')

Uso nos scripts:
  from planet_chave import sessao
  s = sessao()            # requests.Session autenticada (Basic, chave como usuario)
  python planet_chave.py  # so diz se a chave foi encontrada e se a API aceita, sem mostrar a chave
"""
import os

API = "https://api.planet.com/data/v1"


def chave():
    k = os.environ.get("PL_API_KEY")
    if not k and os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                k = winreg.QueryValueEx(h, "PL_API_KEY")[0]
        except OSError:
            k = None
    if not k:
        f = os.path.join(os.path.expanduser("~"), ".planet", "api_key")
        if os.path.exists(f):
            k = open(f, encoding="utf-8").read().strip()
    if not k:
        raise RuntimeError("chave do Planet nao encontrada (PL_API_KEY ou ~/.planet/api_key)")
    return k


def sessao():
    import requests
    s = requests.Session()
    s.auth = (chave(), "")
    return s


if __name__ == "__main__":
    try:
        s = sessao()
    except RuntimeError as e:
        print(e)
        raise SystemExit(1)
    r = s.get(API, timeout=60)
    print("chave encontrada; resposta da API do Planet:", r.status_code, "(200 = aceita)")
