"""Manter os dados frescos: quando alguém abre a plataforma e o boletim já tem mais de 4 horas, pede ao GitHub
que corra o boletim agora (o processo «Boletim diário», que demora cerca de um minuto e meio).

Porquê: o GitHub corre os processos marcados quando tem tempo livre, às vezes com horas de atraso, e às vezes salta
um. O boletim está marcado de 3 em 3 horas e a visita que mantém a plataforma acordada também o pede quando está
velho; este pedido, feito pela primeira pessoa que chega, é a terceira rede.

Precisa de GITHUB_TOKEN_ACTUALIZAR nos segredos do Streamlit: um «fine-grained personal access token» só para o
repositório ete-platform, com a permissão «Actions: Read and write» e mais nenhuma. Sem ele, nada acontece (a
plataforma continua a mostrar o boletim que tem, com a hora). O repositório vem de GITHUB_REPOSITORIO
(por defeito EzequiasMiocha/ete-platform). Nunca pede duas vezes: não pede se houver um boletim em curso ou
pedido há menos de 45 minutos.
"""

from __future__ import annotations

from datetime import datetime, timezone

import inscricoes

LIMITE_HORAS = 4                      # a bulletin older than this asks for a new one
INTERVALO_MINUTOS = 45                # never ask again while one is running or was asked for less than this ago
PROCESSO = "boletim_diario.yml"
EM_CURSO = {"queued", "in_progress", "waiting", "requested", "pending"}


def pedir(horas_desde_a_emissao: float, sessao=None, agora: datetime | None = None) -> str:
    """'em dia' (fresh enough), 'sem chave' (no token: nothing to do), 'a actualizar' (a run is under way or has
    just finished), 'pedido' (a new run was asked for now) or 'erro' (GitHub did not answer as expected)."""
    if horas_desde_a_emissao <= LIMITE_HORAS:
        return "em dia"
    token = inscricoes.definicao("GITHUB_TOKEN_ACTUALIZAR").strip()
    if not token:
        return "sem chave"
    if sessao is None:
        import requests

        sessao = requests
    repo = inscricoes.definicao("GITHUB_REPOSITORIO", "EzequiasMiocha/ete-platform").strip() or "EzequiasMiocha/ete-platform"
    base = f"https://api.github.com/repos/{repo}/actions/workflows/{PROCESSO}"
    cabecalhos = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    agora = agora or datetime.now(timezone.utc)
    try:
        r = sessao.get(f"{base}/runs?per_page=1", headers=cabecalhos, timeout=10)
        if r.status_code != 200:
            return "erro"
        corridas = r.json().get("workflow_runs", [])
        if corridas:
            ultima = corridas[0]
            criada = datetime.fromisoformat(ultima["created_at"].replace("Z", "+00:00"))
            if ultima.get("status") in EM_CURSO or (agora - criada).total_seconds() < INTERVALO_MINUTOS * 60:
                return "a actualizar"
        r = sessao.post(f"{base}/dispatches", headers=cabecalhos, json={"ref": "main"}, timeout=10)
        return "pedido" if r.status_code == 204 else "erro"
    except Exception:
        return "erro"
