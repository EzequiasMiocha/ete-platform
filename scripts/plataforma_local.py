"""Abre a plataforma neste computador, com as chaves do ficheiro .env (para testar o WhatsApp sem as pôr no Streamlit).

    .venv/bin/python scripts/plataforma_local.py            # http://localhost:8599
    .venv/bin/python scripts/plataforma_local.py --porta 8600

Corre a cópia de publicação (deploy/ete-plataforma), que tem o boletim de hoje, e junta-lhe as definições do .env
da raiz do projecto (ETE_SUBSCRITORES, SUPABASE_URL, SUPABASE_SERVICE_KEY, WHATSAPP_TOKEN, WHATSAPP_PHONE_ID...).
Assim, durante os testes, a plataforma pública continua a dizer «As inscrições abrem em breve» e só este computador
inscreve números (no Supabase) e envia a pergunta das boas-vindas.

Inscrições e contas neste computador: sem ETE_SUBSCRITORES=supabase no .env, ficam na base de dados do projecto,
data/private/subscritores.db (a mesma que scripts/ver_subscritores.py lê e o envio dos alertas usa), e não na cópia
de publicação. Outro ficheiro: ETE_SUBSCRITORES_DB no .env.
Para trazer antes o boletim de hoje: .venv/bin/python scripts/publicar_plataforma.py --verificar (não envia nada).
Para fechar: Ctrl+C.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACOTE = ROOT / "deploy" / "ete-plataforma"


def main() -> int:
    p = argparse.ArgumentParser(description="Abre a plataforma neste computador com as chaves do .env.")
    p.add_argument("--porta", type=int, default=8599)
    a = p.parse_args()
    ambiente = dict(os.environ)
    ficheiro = ROOT / ".env"
    if ficheiro.exists():
        from dotenv import dotenv_values

        lidas = {k: v for k, v in dotenv_values(ficheiro).items() if v}
        ambiente.update(lidas)
        print(f"definições do .env: {', '.join(sorted(lidas))}", flush=True)           # only the names, never the values
    pasta = PACOTE if (PACOTE / "plataforma" / "app.py").exists() else ROOT
    # the copy in deploy/ would otherwise keep its own database file: sign-ups made here must land in the project's
    # database, where ver_subscritores.py and the alert run look for them
    if ambiente.get("ETE_SUBSCRITORES", "sqlite").strip().lower() != "supabase":
        ambiente.setdefault("ETE_SUBSCRITORES_DB", str(ROOT / "data" / "private" / "subscritores.db"))
        print(f"inscrições e contas: {ambiente['ETE_SUBSCRITORES_DB']}", flush=True)
    else:
        print("inscrições e contas: Supabase", flush=True)
    print(f"a abrir http://localhost:{a.porta} (a partir de {pasta.relative_to(ROOT) if pasta != ROOT else 'projecto'}); Ctrl+C para fechar", flush=True)
    return subprocess.call([sys.executable, "-m", "streamlit", "run", "plataforma/app.py", "--server.port", str(a.porta), "--server.headless", "true",
                            "--browser.gatherUsageStats", "false"], cwd=pasta, env=ambiente)


if __name__ == "__main__":
    sys.exit(main())
