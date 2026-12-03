"""Pede ao GitHub um boletim agora, a partir deste computador (sem esperar pela hora marcada).

    .venv/bin/python scripts/pedir_boletim.py

O GitHub corre os processos marcados quando tem tempo livre e às vezes salta-os. Este comando escreve a hora em
pedidos/boletim.txt no repositório de publicação e envia-o com a chave de publicação (~/.ssh/ete_github_deploy):
o envio desse ficheiro faz correr o «Boletim diário» logo (cerca de um minuto e meio), e a plataforma actualiza-se
sozinha a seguir. Não muda mais nada. Pára sem enviar se a pasta de publicação tiver alterações por registar.
Internet: poucos KB.
"""

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

PACOTE = Path(__file__).resolve().parents[1] / "deploy" / "ete-plataforma"


def git(*args: str, limite: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=PACOTE, capture_output=True, text=True, timeout=limite)


def main() -> int:
    if git("status", "--porcelain").stdout.strip():
        print("A pasta deploy/ete-plataforma tem alterações por registar: publique-as primeiro (scripts/publicar_plataforma.py).")
        return 1
    if git("fetch", "origin").returncode or git("merge", "--ff-only", "origin/main").returncode:
        print("Não foi possível trazer o que está no GitHub (sem internet, ou a pasta divergiu). Nada foi enviado.")
        return 1
    pedido = PACOTE / "pedidos" / "boletim.txt"
    pedido.parent.mkdir(exist_ok=True)
    agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    pedido.write_text(f"Boletim pedido a partir do computador do projecto em {agora}\n")
    git("add", "pedidos/boletim.txt")
    git("commit", "-q", "-m", f"Pedido de boletim ({agora})")
    envio = git("push", "origin", "main")
    if envio.returncode:
        print(envio.stderr.strip()[-400:])
        print("O envio falhou. Nada mudou no GitHub.")
        return 1
    print("Pedido enviado. Em GitHub > Actions > Boletim diário aparece uma corrida nova; dentro de 2 a 3 minutos a plataforma mostra o boletim novo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
