"""Escreve os modelos de mensagem do WhatsApp para submeter à Meta, a partir do próprio código.

    .venv/bin/python scripts/modelos_whatsapp.py

Cria:
  docs/modelos_whatsapp.md        para cada modelo (boas-vindas com a pergunta, alerta, fim de alerta) e cada língua:
                                  o nome exacto, a categoria, o cabeçalho, o texto com as variáveis {{1}}, {{2}}...,
                                  um exemplo de cada variável (com os números de hoje), o rodapé e os botões;
  supabase/functions/whatsapp/textos_base.ts
                                  as respostas da conversa (SIM, NÃO, SAIR...) sem a situação do dia, para a função
                                  que responde às pessoas nos dias em que ainda não há textos de hoje no Supabase.
Assim o texto aprovado é sempre igual ao que a plataforma envia. Se um texto mudar no código, corre-se de novo
e submete-se outra vez (scripts/ligar_whatsapp.py --criar-modelos faz a submissão pela API). Não precisa de internet.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plataforma"))

import alertas_whatsapp as A  # noqa: E402
import leitor  # noqa: E402

TIPOS = ["pergunta", "alerta", "fim"]                     # the templates in use (ete_boas_vindas_v2 is no longer sent since 2/12/2026)
QUANDO = {"pergunta": "logo depois de a pessoa se inscrever na plataforma (e outra vez se voltar a inscrever-se depois de responder NÃO)",
          "alerta": "quando o alerta é laranja ou vermelho (e de 2 em 2 dias enquanto durar, ou logo se subir), só a quem respondeu SIM",
          "fim": "quando o nível desce abaixo de laranja, só a quem respondeu SIM"}
LINGUAS = {"pt": "Português (pt_PT)", "en": "English (en)", "fr": "Français (fr)"}
BASE_TS = ROOT / "supabase" / "functions" / "whatsapp" / "textos_base.ts"


def boletim_recente() -> dict:
    """The newest bulletin at hand: the project's own or the one GitHub published (deploy/ete-plataforma)."""
    candidatos = [ROOT / "plataforma" / "dados" / "boletim" / "boletim.json", ROOT / "deploy" / "ete-plataforma" / "plataforma" / "dados" / "boletim" / "boletim.json"]
    lidos = [json.loads(f.read_text()) for f in candidatos if f.exists()]
    return {**max(lidos, key=lambda b: b.get("emitido_utc", "")), "seguro_mostrar": True} if lidos else {**leitor.boletim(), "seguro_mostrar": True}


def endereco_base() -> str:
    return (A.ligacoes("pt")[0].split("/?")[0] or "https://ete-platform.streamlit.app").rstrip("/")


def modelo(tipo: str, lingua: str) -> tuple[str, list[str]]:
    """The template body with {{n}} in place of the named gaps, and an example for each variable."""
    texto = A.TEXTOS_MENSAGEM[tipo][lingua]
    for n, nome in enumerate(A.PARAMETROS[tipo], start=1):
        texto = texto.replace("{" + nome + "}", "{{" + str(n) + "}}")
    assert not re.search(r"(?<!\{)\{[a-z_]+\}(?!\})", texto), f"variável sem número em {tipo}/{lingua}"
    boletim = boletim_recente()
    if tipo == "alerta":
        boletim["nivel_maximo_provavel"] = "laranja"
    pessoa = {"nome": "Ana Cossa", "lugar": "Machubo", "lingua": lingua, "profissao": "pescador"}
    catalogo = json.loads((A.DADOS / "catalogo.json").read_text())
    _, exemplos = A.mensagem(tipo, pessoa, boletim, leitor.serie("lugares_por_ordem"), catalogo.get("conselhos", {}), A.prevista_da_cor(),
                             como_no_modelo=True)
    return texto, exemplos


def definicao_api(tipo: str, lingua: str, cabecalho_imagem: str = "") -> dict:
    """The template as the WhatsApp Business Management API takes it (POST /<WABA id>/message_templates).
    `cabecalho_imagem`: the handle of an example picture (Resumable Upload API), for the templates with the card."""
    texto, exemplos = modelo(tipo, lingua)
    componentes = []
    if tipo == "pergunta":
        componentes.append({"type": "HEADER", "format": "TEXT", "text": A.CABECALHO_PERGUNTA[lingua]})
    else:
        componentes.append({"type": "HEADER", "format": "IMAGE", "example": {"header_handle": [cabecalho_imagem]}})
    componentes.append({"type": "BODY", "text": texto, "example": {"body_text": [exemplos]}})
    componentes.append({"type": "FOOTER", "text": A.RODAPE[lingua]})
    if tipo == "pergunta":
        botoes = [{"type": "QUICK_REPLY", "text": t} for t in A.BOTOES_RESPOSTA[lingua]]
    else:
        base = endereco_base()
        botoes = [{"type": "URL", "text": t, "url": base + "/{{1}}", "example": [base + "/" + s]} for t, s in zip(A.BOTOES[lingua], A.sufixos(lingua))]
    componentes.append({"type": "BUTTONS", "buttons": botoes})
    return {"name": A.MODELOS[tipo], "language": A.CODIGO_META[lingua], "category": "UTILITY", "components": componentes}


def escrever_documento() -> None:
    base = endereco_base()
    linhas = ["# Modelos de mensagem do WhatsApp para submeter à Meta", "",
              "Gerado por `scripts/modelos_whatsapp.py` a partir de `plataforma/alertas_whatsapp.py`. Não editar à mão.", "",
              "Todos os modelos: categoria **Utility**, nas três línguas, com o rodapé fixo. A forma mais simples de os submeter",
              "é `python scripts/ligar_whatsapp.py --criar-modelos` (ou, no GitHub, Actions > Ligar o WhatsApp), que os envia pela API",
              "com estes mesmos textos. Também se podem escrever à mão no WhatsApp Manager, copiando daqui.", "",
              "| Modelo | Cabeçalho | Botões | Quando sai |", "|---|---|---|---|",
              f"| `{A.MODELOS['pergunta']}` | Texto: «{A.CABECALHO_PERGUNTA['pt']}» | duas respostas rápidas (Quick reply): Sim e Não | {QUANDO['pergunta']} |",
              f"| `{A.MODELOS['alerta']}` | Imagem (o cartão de situação do dia, 1200 x 628 px) | dois Visit website, com o fim do endereço variável | {QUANDO['alerta']} |",
              f"| `{A.MODELOS['fim']}` | Imagem (o cartão de situação do dia) | dois Visit website, com o fim do endereço variável | {QUANDO['fim']} |", "",
              "As respostas a SIM, NÃO e SAIR não são modelos: o WhatsApp deixa responder livremente durante 24 horas depois de a",
              "pessoa escrever. Quem as escreve é a função `supabase/functions/whatsapp` (ver `docs/alertas_whatsapp.md`).", ""]
    for tipo in TIPOS:
        linhas += [f"## `{A.MODELOS[tipo]}`", "", f"Sai {QUANDO[tipo]}.", ""]
        for lingua, rotulo in LINGUAS.items():
            texto, exemplos = modelo(tipo, lingua)
            cabecalho = (f"**Cabeçalho (Header):** Texto: {A.CABECALHO_PERGUNTA[lingua]}" if tipo == "pergunta"
                         else "**Cabeçalho (Header):** Imagem (exemplo: `plataforma/dados/modelos/exemplo_cartao_whatsapp.png`).")
            linhas += [f"### {rotulo}", "", cabecalho, "", "**Texto (Body):**", "", "```", texto, "```", "", "**Exemplos das variáveis** (com os números de hoje):", ""]
            linhas += [f"- `{{{{{n}}}}}` ({p}): {e}" for n, (p, e) in enumerate(zip(A.PARAMETROS[tipo], exemplos), start=1)]
            linhas += ["", f"**Rodapé (Footer):** {A.RODAPE[lingua]}", ""]
            if tipo == "pergunta":
                sim, nao = A.BOTOES_RESPOSTA[lingua]
                linhas += [f"**Botão 1 (Quick reply):** «{sim}» · **Botão 2 (Quick reply):** «{nao}»", ""]
            else:
                botao_1, botao_2 = A.BOTOES[lingua]
                linhas += [f"**Botão 1 (Visit website, dinâmico):** «{botao_1}» → `{base}/{{{{1}}}}` · exemplo: `{A.sufixos(lingua)[0]}`",
                           f"**Botão 2 (Visit website, dinâmico):** «{botao_2}» → `{base}/{{{{1}}}}` · exemplo: `{A.sufixos(lingua)[1]}`", ""]
    (ROOT / "docs" / "modelos_whatsapp.md").write_text("\n".join(linhas) + "\n")


def textos_base() -> dict:
    """The replies without today's situation (the function uses them until the first morning run fills whatsapp_textos)."""
    return A.conversa_de_hoje({"seguro_mostrar": False}, None, leitor.serie("lugares_por_ordem"), {})


def escrever_textos_base() -> str:
    conteudo = ("// Gerado por scripts/modelos_whatsapp.py a partir de plataforma/alertas_whatsapp.py. Não editar à mão.\n"
                "// As respostas da conversa sem a situação do dia: só se usam enquanto a tabela whatsapp_textos estiver vazia.\n"
                "import type { Conversa } from \"./logica.ts\";\n\n"
                f"export const TEXTOS_BASE: Conversa = {json.dumps(textos_base(), ensure_ascii=False, indent=1)};\n")
    BASE_TS.parent.mkdir(parents=True, exist_ok=True)
    BASE_TS.write_text(conteudo, encoding="utf-8")
    return conteudo


def main():
    escrever_documento()
    escrever_textos_base()
    cartao = A.cartao(boletim_recente(), A.prevista_da_cor(), "pt")
    if cartao:
        (ROOT / "plataforma" / "dados" / "modelos" / "exemplo_cartao_whatsapp.png").write_bytes(cartao)
    print(f"escrito docs/modelos_whatsapp.md, {BASE_TS.relative_to(ROOT)} e o exemplo do cartão")


if __name__ == "__main__":
    main()
