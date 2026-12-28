"""Visitas à plataforma: um registo anónimo de quem entra e por onde navega, para a equipa saber quantas
pessoas usam a plataforma, em que páginas e lugares, em que língua e em que aparelho.

Uma tabela, na mesma base de dados das inscrições e das contas (SQLite neste computador, Supabase na
plataforma publicada, escolhida pela definição ETE_SUBSCRITORES; criar no Supabase com docs/visitas.sql):

  visitas   id, quando_utc, visitante, sessao, evento, pagina, detalhe, lingua, aparelho, origem

  visitante  número aleatório guardado no aparelho (cookie ete_visitante, 1 ano): a mesma pessoa conta uma vez
  sessao     número aleatório de cada visita (uma visita = abrir a plataforma num separador)
  evento     entrada (a primeira página da visita) ou pagina (cada página seguinte)
  pagina     inicio, agua, cheias, alertas, sobre, zona, conta
  detalhe    o lugar, na página de um lugar
  lingua     pt, en ou fr
  aparelho   telemóvel, tablet, computador, robô (o vigia que mantém a plataforma acordada, motores de busca)
  origem     de onde veio a ligação, quando ela o diz (?origem=whatsapp, ?utm_source=linkedin, fbclid -> facebook)

O que NUNCA se guarda: nomes, números de telefone, contas, endereços IP, o texto escrito na pesquisa.
Gravar nunca atrasa nem estraga a página: a escrita corre à parte e um erro é ignorado.

    python testar_visitas.py      # os testes destas regras
"""

from __future__ import annotations

import re
import secrets
import threading
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import quote

import pandas as pd

import contas
import inscricoes

CAMPOS = ["id", "quando_utc", "visitante", "sessao", "evento", "pagina", "detalhe", "lingua", "aparelho", "origem"]
COOKIE = "ete_visitante"
DIAS_DO_COOKIE = 365
ROBO = "robô"
PAGINA_SUPABASE = 1000                     # the most rows the Supabase REST API gives in one answer
_ROBOS = ("headless", "bot", "crawl", "spider", "slurp", "python", "curl", "wget", "selenium", "webdriver", "lighthouse", "pagespeed",
          "facebookexternalhit", "preview")
_IDENT = re.compile(r"^[0-9a-f]{16,32}$")
_tabela = {}


# ----------------------------------------------------------------------------- what is recorded
def novo_id(bytes_: int = 16) -> str:
    return secrets.token_hex(bytes_)


def identificador_valido(valor) -> bool:
    """A visitor or visit number made here (anything else from a cookie is ignored and replaced)."""
    return isinstance(valor, str) and bool(_IDENT.match(valor))


def aparelho(agente: str, origem_: str = "") -> str:
    """The kind of device, from the browser's User-Agent (the text itself is not kept). The keep-awake visitor
    (scripts/manter_acordada.py) opens the platform with ?origem=vigia and counts as a robot whatever its browser says."""
    a = (agente or "").lower()
    if origem_ == "vigia" or any(r in a for r in _ROBOS):
        return ROBO
    if not a:
        return "desconhecido"
        return ROBO
    if "ipad" in a or "tablet" in a or ("android" in a and "mobile" not in a):
        return "tablet"
    if any(m in a for m in ("mobi", "iphone", "android", "kaios", "opera mini")):
        return "telemóvel"
    return "computador"


def origem(parametros) -> str:
    """Where the link came from, when the address says so; a short word, nothing else."""
    for chave in ("origem", "utm_source", "ref"):
        valor = str(parametros.get(chave, "") or "").strip().lower()
        valor = re.sub(r"[^a-z0-9_.-]", "", valor)[:30]
        if valor:
            return valor
    if parametros.get("fbclid"):
        return "facebook"
    if parametros.get("gclid"):
        return "google"
    return ""


def limpar(texto, tamanho: int = 60) -> str:
    """A place name as it may be kept: printable characters only, short."""
    return "".join(c for c in str(texto or "") if c.isprintable())[:tamanho].strip()


def linha(visitante: str, sessao: str, evento: str, pagina: str, detalhe: str = "", lingua: str = "pt", aparelho_: str = "",
          origem_: str = "", quando: datetime | None = None) -> dict:
    """One row of the table, with only the allowed fields."""
    return {"id": novo_id(8), "quando_utc": (quando or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
            "visitante": visitante if identificador_valido(visitante) else "", "sessao": sessao if identificador_valido(sessao) else "",
            "evento": evento if evento in ("entrada", "pagina") else "pagina", "pagina": limpar(pagina, 20), "detalhe": limpar(detalhe),
            "lingua": lingua if lingua in ("pt", "en", "fr") else "pt", "aparelho": limpar(aparelho_, 20), "origem": limpar(origem_, 30)}


# ----------------------------------------------------------------------------- where the rows go
def tabela():
    """The `visitas` table in the database chosen in the settings (kept, so the file is not opened again on every page)."""
    escolha = inscricoes.escolha()
    chave = (escolha, inscricoes.definicao("ETE_SUBSCRITORES_DB"))
    if chave not in _tabela:
        if escolha == "supabase":
            _tabela[chave] = contas.TabelaSupabase("visitas", CAMPOS, "id")
        else:
            _tabela[chave] = contas.TabelaSQLite("visitas", CAMPOS, "id", indices=("quando_utc", "visitante", "sessao"))
    return _tabela[chave]


def permanente() -> bool:
    """False on a cloud server without Supabase: the rows stay on its temporary disk and go when it restarts."""
    return inscricoes.permanente()


def registar(registo: dict, esperar: bool = False) -> None:
    """Write one row. Apart from the page (a thread), so the reader never waits; any failure is ignored."""
    try:
        destino = tabela()
    except Exception:
        return

    def escrever():
        try:
            destino.adicionar(registo)
        except Exception:
            pass

    if esperar:
        escrever()
    else:
        threading.Thread(target=escrever, daemon=True).start()


def ler(desde: datetime | None = None, base=None) -> pd.DataFrame:
    """Every row since a moment (all of them without it), oldest first."""
    destino = base or tabela()
    marco = desde.astimezone(timezone.utc).isoformat(timespec="seconds") if desde else ""
    if isinstance(destino, contas.TabelaSupabase):
        filtro = f"&quando_utc=gte.{quote(marco, safe='')}" if marco else ""
        linhas, inicio = [], 0
        while True:                                    # the API answers in pages of at most 1000 rows
            resposta = destino.sessao.get(destino._endereco(f"?select=*{filtro}&order=quando_utc.asc,id.asc&limit={PAGINA_SUPABASE}&offset={inicio}"),
                                          headers=destino.cabecalhos, timeout=60)
            resposta.raise_for_status()
            bloco = resposta.json()
            linhas += [{c: (r.get(c) or "") for c in CAMPOS} for r in bloco]
            if len(bloco) < PAGINA_SUPABASE:
                break
            inicio += PAGINA_SUPABASE
    else:
        import sqlite3

        with destino._ligar() as ligacao:
            ligacao.row_factory = sqlite3.Row
            linhas = [dict(r) for r in ligacao.execute(f"SELECT {', '.join(CAMPOS)} FROM visitas WHERE quando_utc >= ? ORDER BY quando_utc, id", [marco])]
    tabela_ = pd.DataFrame(linhas, columns=CAMPOS)
    tabela_["quando_utc"] = pd.to_datetime(tabela_["quando_utc"], utc=True, errors="coerce")
    return tabela_.dropna(subset=["quando_utc"])


# ----------------------------------------------------------------------------- what the team sees
NOMES_PAGINAS = {"inicio": "Início", "agua": "Qualidade da água", "cheias": "Cheias", "alertas": "Alertas", "sobre": "O projecto",
                 "zona": "Página de um lugar", "conta": "Conta"}


def resumo(registos: pd.DataFrame, desde: datetime | None = None, robos: bool = False, fuso: str = "Africa/Maputo") -> dict:
    """The numbers of the team's panel for the visits since `desde` (all without it). `registos` should hold every
    row, so that "first time" means the first time ever. Robots (the keep-awake visitor, search engines) are left
    out unless asked."""
    r = registos if robos else registos[registos["aparelho"] != ROBO]
    r = r.sort_values(["quando_utc", "id"]).copy()
    r["visita"] = r["sessao"].where(r["sessao"] != "", r["id"])            # old rows without a visit number are a visit each
    r["pessoa"] = r["visitante"].where(r["visitante"] != "", r["visita"])
    primeira_vez = r.groupby("pessoa")["quando_utc"].min()
    if desde is not None:
        r = r[r["quando_utc"] >= pd.Timestamp(desde).tz_convert("UTC")]
    if r.empty:
        vazio = lambda *colunas: pd.DataFrame(columns=list(colunas))
        return {"pessoas": 0, "visitas": 0, "paginas": 0, "por_visita": 0.0, "telemovel": 0, "novas": 0, "por_dia": vazio("dia", "visitas", "pessoas"),
                "paginas_vistas": vazio("Página", "Vezes"), "lugares": vazio("Lugar", "Vezes"), "linguas": vazio("Língua", "Visitas"),
                "aparelhos": vazio("Aparelho", "Visitas"), "origens": vazio("Origem", "Visitas"), "registo": vazio()}
    r["hora"] = r["quando_utc"].dt.tz_convert(fuso)
    r["passo"] = [NOMES_PAGINAS.get(p, p) + (f" ({d})" if d else "") for p, d in zip(r["pagina"], r["detalhe"])]
    visitas = r.groupby("visita").agg(entrada=("quando_utc", "min"), saida=("quando_utc", "max"), pessoa=("pessoa", "first"), paginas=("pagina", "size"),
                                      aparelho=("aparelho", "first"), lingua=("lingua", "last"), origem=("origem", "max"), percurso=("passo", " → ".join))
    visitas["nova"] = visitas["entrada"] <= visitas["pessoa"].map(primeira_vez)
    visitas = visitas.sort_values("entrada", ascending=False)

    dias = r.assign(dia=r["hora"].dt.date).groupby("dia").agg(visitas=("visita", "nunique"), pessoas=("pessoa", "nunique"))
    primeiro = pd.Timestamp(desde).tz_convert(fuso).date() if desde is not None else dias.index.min()
    ultimo = max(dias.index.max(), pd.Timestamp.now(tz=fuso).date())
    dias = dias.reindex(pd.date_range(primeiro, ultimo, freq="D").date, fill_value=0).rename_axis("dia").reset_index()   # days without visits show 0
    contar = lambda serie, nome, coluna: pd.DataFrame(Counter(serie).most_common(), columns=[nome, coluna])
    registo = pd.DataFrame({"Entrada (hora de Maputo)": visitas["entrada"].dt.tz_convert(fuso).dt.strftime("%d/%m/%Y %H:%M"),
                            "Pessoa": visitas["pessoa"].str[:6], "Primeira vez": visitas["nova"].map({True: "sim", False: "regressou"}),
                            "Aparelho": visitas["aparelho"], "Língua": visitas["lingua"].str.upper(), "Origem": visitas["origem"],
                            "Páginas": visitas["paginas"], "Minutos": ((visitas["saida"] - visitas["entrada"]).dt.total_seconds() / 60).round(1),
                            "Percurso": visitas["percurso"]}).reset_index(drop=True)
    return {"pessoas": int(r["pessoa"].nunique()), "visitas": int(len(visitas)), "paginas": int(len(r)),
            "por_visita": round(len(r) / len(visitas), 1), "telemovel": int(round(100 * (visitas["aparelho"] == "telemóvel").mean())),
            "novas": int(visitas["nova"].sum()), "por_dia": dias,
            "paginas_vistas": contar(r["pagina"].map(lambda p: NOMES_PAGINAS.get(p, p)), "Página", "Vezes"),
            "lugares": contar(r.loc[(r["pagina"] == "zona") & (r["detalhe"] != ""), "detalhe"], "Lugar", "Vezes"),
            "linguas": contar(visitas["lingua"].str.upper(), "Língua", "Visitas"), "aparelhos": contar(visitas["aparelho"], "Aparelho", "Visitas"),
            "origens": contar(visitas["origem"].replace("", "directa ou sem indicação"), "Origem", "Visitas"), "registo": registo}
