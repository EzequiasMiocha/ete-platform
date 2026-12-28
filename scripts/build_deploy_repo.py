"""Monta (ou actualiza) o repositório de publicação em deploy/ete-plataforma/ (GitHub: EzequiasMiocha/ete-platform).

    .venv/bin/python scripts/build_deploy_repo.py

O repositório tem a plataforma a funcionar SEM este computador e, desde 24/11/2026, o projecto inteiro organizado
para quem o quiser compreender:

  plataforma/          a aplicação Streamlit e o pacote de dados
  docs/                a página leve do boletim (GitHub Pages), a reserva da aplicação
  src/, scripts/, config/, models/   o código, os modelos e todos os scripts do projecto
  notebooks/, reports/, workshops/   os notebooks de investigação, as figuras e tabelas, os dois workshops
  documentation/, guias/             a documentação em inglês e os guias em português (docs/ do projecto)
  data/                só os dados pequenos de que o boletim precisa ou que descrevem o resto
  supabase/            a função que responde às pessoas no WhatsApp (SIM / NÃO), publicada no Supabase
  .github/workflows/   o boletim corre todos os dias nos servidores do GitHub (grátis), os testes a cada alteração,
                       a publicação da função do WhatsApp e o assistente «Ligar o WhatsApp»

O que NÃO vai: os 43 GB de imagens de satélite e dados pesados, credenciais, os inscritos (data/private), a lista de
participantes dos workshops, o ambiente jupyter_env, os zips de distribuicao/ e os planos de plano/ (têm os contactos de
um colega e o orçamento).

Regras de cópia:
  * código, modelos, camadas fixas, documentação e material do projecto: a versão deste projecto substitui a da pasta
  * o que o boletim diário escreve (histórico, previsões guardadas, boletim, página): só é
    copiado se ainda não existir na pasta, para não pôr dados velhos por cima de novos
  * séries de cor da água: fica a versão mais recente

Depois de correr, ver docs/guia_de_deploy.md para os passos no GitHub e no Streamlit.
"""

import json
import shutil
import subprocess
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "deploy" / "ete-plataforma"
sys.path.insert(0, str(ROOT / "src"))

from ete import config  # noqa: E402

cfg = config.load_config()
name = cfg["project"]["aoi_name"]

SOURCE_WINS = [                       # (path in the project, path in the repository); folders are copied whole
    ("src/ete", "src/ete"), ("models", "models"),
    ("scripts/run_daily_pipeline.py", "scripts/run_daily_pipeline.py"), ("scripts/check_forecast_system.py", "scripts/check_forecast_system.py"),
    ("scripts/test_alert_end_to_end.py", "scripts/test_alert_end_to_end.py"), ("scripts/update_water_quality_scenes.py", "scripts/update_water_quality_scenes.py"),
    ("scripts/manter_acordada.py", "scripts/manter_acordada.py"),          # a visita que não deixa o Streamlit adormecer a aplicação
    ("plataforma/app.py", "plataforma/app.py"), ("plataforma/leitor.py", "plataforma/leitor.py"), ("plataforma/tema.py", "plataforma/tema.py"), ("plataforma/graficos.py", "plataforma/graficos.py"), ("plataforma/testar_app.py", "plataforma/testar_app.py"),
    ("plataforma/requirements.txt", "plataforma/requirements.txt"), ("plataforma/LEIA-ME.md", "plataforma/LEIA-ME.md"), ("plataforma/.streamlit", "plataforma/.streamlit"),
    ("plataforma/.streamlit/config.toml", ".streamlit/config.toml"),     # the Streamlit Cloud runs from the repository root and reads it there
    ("plataforma/idioma.py", "plataforma/idioma.py"), ("plataforma/textos.py", "plataforma/textos.py"), ("plataforma/static", "plataforma/static"),
    ("plataforma/inscricoes.py", "plataforma/inscricoes.py"), ("plataforma/alertas_whatsapp.py", "plataforma/alertas_whatsapp.py"),
    ("plataforma/testar_alertas.py", "plataforma/testar_alertas.py"), ("scripts/send_whatsapp_alerts.py", "scripts/send_whatsapp_alerts.py"),
    ("plataforma/conselhos.py", "plataforma/conselhos.py"), ("plataforma/relatorio_subscritores.py", "plataforma/relatorio_subscritores.py"),
    ("plataforma/previsao_mapa.py", "plataforma/previsao_mapa.py"), ("plataforma/cartao_whatsapp.py", "plataforma/cartao_whatsapp.py"),
    ("plataforma/pesquisa.py", "plataforma/pesquisa.py"), ("plataforma/curiosidades.py", "plataforma/curiosidades.py"),
    ("plataforma/contas.py", "plataforma/contas.py"), ("plataforma/testar_contas.py", "plataforma/testar_contas.py"), ("docs/contas.sql", "docs/contas.sql"),
    ("plataforma/visitas.py", "plataforma/visitas.py"), ("plataforma/testar_visitas.py", "plataforma/testar_visitas.py"), ("docs/visitas.sql", "docs/visitas.sql"),   # anonymous visits + team panel
    ("plataforma/actualizar.py", "plataforma/actualizar.py"), ("plataforma/testar_actualizar.py", "plataforma/testar_actualizar.py"),   # fresh data on every visit
    ("scripts/ver_subscritores.py", "scripts/ver_subscritores.py"), ("docs/subscritores.sql", "docs/subscritores.sql"),
    ("supabase", "supabase"),                       # the function that answers SIM / NÃO on WhatsApp (published by whatsapp_funcao.yml)
    ("plataforma/dados/mapas", "plataforma/dados/mapas"), ("plataforma/dados/vetores", "plataforma/dados/vetores"), ("plataforma/dados/exposicao", "plataforma/dados/exposicao"),
    ("plataforma/dados/qualidade", "plataforma/dados/qualidade"), ("plataforma/dados/sobre", "plataforma/dados/sobre"), ("plataforma/dados/modelos", "plataforma/dados/modelos"),
    ("plataforma/dados/imagens", "plataforma/dados/imagens"), ("plataforma/dados/lugares", "plataforma/dados/lugares"),
    # the colour of the river at Marracuene on every Sentinel-2 day: the daily run starts the 30-day forecast from the latest one
    ("plataforma/dados/series/alertas_historicos.csv", "plataforma/dados/series/alertas_historicos.csv"),
    # the catalogue describes the fixed layers too, so it follows the project; its dated fields are kept (see below)
    ("plataforma/dados/catalogo.json", "plataforma/dados/catalogo.json"),
    ("data/raw/aoi", "data/raw/aoi"),
    ("data/processed/forecast/exposicao_por_zona.csv", "data/processed/forecast/exposicao_por_zona.csv"),
    (f"data/processed/maps/zonas_de_aviso/lugares_por_ordem_de_alagamento_{name}.csv", f"data/processed/maps/zonas_de_aviso/lugares_por_ordem_de_alagamento_{name}.csv"),
    ("data/processed/series/alertas_diarios.csv", "data/processed/series/alertas_diarios.csv"), ("data/processed/series/modelo_b_area_mensal.csv", "data/processed/series/modelo_b_area_mensal.csv"),
    ("data/processed/series/vegetacao_no_rio_mensal.csv", "data/processed/series/vegetacao_no_rio_mensal.csv"),
    ("documentation", "documentation"),            # the English documentation (scripts/build_documentation.py draws its figures)
    # The whole project, organised so anyone can follow it (user's decision, 24 Nov 2026). Not the 43 GB of data, not the
    # plan files in plano/ (they hold a colleague's contacts and the budget), not the zips in distribuicao/.
    ("README.md", "README.md"),                     # the map of the repository (English)
    ("docs", "guias"),                              # Portuguese guides; docs/ in the repository is the GitHub Pages page
    ("scripts", "scripts"), ("notebooks", "notebooks"), ("reports", "reports"), ("workshops", "workshops"),
    ("qgis", "qgis"), ("servidor", "servidor"), ("logos", "logos"),
    ("data/README.md", "data/README.md"), ("data/metadata", "data/metadata"), ("data/processed/series", "data/processed/series"),
    ("data/raw/tide", "data/raw/tide"), ("data/raw/labels/flood_events", "data/raw/labels/flood_events"),
    ("data/raw/places/osm_places.gpkg", "data/raw/places/osm_places.gpkg"),
    ("data/raw/places/postos_administrativos.geojson", "data/raw/places/postos_administrativos.geojson"),
    ("data/raw/water_quality/modulo_q", "data/raw/water_quality/modulo_q"),
    ("data/processed/training/train_historico_dicionario.csv", "data/processed/training/train_historico_dicionario.csv"),
    ("data/processed/training/train_historico.meta.json", "data/processed/training/train_historico.meta.json"),
    ("data/processed/training/train_recente_dicionario.csv", "data/processed/training/train_recente_dicionario.csv"),
    ("data/processed/training/train_recente.meta.json", "data/processed/training/train_recente.meta.json"),
]
# Files of earlier layouts of the repository, removed when the repository is rebuilt
REMOVED = ["GUIA_DE_DEPLOY.md", "MANUAL_DO_UTILIZADOR.md", "ALERTAS_WHATSAPP.md", "GUIA_SERVIDOR_PROPRIO.md", "GUIA_DOMINIO_CO_MZ.md"]
ONLY_IF_MISSING = [
    ("data/raw/forecast/history", "data/raw/forecast/history"), ("data/processed/forecast/latest", "data/processed/forecast/latest"),
    ("plataforma/dados/boletim", "plataforma/dados/boletim"), ("plataforma/dados/series", "plataforma/dados/series"),
    ("plataforma/pagina/index.html", "docs/index.html"), ("plataforma/pagina/boletim.json", "docs/boletim.json"),
]
NEWER_WINS = [("data/raw/water_quality", "data/raw/water_quality", "*.csv")]
# Never copied: caches, the workshop's local Python environment, the screenshot sessions and browser profile, the list of
# workshop participants (privacy), the zips handed out on the day, logs
SKIP = {"__pycache__", ".ipynb_checkpoints", "cache", "jupyter_env", "capturas", ".perfil_firefox", "participantes.csv",
        "secrets.toml", ".env"}          # keys never leave this computer, wherever they are
SKIP_SUFFIX = {".zip", ".log", ".pyc"}
LOCKS = (".~lock.", "~$")                 # the "file is open" markers of LibreOffice and Office (they hold the user and computer name)


def copy(source: Path, target: Path, only_if_missing: bool = False) -> int:
    if not source.exists():
        return 0
    if source.is_dir():
        return sum(copy(item, target / item.name, only_if_missing) for item in sorted(source.iterdir()) if item.name not in SKIP and not item.name.startswith(LOCKS))
    if source.suffix in SKIP_SUFFIX or source.name.startswith(LOCKS):
        return 0
    if only_if_missing and target.exists():
        return 0
    if source.suffix == ".png" and "forecast" in source.parts:           # charts made by notebooks: not needed to run
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    return 1


for old in REMOVED:
    (TARGET / old).unlink(missing_ok=True)
CATALOGUE = TARGET / "plataforma" / "dados" / "catalogo.json"
published = json.loads(CATALOGUE.read_text()) if CATALOGUE.exists() else None      # as the daily run left it
# The latest water colour map is also made on GitHub every day (with the Earth Engine service account). When the published
# one comes from a newer image than the project's, it stays: a publish from this computer never puts an older picture on top.
COLOUR = "cor_da_agua_mapa"
colour_before = next((e for e in (published or {}).get("camadas", []) if e.get("id") == COLOUR), None)
colour_files = {p: p.read_bytes() for p in (TARGET / "plataforma" / "dados" / "mapas").glob("cor_*") if p.is_file()} if colour_before else {}
copied = sum(copy(ROOT / a, TARGET / b) for a, b in SOURCE_WINS)
copied += sum(copy(ROOT / a, TARGET / b, only_if_missing=True) for a, b in ONLY_IF_MISSING)
# The date and the forecast status in the catalogue belong to the daily run. When the published copy is newer,
# keep them; otherwise every publish would show an old forecast date until the next morning's run.
if published:
    new = json.loads(CATALOGUE.read_text())
    if published.get("gerado_utc", "") > new.get("gerado_utc", ""):
        new["gerado_utc"] = published["gerado_utc"]
        new["estado_da_previsao"] = published.get("estado_da_previsao", new.get("estado_da_previsao"))
        CATALOGUE.write_text(json.dumps(new, indent=1, ensure_ascii=False))
    new = json.loads(CATALOGUE.read_text())
    colour_now = next((e for e in new["camadas"] if e.get("id") == COLOUR), None)
    if colour_before and str(colour_before.get("data", "")) > str((colour_now or {}).get("data", "")):
        for p, content in colour_files.items():
            p.write_bytes(content)
        new["camadas"] = [colour_before if e.get("id") == COLOUR else e for e in new["camadas"]] + ([] if colour_now else [colour_before])
        CATALOGUE.write_text(json.dumps(new, indent=1, ensure_ascii=False))
        print(f"mapa da cor da água: fica o publicado ({colour_before.get('data')}), mais recente do que o deste computador")
# The colour of Marracuene on each Sentinel-2 day and the list of passes: GitHub adds to them every day; the newer table wins
for name in ("cor_marracuene_diaria.csv", "passagens_sentinel2.csv"):
    source, target = ROOT / "data/processed/water_colour" / name, TARGET / "data/processed/water_colour" / name
    last = lambda p: (p.read_text().strip().splitlines() or [""])[-1][:10] if p.exists() else ""
    if source.exists() and (not target.exists() or last(source) > last(target)):
        copied += copy(source, target)
for a, b, pattern in NEWER_WINS:
    for source in sorted((ROOT / a).glob(pattern)):
        target = TARGET / b / source.name
        if not target.exists() or source.stat().st_mtime > target.stat().st_mtime:
            copied += copy(source, target)
# the most recent stored forecast, so the repository can issue a bulletin even with no connection
runs = sorted((ROOT / "data/raw/forecast/runs").iterdir()) if (ROOT / "data/raw/forecast/runs").exists() else []
if runs and not any((TARGET / "data/raw/forecast/runs").glob("*")):
    copied += copy(runs[-1], TARGET / "data/raw/forecast/runs" / runs[-1].name)

# configuration: same as the project, with the light page written straight to docs/ (GitHub Pages)
text = (ROOT / "config" / "config.yaml").read_text()
assert "  static_page: plataforma/pagina " in text
(TARGET / "config").mkdir(parents=True, exist_ok=True)
(TARGET / "config" / "config.yaml").write_text(text.replace("  static_page: plataforma/pagina ", "  static_page: docs               "))

# exact versions of what the daily bulletin imports, so the models load the same way in the cloud
RUNTIME = ["numpy", "pandas", "scipy", "scikit-learn", "xgboost-cpu", "joblib", "PyYAML", "requests", "geopandas", "rasterio", "shapely", "pyproj", "pyogrio",
           "python-dotenv", "pillow", "matplotlib", "streamlit", "folium", "streamlit-folium",       # matplotlib: the situation card of the WhatsApp messages
           "earthengine-api", "tqdm"]                   # the satellite images of the water colour, every day on GitHub (EE_SERVICE_ACCOUNT_KEY)
lines = ["# Versões exactas com que os modelos foram treinados e a plataforma testada.", "# Gerado por scripts/build_deploy_repo.py; não editar à mão."]
lines += [f"{package}=={metadata.version(package)}" for package in RUNTIME]
(TARGET / "requirements.txt").write_text("\n".join(lines) + "\n")
app_packages = ["streamlit", "folium", "streamlit-folium", "pandas", "requests", "matplotlib"]
(TARGET / "plataforma" / "requirements.txt").write_text("# o que a aplicação precisa para correr (o boletim diário usa o requirements.txt da raiz)\n"
                                                         + "\n".join(f"{p}=={metadata.version(p)}" for p in app_packages) + "\n")

for marca in [f for f in TARGET.rglob("*") if f.name.startswith(LOCKS) and ".git" not in f.relative_to(TARGET).parts]:
    marca.unlink()                                       # an office "file is open" marker copied by an older build
(TARGET / ".gitignore").write_text("__pycache__/\n*.pyc\n.env\n.venv/\n.ipynb_checkpoints/\nsecrets.toml\n# telefones das pessoas inscritas nos alertas: nunca no repositório\ndata/private/\n"
                                   "# ambiente Python local do Workshop 2, zips de distribuição, lista de participantes\njupyter_env/\n*.zip\nparticipantes.csv\n"
                                   "# ficheiros abertos no LibreOffice ou no Office (têm o nome do utilizador e do computador)\n.~lock.*\n~$*\n")
(TARGET / ".env.example").write_text("# Só é preciso para actualizar as imagens de cor da água (Earth Engine). O boletim diário não usa.\nEE_PROJECT=\n"
                                     "# Alertas no WhatsApp (ver guias/alertas_whatsapp.md)\nWHATSAPP_TOKEN=\nWHATSAPP_PHONE_ID=\nWHATSAPP_WABA_ID=\nWHATSAPP_APP_ID=\n"
                                     "WHATSAPP_VERIFY_TOKEN=\nMETA_APP_SECRET=\n# fase de teste: só estes números recebem mensagens (separados por vírgulas); vazio = todos\n"
                                     "WHATSAPP_NUMEROS_TESTE=\nETE_SUBSCRITORES=sqlite\nSUPABASE_URL=\nSUPABASE_SERVICE_KEY=\n")
python = f"{sys.version_info.major}.{sys.version_info.minor}"

(TARGET / ".github" / "workflows").mkdir(parents=True, exist_ok=True)
(TARGET / ".github" / "workflows" / "boletim_diario.yml").write_text(f"""\
# Boletim do ETE: previsão, boletim, mensagem, pacote da plataforma, página leve, alertas e imagens de satélite.
# Corre de 3 em 3 horas nos servidores do GitHub. O GitHub corre os processos marcados quando tem tempo e às vezes
# atrasa-os horas ou salta um: correr muitas vezes garante que o boletim nunca fica velho. Também o pedem a visita
# que mantém a plataforma acordada e a própria plataforma, quando alguém entra e o boletim tem mais de 4 horas.
# À mão: Actions > Boletim diário > Run workflow. Cada corrida demora cerca de um minuto e meio.
name: Boletim diário

on:
  schedule:
    - cron: "17 */3 * * *"      # 00:17, 03:17, 06:17, ... UTC (mais 2 horas em Maputo); minuto 17: longe da hora cheia, quando o GitHub está mais carregado
  workflow_dispatch:
  push:                         # pedido a partir de um computador: python scripts/pedir_boletim.py (o GitHub às vezes salta as horas marcadas)
    branches: [main]
    paths: ["pedidos/boletim.txt"]

permissions:
  contents: write               # o boletim é guardado no próprio repositório

concurrency:
  group: boletim-diario
  cancel-in-progress: false

jobs:
  boletim:
    runs-on: ubuntu-latest
    timeout-minutes: 40
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "{python}"
          cache: pip
      - name: Instalar
        run: pip install -r requirements.txt
      - name: Previsão, boletim, pacote, página e alertas no WhatsApp
        id: pipeline
        env:                      # segredos do repositório (Settings > Secrets and variables > Actions); sem eles, os alertas não saem
          WHATSAPP_TOKEN: ${{{{ secrets.WHATSAPP_TOKEN }}}}
          WHATSAPP_PHONE_ID: ${{{{ secrets.WHATSAPP_PHONE_ID }}}}
          WHATSAPP_NUMEROS_TESTE: ${{{{ secrets.WHATSAPP_NUMEROS_TESTE }}}}   # fase de teste: só estes números recebem (apagar para abrir a todos)
          ETE_SUBSCRITORES: supabase
          SUPABASE_URL: ${{{{ secrets.SUPABASE_URL }}}}
          SUPABASE_SERVICE_KEY: ${{{{ secrets.SUPABASE_SERVICE_KEY }}}}
          EE_SERVICE_ACCOUNT_KEY: ${{{{ secrets.EE_SERVICE_ACCOUNT_KEY }}}}   # imagens de satélite da cor da água (uma vez por dia); sem ela, saltam
          EE_PROJECT: ${{{{ secrets.EE_PROJECT }}}}
        run: |
          set +e
          if [ -n "$EE_SERVICE_ACCOUNT_KEY" ]; then python scripts/run_daily_pipeline.py; else python scripts/run_daily_pipeline.py --sem-imagens; fi
          echo "codigo=$?" >> "$GITHUB_OUTPUT"
      - name: Verificar o pacote
        run: python plataforma/leitor.py
      - name: Guardar no repositório
        run: |
          git config user.name "ete-boletim"
          git config user.email "ete-boletim@users.noreply.github.com"
          git add -A plataforma/dados docs data
          git diff --cached --quiet && exit 0
          git commit -q -m "Boletim de $(date -u +'%F %H:%M') UTC"
          # se alguém publicou entretanto, junta as duas coisas e tenta outra vez (em conflito fica o boletim, que é o mais novo)
          for tentativa in 1 2 3; do
            git push && exit 0
            git pull --rebase -X theirs origin main || git rebase --abort
            sleep 5
          done
          exit 1
      - name: Falhar se o boletim não saiu
        if: steps.pipeline.outputs.codigo == '2'
        run: |
          echo "O pipeline terminou com erro (código 2). A página e a aplicação mostram 'previsão indisponível' ao fim de 36 horas."
          exit 1
""")
(TARGET / ".github" / "workflows" / "testes.yml").write_text(f"""\
# Testes a cada alteração: o pacote está completo e todas as páginas da aplicação abrem sem erros.
name: Testes

on:
  push:
    paths-ignore: ["docs/**", "data/**", "documentation/**", "plataforma/dados/boletim/**", "plataforma/dados/series/**", "pedidos/**",
                   "workshops/**", "notebooks/**", "reports/**", "guias/**", "qgis/**", "servidor/**", "logos/**", "README.md"]
  pull_request:
  workflow_dispatch:

jobs:
  testes:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "{python}"
          cache: pip
      - name: Instalar
        run: pip install -r requirements.txt
      - name: Pacote de dados completo
        run: python plataforma/leitor.py --sem-prazo
      - name: Todas as páginas da aplicação
        working-directory: plataforma
        run: python testar_app.py
      - name: Contas (senhas, sessões, recuperação)
        working-directory: plataforma
        run: python testar_contas.py
      - name: Visitas (registo anónimo e painel da equipa)
        working-directory: plataforma
        run: python testar_visitas.py
      - name: Dados frescos (pedido de actualização ao GitHub)
        working-directory: plataforma
        run: python testar_actualizar.py
      - name: Alertas no WhatsApp
        working-directory: plataforma
        run: python testar_alertas.py
      - name: Mensagem de alerta de ponta a ponta
        run: python scripts/test_alert_end_to_end.py
      - uses: denoland/setup-deno@v2
        with:
          deno-version: v2.x
      - name: Função das respostas do WhatsApp (Deno)
        run: |
          deno check supabase/functions/whatsapp/index.ts
          deno test supabase/functions/whatsapp/
          python scripts/testar_webhook_whatsapp.py
""")
(TARGET / ".github" / "workflows" / "whatsapp_funcao.yml").write_text("""\
# Publica no Supabase a função que responde às pessoas no WhatsApp (SIM / NÃO), com os segredos dela.
# Corre sozinho quando a função muda, ou à mão: Actions > Função das respostas do WhatsApp > Run workflow.
# Precisa dos segredos SUPABASE_ACCESS_TOKEN (supabase.com > Account > Access Tokens) e SUPABASE_URL; sem eles, não faz nada.
name: Função das respostas do WhatsApp

on:
  push:
    branches: [main]
    paths: ["supabase/functions/**"]
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: whatsapp-funcao
  cancel-in-progress: false

jobs:
  publicar:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    env:
      SUPABASE_ACCESS_TOKEN: ${{ secrets.SUPABASE_ACCESS_TOKEN }}
      SUPABASE_URL: ${{ secrets.SUPABASE_URL }}
    steps:
      - name: Ainda sem Supabase
        if: env.SUPABASE_ACCESS_TOKEN == '' || env.SUPABASE_URL == ''
        run: echo "Faltam os segredos SUPABASE_ACCESS_TOKEN e SUPABASE_URL. A função não foi publicada (ver guias/alertas_whatsapp.md)."
      - uses: actions/checkout@v4
        if: env.SUPABASE_ACCESS_TOKEN != '' && env.SUPABASE_URL != ''
      - uses: supabase/setup-cli@v1
        if: env.SUPABASE_ACCESS_TOKEN != '' && env.SUPABASE_URL != ''
        with:
          version: latest
      - name: Publicar a função e os segredos dela
        if: env.SUPABASE_ACCESS_TOKEN != '' && env.SUPABASE_URL != ''
        env:
          WHATSAPP_TOKEN: ${{ secrets.WHATSAPP_TOKEN }}
          WHATSAPP_PHONE_ID: ${{ secrets.WHATSAPP_PHONE_ID }}
          WHATSAPP_VERIFY_TOKEN: ${{ secrets.WHATSAPP_VERIFY_TOKEN }}
          META_APP_SECRET: ${{ secrets.META_APP_SECRET }}
        run: |
          REF=$(printf '%s' "$SUPABASE_URL" | sed -E 's#^https?://([^.]+)\\..*#\\1#')
          supabase secrets set --project-ref "$REF" WHATSAPP_TOKEN="$WHATSAPP_TOKEN" WHATSAPP_PHONE_ID="$WHATSAPP_PHONE_ID" \\
            WHATSAPP_VERIFY_TOKEN="$WHATSAPP_VERIFY_TOKEN" META_APP_SECRET="$META_APP_SECRET"
          supabase functions deploy whatsapp --project-ref "$REF" --no-verify-jwt
          echo "Endereço para o webhook da Meta (Callback URL): https://$REF.supabase.co/functions/v1/whatsapp"
""")
(TARGET / ".github" / "workflows" / "whatsapp_ligar.yml").write_text(f"""\
# Assistente para ligar o WhatsApp: verifica cada peça (Supabase, número, modelos, webhook, função) e diz o que falta.
# Actions > Ligar o WhatsApp > Run workflow, e escolher o que fazer. Usa os segredos do repositório: nada vai para o computador.
name: Ligar o WhatsApp

on:
  workflow_dispatch:
    inputs:
      accao:
        description: "O que fazer (verificar não muda nada)"
        type: choice
        options: [verificar, tudo, criar-modelos, subscrever, publicar-textos]
        default: verificar

permissions:
  contents: read

jobs:
  ligar:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "{python}"
          cache: pip
      - name: Instalar
        run: pip install -r requirements.txt
      - name: Ligar o WhatsApp
        env:
          ACCAO: ${{{{ inputs.accao }}}}
          WHATSAPP_TOKEN: ${{{{ secrets.WHATSAPP_TOKEN }}}}
          WHATSAPP_PHONE_ID: ${{{{ secrets.WHATSAPP_PHONE_ID }}}}
          WHATSAPP_WABA_ID: ${{{{ secrets.WHATSAPP_WABA_ID }}}}
          WHATSAPP_APP_ID: ${{{{ secrets.WHATSAPP_APP_ID }}}}
          WHATSAPP_VERIFY_TOKEN: ${{{{ secrets.WHATSAPP_VERIFY_TOKEN }}}}
          WHATSAPP_NUMEROS_TESTE: ${{{{ secrets.WHATSAPP_NUMEROS_TESTE }}}}
          ETE_SUBSCRITORES: supabase
          SUPABASE_URL: ${{{{ secrets.SUPABASE_URL }}}}
          SUPABASE_SERVICE_KEY: ${{{{ secrets.SUPABASE_SERVICE_KEY }}}}
        run: |
          if [ "$ACCAO" = "verificar" ]; then python scripts/ligar_whatsapp.py; else python scripts/ligar_whatsapp.py "--$ACCAO"; fi
""")
(TARGET / ".github" / "workflows" / "manter_acordada.yml").write_text(f"""\
# Mantém a plataforma acordada. O Streamlit gratuito adormece as aplicações que passam 12 horas sem visitas,
# e a primeira pessoa a seguir fica à espera. De 4 em 4 horas, o GitHub abre a plataforma num navegador
# (o Chrome que já vem nos servidores do GitHub) e, se estiver a dormir, acorda-a.
# Se a plataforma não abrir em 10 minutos, este processo falha e o GitHub avisa por email.
# Também vigia o boletim: se tiver mais de 4 horas e nenhum estiver a correr, pede um novo logo.
name: Manter a plataforma acordada

on:
  schedule:
    - cron: "40 */4 * * *"      # 00:40, 04:40, 08:40, 12:40, 16:40 e 20:40 UTC (mais 2 horas em Maputo)
  workflow_dispatch:

permissions:
  contents: read
  actions: write                # para pedir um boletim novo quando o publicado está velho

concurrency:
  group: manter-acordada
  cancel-in-progress: true

jobs:
  visitar:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
        with:
          sparse-checkout: |            # só o script da visita e o estado do boletim: o repositório inteiro tem os workshops e os notebooks
            scripts
            plataforma/dados/boletim
      - name: Boletim velho? Pedir um novo
        env:
          GH_TOKEN: ${{{{ github.token }}}}
        run: |
          IDADE=$(python3 -c "import json, datetime; e = datetime.datetime.fromisoformat(json.load(open('plataforma/dados/boletim/estado.json'))['emitido_utc']); print(round((datetime.datetime.now(datetime.timezone.utc) - e).total_seconds() / 3600, 1))")
          ESTADO=$(gh run list --repo "$GITHUB_REPOSITORY" --workflow boletim_diario.yml --limit 1 --json status --jq '.[0].status')
          echo "O boletim publicado tem $IDADE horas; o último processo do boletim está: $ESTADO"
          if python3 -c "import sys; sys.exit(0 if float('$IDADE') > 4 else 1)" && [ "$ESTADO" != "in_progress" ] && [ "$ESTADO" != "queued" ]; then
            gh workflow run boletim_diario.yml --repo "$GITHUB_REPOSITORY" --ref main && echo "Pedido um boletim novo."
          fi
      - name: Abrir a plataforma
        run: python3 scripts/manter_acordada.py --url "{cfg['publication']['app_url']}" --navegador chrome --minutos 10
""")


if not (TARGET / ".git").exists():
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=TARGET, check=True)
size = sum(f.stat().st_size for f in TARGET.rglob("*") if f.is_file() and ".git" not in f.parts) / 1e6
print(f"{copied} ficheiros copiados para {TARGET.relative_to(ROOT)} ({size:.1f} MB sem contar o histórico do Git)")
