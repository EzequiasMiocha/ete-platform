"""Teste dos alertas no WhatsApp, sem enviar nada nem tocar na lista verdadeira de inscritos.

    cd plataforma && python testar_alertas.py

Simula uma cheia do princípio ao fim (verde, laranja, laranja no dia seguinte, lembrete, vermelho,
verde) com inscritos de teste, e verifica: quem recebe o quê e quando; que cada alerta diz pelo
menos dois lugares, com o lugar da pessoa primeiro quando está em risco; que nada sai com um
boletim antigo; que nenhum número de telefone fica no registo dos envios; a versão 2: as mensagens
com a situação dos próximos 10 dias (cheias e cor da água, dia a dia) e um conselho pessoal, o cartão
de situação e o pedido exacto à API da Meta (imagem, texto, dois botões); e a conversa de 2/12/2026:
a pergunta das boas-vindas com os botões Sim e Não, só quem disse SIM recebe alertas, os textos das
respostas para a função do Supabase (supabase/functions/whatsapp, testada à parte por
scripts/testar_webhook_whatsapp.py) e os limites do WhatsApp.
"""

import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import alertas_whatsapp as A
import inscricoes as I
import leitor

failures = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global failures
    failures += 0 if ok else 1
    print(f"{'ok   ' if ok else 'FALHA'} {name}" + (f"  ({detail})" if detail and not ok else ""))


class Gravador:
    """Collects the messages instead of sending them."""
    modo = "teste"

    def __init__(self):
        self.enviadas = []

    def enviar(self, numero, tipo, lingua, texto, parametros, imagem=None, chave_imagem="", botoes=None, respostas=None):
        self.enviadas.append((numero, tipo, lingua, texto, parametros))
        self.extras = getattr(self, "extras", []) + [(imagem, botoes, respostas)]
        return True, ""

    def concluir(self):
        return ""


# ----------------------------------------------------------------------------- phone numbers
for escrito, esperado in [("84 123 4567", "258841234567"), ("+258 84 123 4567", "258841234567"), ("00258841234567", "258841234567"), ("258871234567", "258871234567"),
                          ("+27 82 123 4567", "27821234567"), ("12345", None), ("81 123 4567", None), ("", None), ("84 123 456", None)]:
    check(f"número '{escrito}'", I.normalizar_telefone(escrito) == esperado, f"deu {I.normalizar_telefone(escrito)}")

# ----------------------------------------------------------------------------- sign-up and leaving (temporary file)
pasta = Path(tempfile.mkdtemp())
loja = I.BaseSQLite(pasta / "subscritores.db")
check("inscrever sem consentimento é recusado", I.inscrever("84 123 4567", "Machubo", "pt", consentimento=False, destino=loja)[0] == "sem_consentimento")
check("inscrever número errado é recusado", I.inscrever("123", "Machubo", "pt", consentimento=True, destino=loja)[0] == "numero_invalido")
check("inscrever", I.inscrever("84 123 4567", "Machubo", "pt", "Ana", True, destino=loja)[0] == "ok")
check("quem se inscreve fica à espera da resposta (pendente), com as boas-vindas por enviar",
      loja.listar()[0]["confirmacao"] == "pendente" and loja.listar()[0]["boas_vindas_utc"] == "" and I.confirmadas(loja.listar()) == [])
check("o mesmo número outra vez não duplica (e volta a ter a pergunta)", I.inscrever("+258841234567", "Machubo", "pt", consentimento=True, destino=loja)[0] == "pergunta_de_novo"
      and len(loja.listar()) == 1)
check("mudar de lugar actualiza", I.inscrever("841234567", "Mecaline", "en", consentimento=True, destino=loja)[0] == "pergunta_de_novo" and loja.listar()[0]["lugar"] == "Mecaline")
I.inscrever("85 765 4321", "", "fr", consentimento=True, destino=loja)
I.inscrever("86 000 1111", "Pateque", "pt", consentimento=True, destino=loja)
check("sair", I.cancelar("86 000 1111", destino=loja) == "ok" and len(I.activas(loja.listar())) == 2)
check("sair com número desconhecido", I.cancelar("87 999 9999", destino=loja) == "nao_encontrado")

# the answer to the welcome question
check("regra da confirmação: inscrição antiga com boas-vindas conta como SIM, sem boas-vindas fica pendente",
      I.confirmacao({"confirmacao": "", "boas_vindas_utc": "2026-11-20"}) == "sim" and I.confirmacao({"confirmacao": "", "boas_vindas_utc": ""}) == "pendente"
      and I.confirmacao({"confirmacao": "nao", "boas_vindas_utc": "x"}) == "nao")
base_respostas = I.BaseSQLite(pasta / "respostas.db")
I.inscrever("84 321 0000", "Machubo", "pt", "Rui Mondlane", True, destino=base_respostas)
rui = base_respostas.listar()[0]
base_respostas.actualizar(rui["id"], {"confirmacao": "sim", "boas_vindas_utc": "2026-12-01T08:00:00+00:00"})
check("quem disse SIM e se inscreve outra vez: já está inscrito (sem nova pergunta)", I.inscrever("843210000", "Machubo", "pt", consentimento=True, destino=base_respostas)[0] == "ja_inscrito")
base_respostas.actualizar(rui["id"], {"confirmacao": "nao"})
resultado = I.inscrever("843210000", "Machubo", "pt", consentimento=True, destino=base_respostas)[0]
rui = base_respostas.listar()[0]
check("quem disse NÃO e volta à plataforma: a pergunta outra vez", resultado == "pergunta_de_novo" and rui["confirmacao"] == "pendente" and rui["boas_vindas_utc"] == "", resultado)



class SupabaseFalso:
    """Answers like Supabase's REST API, keeping the rows in memory."""

    def __init__(self):
        self.linhas, self.pedidos = [], []

    class R:
        def __init__(self, dados=None):
            self.dados, self.ok = dados, True

        def raise_for_status(self):
            pass

        def json(self):
            return self.dados

    def get(self, url, headers, timeout):
        self.pedidos.append(("GET", url, headers))
        return self.R([dict(l) for l in self.linhas])

    def post(self, url, headers, json, timeout):
        self.pedidos.append(("POST", url, headers))
        self.linhas += json
        return self.R()

    def patch(self, url, headers, json, timeout):
        self.pedidos.append(("PATCH", url, headers))
        ident = url.split("id=eq.")[1]
        for linha in self.linhas:
            if linha["id"] == ident:
                linha.update(json)
        return self.R()


falso = SupabaseFalso()
nuvem = I.BaseSupabase("https://exemplo.supabase.co", "chave-de-teste", sessao=falso)
check("Supabase: inscrever", I.inscrever("84 222 3333", "Machubo", "pt", consentimento=True, destino=nuvem)[0] == "ok")
check("Supabase: o mesmo número não duplica", I.inscrever("842223333", "Machubo", "pt", consentimento=True, destino=nuvem)[0] == "pergunta_de_novo" and len(falso.linhas) == 1)
check("Supabase: sair", I.cancelar("84 222 3333", destino=nuvem) == "ok" and falso.linhas[0]["estado"] == "removido")
check("Supabase: usa a tabela subscritores e a chave em cada pedido",
      all("/rest/v1/subscritores" in url and h["apikey"] == "chave-de-teste" for _, url, h in falso.pedidos))

# ----------------------------------------------------------------------------- a flood from start to end
base = leitor.boletim()
lugares = leitor.serie("lugares_por_ordem")
A.ESTADO = pasta / "avisos_whatsapp.json"                     # never touch the real record


def boletim(nivel: str, valido: bool = True) -> dict:
    dias = [{**d, "alerta": nivel if i >= 2 else "verde"} for i, d in enumerate(base["previsao_diaria"])]
    return {**base, "nivel_maximo_provavel": nivel, "seguro_mostrar": valido, "previsao_diaria": dias}


def correr(nivel: str, valido: bool = True, dias_depois: float = 0):
    if dias_depois and A.ESTADO.exists():                   # pretend the last message was sent N days ago
        estado = json.loads(A.ESTADO.read_text())
        estado["enviado_utc"] = (datetime.now(timezone.utc) - timedelta(days=dias_depois)).isoformat(timespec="seconds")
        A.ESTADO.write_text(json.dumps(estado))
    gravador = Gravador()
    resumo = A.executar(loja=loja, envio=gravador, boletim=boletim(nivel, valido))
    return resumo, gravador.enviadas


def responder(telefone: str, resposta: str, destino=None):
    """What the function supabase/functions/whatsapp does when the person answers."""
    destino = destino or loja
    for p in I.activas(destino.listar()):
        if p["telefone"] == telefone:
            destino.actualizar(p["id"], {"confirmacao": resposta, "resposta_utc": I.agora_utc()})


resumo, enviadas = correr("verde")
check("verde: a pergunta das boas-vindas aos novos", [t for _, t, *_ in enviadas] == ["pergunta", "pergunta"], str([t for _, t, *_ in enviadas]))
check("a pergunta na língua de cada um", {l for _, _, l, *_ in enviadas} == {"en", "fr"})
check("a pergunta diz «Bem-vindo(a) ao ETE» e pede SIM ou NÃO (à mão não há botões)", all(t.startswith(A.CABECALHO_PERGUNTA[l]) and A.PERGUNTA_A_MAO[l] in t
                                                                                        for _, _, l, t, _ in enviadas), enviadas[0][3])
resumo, enviadas = correr("verde")
check("verde no dia seguinte: nada (a pergunta não se repete)", enviadas == [])
resumo, enviadas = correr("laranja")
check("laranja antes de alguém responder: nenhum alerta", [t for _, t, *_ in enviadas] == [] and resumo["por_responder"] == 2 and resumo["confirmadas"] == 0, str(resumo))
A.ESTADO.unlink(missing_ok=True)                              # start the flood again, now with the answers
responder("258841234567", "sim")
responder("258857654321", "sim")
I.inscrever("84 444 5555", "Machubo", "pt", "Diz Não", True, destino=loja)
correr("verde")
responder("258844445555", "nao")
resumo, enviadas = correr("laranja", valido=False)
check("laranja com boletim antigo: nada", enviadas == [] and resumo["decisao"] == "nada")
resumo, enviadas = correr("laranja")
check("laranja: alerta a todos os que disseram SIM (e não a quem disse NÃO)", [t for _, t, *_ in enviadas] == ["alerta", "alerta"]
      and "258844445555" not in [n for n, *_ in enviadas], resumo["motivo"])
texto_en = next(texto for _, _, l, texto, _ in enviadas if l == "en")
# Mecaline floods only in a large flood: at orange it is not named; at red it comes first, marked as the person's place
linha_dos_lugares = next((l for l in texto_en.splitlines() if l.startswith("Places that may flood")), "")     # the link at the end opens the person's own place
check("alerta laranja em inglês diz ORANGE e só lugares que alagam primeiro", "ORANGE" in texto_en and linha_dos_lugares and "Mecaline" not in linha_dos_lugares, texto_en)
import re as _re
check("as mensagens não têm emojis (só texto)", not any(_re.search("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]", texto) for _, _, _, texto, _ in enviadas), texto_en)
check("os 10 dias vêm em palavras, com as datas", "until" in linha_dos_lugares or "Next 10 days:" in texto_en, texto_en)
check("a ligação da mensagem abre a página do lugar da pessoa", "?p=zona&lugar=" in texto_en or "—" in texto_en or "http" not in texto_en, texto_en)
check("sem endereço da plataforma, a mensagem não mostra traços", "—" not in texto_en, texto_en)
for _, _, _, texto, parametros in enviadas:
    nomes = parametros[3].split(", ")
    check("alerta com pelo menos dois lugares", len(nomes) >= 2, parametros[3])
    check("parâmetros do modelo sem mudanças de linha", all("\n" not in p for p in parametros))
base_dicas = I.BaseSQLite(pasta / "dicas.db")
I.inscrever("84 777 0001", "Machubo", "pt", consentimento=True, destino=base_dicas, sexo="mulher", faixa_etaria="60_mais", profissao="agricultor")
I.inscrever("84 777 0002", "Machubo", "fr", consentimento=True, destino=base_dicas, profissao="pescador")
I.inscrever("84 777 0003", "Machubo", "pt", consentimento=True, destino=base_dicas, sexo="nao-existe", faixa_etaria="99")
check("respostas desconhecidas ficam vazias", base_dicas.listar()[2]["sexo"] == "" and base_dicas.listar()[2]["faixa_etaria"] == "")
textos = {p["telefone"]: A.mensagem("alerta", p, boletim("laranja"), lugares, {"laranja": "Preparação."})[0] for p in base_dicas.listar()}
check("60 anos ou mais: conselho para combinar ajuda (a idade vem antes da profissão)", "combine já com um vizinho" in textos["258847770001"] and "gado" not in textos["258847770001"])
check("pescador, em francês: não ir ao rio de barco", "en bateau" in textos["258847770002"])
check("sem perfil: só o conselho do nível", textos["258847770003"].count("Preparação.") == 1 and "vizinho" not in textos["258847770003"])
envios_antes = {p["id"]: int(p["envios"] or 0) for p in loja.listar()}
resumo, enviadas = correr("laranja")
check("laranja no dia seguinte: sem repetir", enviadas == [], resumo["motivo"])
check("cada pessoa tem o número de alertas recebidos e a data do último",
      all(int(p["envios"]) >= 1 and p["ultimo_envio_utc"] for p in I.confirmadas(loja.listar())), str([(p["envios"], p["ultimo_envio_utc"][:10]) for p in loja.listar()]))
I.inscrever("82 555 0000", "Machubo", "pt", consentimento=True, destino=loja)
resumo, enviadas = correr("laranja")
check("quem se inscreve durante o alerta recebe a pergunta (o alerta só depois de dizer SIM)", [t for _, t, *_ in enviadas] == ["pergunta"], str([t for _, t, *_ in enviadas]))
responder("258825550000", "sim")
resumo, enviadas = correr("laranja", dias_depois=2.1)
check("laranja passados 2 dias: lembrete", len(enviadas) == 3 and resumo["motivo"].startswith("lembrete"), resumo["motivo"])
resumo, enviadas = correr("vermelho")
check("vermelho: alerta logo (subiu)", len(enviadas) == 3 and "VERMELHO" in enviadas[0][3] + enviadas[1][3] + enviadas[2][3], resumo["motivo"])
texto_en = next(texto for _, _, l, texto, _ in enviadas if l == "en")
check("alerta vermelho põe o lugar da pessoa primeiro", "flood: Mecaline (where you live)," in texto_en, texto_en)
resumo, enviadas = correr("verde")
check("verde depois do alerta: fim de alerta", [t for _, t, *_ in enviadas] == ["fim"] * 3, str([t for _, t, *_ in enviadas]))
resumo, enviadas = correr("verde")
check("verde outra vez: nada", enviadas == [])

registo = A.ESTADO.read_text()
numeros = [r["telefone"] for r in loja.listar()]
check("o registo dos envios não tem números de telefone", not any(n in registo or n[3:] in registo for n in numeros))
check("o resumo não tem números de telefone", not any(n in json.dumps(resumo) for n in numeros))

# ----------------------------------------------------------------------------- the welcome with the situation of the next 10 days (version 2)
verde = boletim("verde")
pessoa = {"lugar": "Machubo", "lingua": "pt", "profissao": "pescador"}
texto, parametros = A.mensagem("boas_vindas", pessoa, verde, lugares, {}, A.prevista_da_cor())
check("boas-vindas: diz as cheias dos próximos 10 dias, com a data", "Cheias nos próximos 10 dias: verde até " in texto, texto)
import pandas as pd
dias_teste = pd.Series(["verde", "verde", "laranja", "laranja", "vermelho"], index=pd.date_range("2026-11-16", periods=5))
check("os 10 dias em palavras: períodos com as datas", A.periodos(dias_teste, {"verde": "verde", "laranja": "laranja", "vermelho": "vermelho"}, "pt")
      == "verde até 17/11, laranja de 18/11 a 19/11, vermelho a 20/11", A.periodos(dias_teste, {}, "pt"))
check("boas-vindas: diz a cor da água e para tratar a água", "Água do rio em Marracuene" in texto and "Trate sempre a água" in texto, texto)
check("boas-vindas: conselho pessoal do pescador", "barco" in parametros[4], parametros[4])
check("boas-vindas: 5 parâmetros sem mudanças de linha e nenhum vazio", len(parametros) == 5 and all(p and "\n" not in p for p in parametros), str(parametros))
com_nome, parametros_com_nome = A.mensagem("boas_vindas", {**pessoa, "nome": "  Ana   Cossa "}, verde, lugares, {}, A.prevista_da_cor())
check("boas-vindas: trata a pessoa pelo nome completo", com_nome.startswith("Olá, Ana Cossa!") and parametros_com_nome[0] == "Ana Cossa", com_nome[:40])
check("sem nome (inscrições antigas), um tratamento neutro", texto.startswith("Olá, amigo(a)!") and parametros[0] == "amigo(a)", texto[:40])
alerta_com_nome, _ = A.mensagem("alerta", {"lugar": "Machubo", "lingua": "en", "nome": "Ana Cossa"}, verde, lugares, {})
check("o alerta começa pelo nome: «Attention, Ana Cossa: FLOOD ALERT…»", alerta_com_nome.startswith("Attention, Ana Cossa: FLOOD ALERT"), alerta_com_nome[:50])
check("boas-vindas: o texto do modelo cabe no limite da Meta (1024)", all(len(A.TEXTOS_MENSAGEM[t_][l]) + sum(len(p) for p in parametros) < 1024
                                                                          for t_ in A.TEXTOS_MENSAGEM for l in ("pt", "en", "fr")))
check("modelos não começam nem acabam com uma variável", all(not v.strip().startswith("{") and not v.strip().endswith("}")
                                                            for t_ in A.TEXTOS_MENSAGEM.values() for v in t_.values()))
png = A.cartao(verde, A.prevista_da_cor(), "pt")
check("o cartão de situação é uma imagem PNG", png is not None and png[:4] == b"\x89PNG" and len(png) < 300_000, str(len(png or b"")))


class MetaFalsa:
    """Answers like the WhatsApp Cloud API and keeps what it was asked."""

    def __init__(self):
        self.pedidos = []

    class R:
        ok, status_code = True, 200

        def __init__(self, dados):
            self.dados = dados

        def json(self):
            return self.dados

    def post(self, url, headers=None, json=None, files=None, data=None, timeout=None):
        self.pedidos.append((url, json, bool(files)))
        return self.R({"id": "IMAGEM-123"} if url.endswith("/media") else {"messages": [{"id": "wamid.1"}]})


meta = MetaFalsa()
api = A.EnvioAPI("token-de-teste", "123456")
api.requests = meta
loja_nova = I.BaseSQLite(pasta / "agora.db")
I.inscrever("84 999 1234", "Machubo", "pt", "Ana Cossa", consentimento=True, destino=loja_nova, profissao="pescador")
ok, erro = A.pergunta_agora("258849991234", loja=loja_nova, envio=api)
mensagens = [j for url, j, _ in meta.pedidos if url.endswith("/messages")]
check("boas-vindas imediata: a pergunta sai logo pela API", ok and len(mensagens) == 1, erro)
if mensagens:
    modelo = mensagens[0]["template"]
    componentes = modelo["components"]
    check("pela API: modelo ete_boas_vindas_pergunta, em pt_PT, com o texto e os dois botões de resposta",
          modelo["name"] == "ete_boas_vindas_pergunta" and modelo["language"]["code"] == "pt_PT" and [c["type"] for c in componentes] == ["body", "button", "button"],
          str(componentes))
    check("pela API: o texto leva o nome e o lugar", [p["text"] for p in componentes[0]["parameters"]] == ["Ana Cossa", "Machubo"], str(componentes[0]))
    check("pela API: o botão Sim manda ETE_SIM e o botão Não manda ETE_NAO",
          [(c["sub_type"], c["index"], c["parameters"][0]) for c in componentes[1:]] == [("quick_reply", "0", {"type": "payload", "payload": "ETE_SIM"}),
                                                                                       ("quick_reply", "1", {"type": "payload", "payload": "ETE_NAO"})], str(componentes[1:]))
    check("pela API: a pergunta não carrega imagem nenhuma", not any(f for _, _, f in meta.pedidos))
check("sem lugar escolhido, o botão leva à primeira página", A.sufixos("pt") == ["?p=inicio&lang=pt", "?p=alertas&lang=pt"])
check("um lugar com espaços e acentos fica bem escrito no endereço", A.sufixos("fr", "São Francisco Xavier")[0] == "?p=zona&lugar=S%C3%A3o%20Francisco%20Xavier&lang=fr")
check("a pergunta fica registada e não se repete", A.pergunta_agora("258849991234", loja=loja_nova, envio=api) == (False, "já recebeu")
      and loja_nova.listar()[0]["boas_vindas_utc"] and loja_nova.listar()[0]["confirmacao"] == "pendente")
gravador = Gravador()
A.executar(loja=loja_nova, envio=gravador, boletim=verde, gravar_estado=False)
check("a corrida diária não repete a pergunta a quem já a recebeu", gravador.enviadas == [])
responder("258849991234", "nao", loja_nova)
check("quem disse NÃO não recebe a pergunta sozinho", A.pergunta_agora("258849991234", loja=loja_nova, envio=api) == (False, "já recebeu"))
I.inscrever("84 999 1234", "Machubo", "pt", "Ana Cossa", consentimento=True, destino=loja_nova)
check("... mas recebe-a outra vez se voltar a inscrever-se na plataforma", A.pergunta_agora("258849991234", loja=loja_nova, envio=api)[0])
responder("258849991234", "sim", loja_nova)
check("quem disse SIM não recebe a pergunta outra vez", A.pergunta_agora("258849991234", loja=loja_nova, envio=api) == (False, "já confirmou"))
check("sem a API (envio à mão), a pergunta espera pela corrida da manhã", A.pergunta_agora("258849991234", loja=loja_nova, envio=A.EnvioAssistido(pasta)) == (False, "não configurado"))

# ----------------------------------------------------------------------------- the texts of the conversation (read by the function in Supabase)
conversa = A.conversa_de_hoje(verde, A.prevista_da_cor(), lugares, {"pt": "IMG-PT"})
bruto = json.dumps(conversa, ensure_ascii=False)
check("textos da conversa: as três línguas e todos os lugares", set(conversa["linguas"]) == {"pt", "en", "fr"} and len(conversa["lugares"]) == lugares["lugar"].nunique())
check("textos da conversa: nenhum dado pessoal (nenhum número de telefone)", not _re.search(r"\d{9,}", bruto))
check("textos da conversa: a situação de hoje já está escrita (sem {cheia} nem {agua})", "{cheia}" not in bruto and "{agua}" not in bruto)
sobras = set(_re.findall(r"\{[a-z_]+\}", bruto))
check("textos da conversa: só ficam as lacunas que a função preenche", sobras <= {"{nome}", "{lugar}", "{pessoal}", "{link}", "{inscricao}"}, str(sobras))
perfis = [{"faixa_etaria": f, "profissao": p} for f in [""] + list(I.OPCOES["faixa_etaria"]) for p in [""] + list(I.OPCOES["profissao"])]
nome_longo = "Maria " + "Muito " * 12 + "Comprida"
maior = max(len(A.texto_conversa(t, {"nome": nome_longo, "lugar": lugar, "lingua": l, **perfil}, conversa))
            for t in A.TEXTOS_CONVERSA for l in ("pt", "en", "fr") for lugar in list(conversa["lugares"])[:30] + [""] for perfil in perfis[::7])
check("cada resposta cabe por baixo do cartão (limite do WhatsApp: 1024 caracteres)", maior <= 1024, str(maior))
check("os botões Sim e Não cabem (20 caracteres) e o rodapé também (60)", all(len(b) <= 20 for v in A.BOTOES_RESPOSTA.values() for b in v)
      and all(len(v) <= 60 for v in A.RODAPE.values()) and all(len(v) <= 60 for v in A.CABECALHO_PERGUNTA.values()))
check("o modelo da pergunta cabe no limite da Meta e não acaba numa variável", all(len(v) < 1024 and not v.strip().endswith("}") for v in A.TEXTOS_MENSAGEM["pergunta"].values()))
sim = A.texto_conversa("sim", {"nome": "Ana Cossa", "lugar": "Machubo", "lingua": "pt", "profissao": "pescador"}, conversa)
check("resposta a SIM: agradece, diz os próximos 10 dias, o lugar e o conselho do perfil, e como sair",
      sim.startswith("Obrigado, Ana Cossa!") and "Cheias nos próximos 10 dias: " in sim and "barco" in sim and "SAIR" in sim
      and sim.endswith("/?p=zona&lugar=Machubo&lang=pt"), sim)
nao = A.texto_conversa("nao", {"nome": "Ana Cossa", "lingua": "fr"}, conversa)
check("resposta a NÃO: agradece e diz como voltar (em francês)", nao.startswith("Merci pour votre réponse, Ana Cossa.") and nao.endswith("?p=alertas&lang=fr"), nao)
check("as mensagens da conversa não têm emojis", not _re.search("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]", bruto))


class SupabaseTextos(SupabaseFalso):
    def __init__(self):
        super().__init__()
        self.textos = []

    def post(self, url, headers, json, timeout):
        if "/whatsapp_textos" in url:
            self.textos.append((url, headers, json))
            return self.R()
        return super().post(url, headers, json, timeout)


nuvem_textos = SupabaseTextos()
base_nuvem = I.BaseSupabase("https://exemplo.supabase.co", "chave-de-teste", sessao=nuvem_textos)
meta = MetaFalsa()
api = A.EnvioAPI("token-de-teste", "123456")
api.requests = meta
check("publicar os textos de hoje: vão para a tabela whatsapp_textos", A.publicar_conversa(api, base_nuvem, verde, A.prevista_da_cor(), lugares) == "publicada"
      and len(nuvem_textos.textos) == 1)
if nuvem_textos.textos:
    url, cabecalhos, linhas = nuvem_textos.textos[0]
    check("... numa só linha «hoje», que se substitui todas as manhãs", "on_conflict=id" in url and "merge-duplicates" in cabecalhos["Prefer"]
          and linhas[0]["id"] == "hoje" and linhas[0]["dados"]["versao"] == 1)
    check("... com o cartão de cada língua carregado na Meta uma vez", sum(1 for _, _, f in meta.pedidos if f) == 3
          and all(linhas[0]["dados"]["linguas"][l]["imagem_id"] == "IMAGEM-123" for l in ("pt", "en", "fr")))
check("com a base no computador (SQLite) não há função a quem dar os textos", A.publicar_conversa(api, loja, verde, None, lugares) == "sem Supabase")
check("com um boletim antigo, os textos dizem «previsão indisponível» e não levam cartão",
      "Previsão indisponível" in A.conversa_de_hoje(boletim("laranja", valido=False), None, lugares, {})["linguas"]["pt"]["sim"])


class SupabaseAntigo(SupabaseFalso):
    """A table made before 2/12/2026: it refuses the new columns."""

    class Recusa:
        status_code, ok, text = 400, False, '{"code":"PGRST204","message":"Could not find the \'confirmacao\' column"}'

        def raise_for_status(self):
            raise RuntimeError("400")

    def post(self, url, headers, json, timeout):
        if any(c in linha for linha in json for c in I.NOVAS):
            self.pedidos.append(("RECUSADO", url, headers))
            return self.Recusa()
        return super().post(url, headers, json, timeout)


antigo = SupabaseAntigo()
check("tabela antiga sem as colunas novas: a inscrição guarda-se na mesma",
      I.inscrever("84 666 7777", "Machubo", "pt", "Teresa Nhaca", True, destino=I.BaseSupabase("https://exemplo.supabase.co", "k", sessao=antigo))[0] == "ok"
      and len(antigo.linhas) == 1 and "confirmacao" not in antigo.linhas[0] and any(p[0] == "RECUSADO" for p in antigo.pedidos), str(antigo.pedidos))

# ----------------------------------------------------------------------------- the test phase (only the team's numbers, 3/12/2026)
import os

base_teste = I.BaseSQLite(pasta / "fase_de_teste.db")
I.inscrever("84 100 0001", "Machubo", "pt", "Equipa Um", True, destino=base_teste)
I.inscrever("84 100 0002", "Machubo", "pt", "Publico Dois", True, destino=base_teste)
os.environ["WHATSAPP_NUMEROS_TESTE"] = "+258 84 100 0001, 82 999 0000 ;"
check("fase de teste: a lista lê-se com espaços, + e vírgulas", I.numeros_de_teste() == {"258841000001", "258829990000"}, str(I.numeros_de_teste()))
meta = MetaFalsa()
api = A.EnvioAPI("token-de-teste", "123456")
api.requests = meta
check("fase de teste: a pergunta sai para um número da equipa", A.pergunta_agora("258841000001", loja=base_teste, envio=api)[0])
check("fase de teste: não sai para os outros, e a inscrição fica intacta", A.pergunta_agora("258841000002", loja=base_teste, envio=api) == (False, "fase de teste")
      and next(p for p in base_teste.listar() if p["telefone"] == "258841000002")["boas_vindas_utc"] == "")
responder("258841000001", "sim", base_teste)
base_teste.actualizar(next(p for p in base_teste.listar() if p["telefone"] == "258841000002")["id"], {"confirmacao": "sim", "boas_vindas_utc": "2026-11-01"})
gravador = Gravador()
A.ESTADO.unlink(missing_ok=True)
resumo = A.executar(loja=base_teste, envio=gravador, boletim=boletim("laranja"), gravar_estado=False, publicar=False)
check("fase de teste: o alerta só vai para a equipa (mesmo a quem disse SIM antes)", [n for n, *_ in gravador.enviadas] == ["258841000001"]
      and resumo["fase_de_teste"] and resumo["a_espera_da_abertura"] == 1, str(resumo))
del os.environ["WHATSAPP_NUMEROS_TESTE"]
base_teste.actualizar(next(p for p in base_teste.listar() if p["telefone"] == "258841000002")["id"], {"confirmacao": "pendente", "boas_vindas_utc": ""})
gravador = Gravador()
A.executar(loja=base_teste, envio=gravador, boletim=boletim("verde"), gravar_estado=False, publicar=False)
check("ao abrir (sem a lista), quem esperava recebe a pergunta na corrida seguinte", [(n, t) for n, t, *_ in gravador.enviadas] == [("258841000002", "pergunta")]
      and I.numeros_de_teste() is None and I.pode_receber("258841000002"))

# the templates as the Meta API takes them, and the base texts of the function (generated from this code)
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import modelos_whatsapp as M  # noqa: E402

pergunta_api = M.definicao_api("pergunta", "pt")
check("modelo da pergunta para a API: cabeçalho de texto, corpo com exemplo, rodapé e duas respostas rápidas",
      [c["type"] for c in pergunta_api["components"]] == ["HEADER", "BODY", "FOOTER", "BUTTONS"] and pergunta_api["components"][0]["text"] == "Bem-vindo(a) ao ETE"
      and pergunta_api["components"][1]["example"]["body_text"] == [["Ana Cossa", "Machubo"]]
      and pergunta_api["components"][3]["buttons"] == [{"type": "QUICK_REPLY", "text": "Sim"}, {"type": "QUICK_REPLY", "text": "Não"}]
      and pergunta_api["category"] == "UTILITY" and pergunta_api["language"] == "pt_PT", json.dumps(pergunta_api, ensure_ascii=False))
alerta_api = M.definicao_api("alerta", "en", "HANDLE")
check("modelo do alerta para a API: imagem, sete variáveis com exemplos e dois botões de ligação",
      alerta_api["components"][0] == {"type": "HEADER", "format": "IMAGE", "example": {"header_handle": ["HANDLE"]}}
      and len(alerta_api["components"][1]["example"]["body_text"][0]) == 7 and [b["type"] for b in alerta_api["components"][3]["buttons"]] == ["URL", "URL"]
      and all(b["url"].endswith("/{{1}}") for b in alerta_api["components"][3]["buttons"]))
ficheiro_base = (Path(__file__).resolve().parents[1] / "supabase/functions/whatsapp/textos_base.ts").read_text(encoding="utf-8")
check("os textos de base da função estão em dia com este código (senão: python scripts/modelos_whatsapp.py)",
      json.dumps(M.textos_base(), ensure_ascii=False, indent=1) in ficheiro_base)

print("ALERTAS SEM ERROS" if not failures else f"{failures} ERRO(S)")
sys.exit(1 if failures else 0)
