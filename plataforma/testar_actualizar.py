"""Teste do pedido de actualização (actualizar.py), com um GitHub falso: nada vai para a internet.

    cd plataforma && python testar_actualizar.py
"""

import os
import sys
from datetime import datetime, timedelta, timezone

import actualizar as A

falhas = 0
AGORA = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)


def check(nome: str, ok: bool, detalhe: str = "") -> None:
    global falhas
    falhas += 0 if ok else 1
    print(f"{'ok   ' if ok else 'FALHA'} {nome}" + (f"  ({detalhe})" if detalhe and not ok else ""))


class GitHubFalso:
    def __init__(self, corridas=None, codigo_get=200, codigo_post=204):
        self.corridas, self.codigo_get, self.codigo_post, self.pedidos = corridas or [], codigo_get, codigo_post, []

    class R:
        def __init__(self, codigo, dados=None):
            self.status_code, self.dados = codigo, dados or {}

        def json(self):
            return self.dados

    def get(self, url, headers, timeout):
        self.pedidos.append(("GET", url, headers))
        return self.R(self.codigo_get, {"workflow_runs": self.corridas})

    def post(self, url, headers, json, timeout):
        self.pedidos.append(("POST", url, headers, json))
        return self.R(self.codigo_post)


def corrida(estado: str, minutos_atras: float) -> dict:
    return {"status": estado, "created_at": (AGORA - timedelta(minutes=minutos_atras)).isoformat().replace("+00:00", "Z")}


os.environ.pop("GITHUB_TOKEN_ACTUALIZAR", None)
gh = GitHubFalso()
check("boletim com 3 horas: em dia, sem perguntar nada ao GitHub", A.pedir(3, gh, AGORA) == "em dia" and gh.pedidos == [])
check("boletim velho mas sem chave: nada acontece", A.pedir(9, gh, AGORA) == "sem chave" and gh.pedidos == [])

os.environ["GITHUB_TOKEN_ACTUALIZAR"] = "chave-de-teste"
gh = GitHubFalso([corrida("completed", 300)])
check("boletim velho, última corrida há 5 horas: pede uma nova", A.pedir(9, gh, AGORA) == "pedido", str(gh.pedidos))
post = [p for p in gh.pedidos if p[0] == "POST"]
check("o pedido vai para o processo do boletim, no ramo main, com a chave",
      len(post) == 1 and post[0][1].endswith("/repos/EzequiasMiocha/ete-platform/actions/workflows/boletim_diario.yml/dispatches")
      and post[0][3] == {"ref": "main"} and post[0][2]["Authorization"] == "Bearer chave-de-teste", str(post))
gh = GitHubFalso([corrida("in_progress", 2)])
check("um boletim já em curso: não pede outro", A.pedir(9, gh, AGORA) == "a actualizar" and not any(p[0] == "POST" for p in gh.pedidos))
gh = GitHubFalso([corrida("completed", 20)])
check("um boletim acabado há 20 minutos: espera que o Streamlit o mostre, não pede outro",
      A.pedir(9, gh, AGORA) == "a actualizar" and not any(p[0] == "POST" for p in gh.pedidos))
gh = GitHubFalso([])
check("sem corridas nenhumas: pede", A.pedir(9, gh, AGORA) == "pedido")
check("chave errada ou sem permissão: erro, sem rebentar", A.pedir(9, GitHubFalso(codigo_get=401), AGORA) == "erro"
      and A.pedir(9, GitHubFalso([corrida("completed", 300)], codigo_post=403), AGORA) == "erro")


class SemRede:
    def get(self, *a, **k):
        raise ConnectionError("sem rede")


check("sem rede: erro, sem rebentar", A.pedir(9, SemRede(), AGORA) == "erro")
os.environ["GITHUB_REPOSITORIO"] = "outra/conta"
gh = GitHubFalso([])
A.pedir(9, gh, AGORA)
check("o repositório pode mudar nos segredos", gh.pedidos[0][1].startswith("https://api.github.com/repos/outra/conta/"))
os.environ.pop("GITHUB_REPOSITORIO")
os.environ.pop("GITHUB_TOKEN_ACTUALIZAR")

print("ACTUALIZAÇÃO SEM ERROS" if not falhas else f"{falhas} ERRO(S)")
sys.exit(1 if falhas else 0)
