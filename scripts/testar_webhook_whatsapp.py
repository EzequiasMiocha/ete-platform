"""Teste de ponta a ponta da função que responde no WhatsApp (supabase/functions/whatsapp), sem internet.

    python scripts/testar_webhook_whatsapp.py        (precisa do Deno: https://deno.com; no GitHub corre sozinho)

Arranca neste computador um Supabase falso (a tabela subscritores e a whatsapp_textos) e uma API do WhatsApp
falsa, corre a função verdadeira no Deno apontada para eles e manda-lhe webhooks assinados como os da Meta.
Verifica: a verificação do webhook; que sem a assinatura certa nada acontece; SIM, NÃO, SAIR, outras palavras,
botões dos modelos e botões da conversa; quem não está inscrito; a mesma mensagem duas vezes; os textos de base
quando ainda não há textos de hoje; a tabela sem as colunas novas; e que nenhum número vai para o registo.
Cada resposta da função tem de ser igual, letra a letra, à que o Python escreve (alertas_whatsapp.texto_conversa).
"""

import hashlib
import hmac
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plataforma"))
sys.path.insert(0, str(ROOT / "scripts"))

import alertas_whatsapp as A  # noqa: E402
import leitor  # noqa: E402
import modelos_whatsapp as M  # noqa: E402

FUNCAO = ROOT / "supabase" / "functions" / "whatsapp" / "index.ts"
SEGREDO, VERIFICAR, CHAVE = "segredo-de-teste", "palavra-de-verificacao", "chave-de-teste"
falhas = 0


def check(nome: str, ok: bool, detalhe: str = "") -> None:
    global falhas
    falhas += 0 if ok else 1
    print(f"{'ok   ' if ok else 'FALHA'} {nome}" + (f"\n      {detalhe[:600]}" if detalhe and not ok else ""))


# ----------------------------------------------------------------------------- the fake Supabase and the fake WhatsApp API
class Mundo:
    def __init__(self):
        self.linhas, self.conversa, self.graph, self.sem_colunas_novas = [], None, [], False


mundo = Mundo()


class Supabase(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _responder(self, codigo: int, dados=None):
        corpo = json.dumps(dados).encode() if dados is not None else b""
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.headers.get("apikey") != CHAVE:
            return self._responder(401, {"message": "sem chave"})
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/rest/v1/subscritores":
            linhas = [l for l in mundo.linhas if l["telefone"] == q["telefone"][3:] and l["estado"] == q.get("estado", "eq.activa")[3:]]
            linhas.sort(key=lambda l: l["criado_utc"], reverse=True)
            return self._responder(200, linhas[:int(q.get("limit", 100))])
        if u.path == "/rest/v1/whatsapp_textos":
            return self._responder(200, [{"dados": mundo.conversa}] if mundo.conversa else [])
        self._responder(404, {})

    def do_PATCH(self):
        u = urlparse(self.path)
        ident = parse_qs(u.query)["id"][0][3:]
        dados = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if mundo.sem_colunas_novas and set(dados) & set(A.inscricoes.NOVAS):
            return self._responder(400, {"code": "PGRST204", "message": "Could not find the 'confirmacao' column"})
        for linha in mundo.linhas:
            if linha["id"] == ident:
                linha.update(dados)
        self._responder(204)


class Graph(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        corpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        mundo.graph.append({"url": self.path, "token": self.headers.get("Authorization"), **corpo})
        resposta = json.dumps({"messages": [{"id": "wamid.resposta"}]} if "to" in corpo else {"success": True}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(resposta)))
        self.end_headers()
        self.wfile.write(resposta)


def servidor(classe) -> ThreadingHTTPServer:
    s = ThreadingHTTPServer(("127.0.0.1", 0), classe)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def porta_livre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ----------------------------------------------------------------------------- talking to the function as Meta does
def chamar(metodo: str, caminho: str = "/", corpo: bytes = b"", assinatura: str | None = "certa") -> tuple[int, str]:
    cabecalhos = {"Content-Type": "application/json"}
    if assinatura == "certa":
        cabecalhos["X-Hub-Signature-256"] = "sha256=" + hmac.new(SEGREDO.encode(), corpo, hashlib.sha256).hexdigest()
    elif assinatura:
        cabecalhos["X-Hub-Signature-256"] = assinatura
    pedido = Request(f"{ENDERECO}{caminho}", data=corpo if metodo == "POST" else None, headers=cabecalhos, method=metodo)
    try:
        with urlopen(pedido, timeout=20) as r:
            return r.status, r.read().decode()
    except HTTPError as e:
        return e.code, e.read().decode()


def webhook(*mensagens: dict) -> bytes:
    return json.dumps({"object": "whatsapp_business_account", "entry": [{"id": "WABA", "changes": [
        {"field": "messages", "value": {"messaging_product": "whatsapp", "metadata": {"phone_number_id": "123"},
                                        "contacts": [{"profile": {"name": "Alguém"}, "wa_id": m["from"]} for m in mensagens], "messages": list(mensagens)}}]}]}).encode()


contador = 0


def texto(de: str, corpo: str) -> dict:
    global contador
    contador += 1
    return {"from": de, "id": f"wamid.T{contador}", "timestamp": "1764670000", "type": "text", "text": {"body": corpo}}


def botao_modelo(de: str, carga: str, titulo: str) -> dict:
    global contador
    contador += 1
    return {"from": de, "id": f"wamid.B{contador}", "timestamp": "1764670000", "type": "button", "button": {"payload": carga, "text": titulo}}


def botao_conversa(de: str, ident: str, titulo: str) -> dict:
    global contador
    contador += 1
    return {"from": de, "id": f"wamid.I{contador}", "timestamp": "1764670000", "type": "interactive",
            "interactive": {"type": "button_reply", "button_reply": {"id": ident, "title": titulo}}}


def enviar(*mensagens: dict) -> list[dict]:
    """Send a webhook and return the answers (without the read receipts)."""
    antes = len(mundo.graph)
    codigo, _ = chamar("POST", corpo=webhook(*mensagens))
    assert codigo == 200, codigo
    return [g for g in mundo.graph[antes:] if g.get("status") != "read"]


def pessoa(telefone: str) -> dict:
    return next(l for l in mundo.linhas if l["telefone"] == telefone)


# ----------------------------------------------------------------------------- the test
def main() -> int:
    global ENDERECO
    deno = shutil.which("deno")
    if not deno:
        print("O Deno não está instalado neste computador: teste saltado (no GitHub corre sempre).")
        return 1 if os.environ.get("GITHUB_ACTIONS") == "true" else 0

    lugares = leitor.serie("lugares_por_ordem")
    boletim = {**M.boletim_recente(), "seguro_mostrar": True}
    hoje = A.conversa_de_hoje(boletim, A.prevista_da_cor(), lugares, {"pt": "IMG-PT", "en": "IMG-EN", "fr": "IMG-FR"})
    mundo.conversa = hoje
    primeiro = lugares.loc[lugares["categoria"] == "alaga primeiro", "lugar"].iloc[0]
    agora = "2026-12-01T08:00:00+00:00"
    base = {"estado": "activa", "boas_vindas_utc": agora, "criado_utc": agora, "nome": "", "lugar": "", "lingua": "pt", "faixa_etaria": "", "profissao": "",
            "ultima_mensagem_id": "", "resposta_utc": ""}
    mundo.linhas = [
        {**base, "id": "ana", "telefone": "258841110001", "nome": "Ana Cossa", "lugar": "Machubo", "profissao": "pescador", "confirmacao": "pendente"},
        {**base, "id": "marie", "telefone": "258841110002", "nome": "Marie Dubois", "lugar": primeiro, "lingua": "fr", "faixa_etaria": "60_mais",
         "profissao": "agricultor", "confirmacao": "pendente"},
        {**base, "id": "joao", "telefone": "258841110003", "nome": "João Mabjaia", "confirmacao": "sim"},
        {**base, "id": "antigo", "telefone": "258841110004", "nome": "", "lugar": "Machubo", "lingua": "en", "confirmacao": ""},
        {**base, "id": "saiu", "telefone": "258841110005", "nome": "Rosa", "estado": "removido", "confirmacao": "sim"},
        {**base, "id": "nova", "telefone": "258841110006", "nome": "Lurdes Tembe", "lugar": "Machubo", "confirmacao": "pendente"},
    ]
    numeros = [l["telefone"] for l in mundo.linhas] + ["258841119999"]

    supa, graph = servidor(Supabase), servidor(Graph)
    porta = porta_livre()
    ENDERECO = f"http://127.0.0.1:{porta}"
    ambiente = {**os.environ, "SUPABASE_URL": f"http://127.0.0.1:{supa.server_port}", "SUPABASE_SERVICE_ROLE_KEY": CHAVE, "WHATSAPP_TOKEN": "token-de-teste",
                "WHATSAPP_PHONE_ID": "123", "WHATSAPP_VERIFY_TOKEN": VERIFICAR, "META_APP_SECRET": SEGREDO,
                "WHATSAPP_GRAPH_URL": f"http://127.0.0.1:{graph.server_port}/v21.0", "ETE_PORTA_LOCAL": str(porta)}
    processo = subprocess.Popen([deno, "run", "--allow-net=127.0.0.1", "--allow-env", str(FUNCAO)], env=ambiente, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
    registo: list[str] = []
    pronto = threading.Event()

    def ler():
        for linha in processo.stdout:
            registo.append(linha)
            if "pronto" in linha:
                pronto.set()

    threading.Thread(target=ler, daemon=True).start()
    try:
        if not pronto.wait(120):
            check("a função arranca no Deno", False, "".join(registo))
            return 1
        check("a função arranca no Deno", True)

        # the webhook check that Meta does once
        codigo, corpo = chamar("GET", f"/?hub.mode=subscribe&hub.verify_token={VERIFICAR}&hub.challenge=4815162342")
        check("verificação do webhook com a palavra certa: devolve o desafio", codigo == 200 and corpo == "4815162342", f"{codigo} {corpo}")
        codigo, _ = chamar("GET", "/?hub.mode=subscribe&hub.verify_token=outra&hub.challenge=1")
        check("verificação com a palavra errada: recusada", codigo == 403, str(codigo))

        # nothing happens without Meta's signature
        corpo = webhook(botao_modelo("258841110001", "ETE_SIM", "Sim"))
        codigo_sem, _ = chamar("POST", corpo=corpo, assinatura=None)
        codigo_errada, _ = chamar("POST", corpo=corpo, assinatura="sha256=" + "0" * 64)
        check("sem assinatura ou com assinatura errada: 401 e nada muda", codigo_sem == 401 and codigo_errada == 401 and not mundo.graph
              and pessoa("258841110001")["confirmacao"] == "pendente", f"{codigo_sem} {codigo_errada}")

        # SIM on the button of the welcome template
        msg = botao_modelo("258841110001", "ETE_SIM", "Sim")
        respostas = enviar(msg)
        ana = pessoa("258841110001")
        check("SIM (botão do modelo): fica «sim», com a data e a mensagem tratada",
              ana["confirmacao"] == "sim" and ana["resposta_utc"] and ana["ultima_mensagem_id"] == msg["id"], str(ana))
        esperado = A.texto_conversa("sim", ana, hoje)
        check("SIM: responde com o cartão do dia e o texto igual ao do Python",
              len(respostas) == 1 and respostas[0]["type"] == "image" and respostas[0]["image"] == {"id": "IMG-PT", "caption": esperado} and respostas[0]["to"] == "258841110001",
              json.dumps(respostas, ensure_ascii=False))
        check("a pessoa vê os dois vistos azuis (lida)", any(g.get("status") == "read" and g.get("message_id") == msg["id"] for g in mundo.graph))
        check("cada pedido à API leva o token", all(g["token"] == "Bearer token-de-teste" and g["url"] == "/v21.0/123/messages" for g in mundo.graph))
        check("a mesma mensagem outra vez (a Meta repete): nenhuma resposta nova", enviar(msg) == [])

        # SIM written in French, with the advice for 60 and over before the occupation
        respostas = enviar(texto("258841110002", "Oui, merci"))
        marie = pessoa("258841110002")
        esperado = A.texto_conversa("sim", marie, hoje)
        check("«Oui, merci» (francês): fica «sim»; o texto tem o lugar e o conselho dos 60 anos, igual ao do Python",
              marie["confirmacao"] == "sim" and respostas and respostas[0]["image"]["caption"] == esperado and "voisin" in esperado,
              json.dumps(respostas, ensure_ascii=False)[:600])

        # someone who said SIM and writes: today's situation; SAIR: stops; then any word: the question again, with buttons
        respostas = enviar(texto("258841110003", "Bom dia"))
        check("quem já disse SIM e escreve «Bom dia»: a situação de hoje", respostas and respostas[0]["image"]["caption"] == A.texto_conversa("hoje", pessoa("258841110003"), hoje)
              and pessoa("258841110003")["confirmacao"] == "sim", json.dumps(respostas, ensure_ascii=False)[:400])
        respostas = enviar(texto("258841110003", "SAIR"))
        check("SAIR: fica «nao» e confirma que deixou de receber", pessoa("258841110003")["confirmacao"] == "nao" and respostas
              and respostas[0]["text"]["body"] == A.texto_conversa("sair", pessoa("258841110003"), hoje), json.dumps(respostas, ensure_ascii=False))
        respostas = enviar(texto("258841110003", "olá"))
        pergunta = respostas[0] if respostas else {}
        check("depois de sair, «olá»: a pergunta outra vez, com os botões Sim e Não", pergunta.get("type") == "interactive"
              and pergunta["interactive"]["body"]["text"] == A.texto_conversa("pergunta", pessoa("258841110003"), hoje)
              and [b["reply"] for b in pergunta["interactive"]["action"]["buttons"]] == [{"id": "ETE_SIM", "title": "Sim"}, {"id": "ETE_NAO", "title": "Não"}]
              and pergunta["interactive"]["footer"]["text"] == A.RODAPE["pt"], json.dumps(respostas, ensure_ascii=False))
        respostas = enviar(botao_conversa("258841110003", "ETE_SIM", "Sim"))
        check("carrega em Sim nesse botão: volta a receber", pessoa("258841110003")["confirmacao"] == "sim" and respostas
              and respostas[0]["image"]["caption"] == A.texto_conversa("sim", pessoa("258841110003"), hoje))

        # NÃO
        respostas = enviar(botao_modelo("258841110006", "ETE_NAO", "Não"))
        check("NÃO (botão do modelo): fica «nao» e agradece", pessoa("258841110006")["confirmacao"] == "nao" and respostas
              and respostas[0]["text"]["body"] == A.texto_conversa("nao", pessoa("258841110006"), hoje), json.dumps(respostas, ensure_ascii=False))

        # signed up before 2/12/2026 (had the old welcome): counts as SIM
        respostas = enviar(texto("258841110004", "hello"))
        check("inscrição antiga (já tinha as boas-vindas): conta como SIM e recebe a situação em inglês",
              respostas and respostas[0]["image"]["caption"] == A.texto_conversa("hoje", pessoa("258841110004"), hoje) and pessoa("258841110004")["confirmacao"] == "")

        # not on the list
        respostas = enviar(texto("258841119999", "Hello"))
        check("número que não está inscrito: como se inscrever, em inglês", respostas and respostas[0]["text"]["body"] == A.texto_conversa("desconhecido", {"lingua": "en"}, hoje))
        respostas = enviar(texto("258841110005", "Sim"))
        check("quem saiu na plataforma e escreve SIM: como se inscrever (não volta sozinho)", respostas
              and respostas[0]["text"]["body"] == A.texto_conversa("desconhecido", {"lingua": "pt"}, hoje) and pessoa("258841110005")["estado"] == "removido")

        # only delivery receipts; two messages in one call
        antes = len(mundo.graph)
        so_recibos = json.dumps({"object": "whatsapp_business_account", "entry": [{"id": "W", "changes": [{"field": "messages", "value": {"statuses": [
            {"id": "wamid.x", "status": "delivered", "recipient_id": "258841110001"}]}}]}]}).encode()
        check("só recibos de entrega: 200 e nada é enviado", chamar("POST", corpo=so_recibos)[0] == 200 and len(mundo.graph) == antes)
        respostas = enviar(texto("258841110001", "ok"), texto("258841110002", "?"))
        check("duas mensagens no mesmo pedido: duas respostas", len(respostas) == 2, str(len(respostas)))

        # before the first morning run: the base texts
        mundo.conversa = None
        pessoa("258841110006")["confirmacao"] = "pendente"
        respostas = enviar(texto("258841110006", "sim"))
        check("sem textos de hoje: usa os de base (sem cartão), iguais aos do Python",
              respostas and respostas[0]["type"] == "text" and respostas[0]["text"]["body"] == A.texto_conversa("sim", pessoa("258841110006"), M.textos_base()),
              json.dumps(respostas, ensure_ascii=False)[:400])
        ficheiro = (ROOT / "supabase/functions/whatsapp/textos_base.ts").read_text(encoding="utf-8")
        check("textos_base.ts está em dia com o Python (correr scripts/modelos_whatsapp.py)",
              json.dumps(M.textos_base(), ensure_ascii=False, indent=1) in ficheiro)

        # a table made before 2/12/2026 without the new columns: no answer, and the log says what to do
        mundo.sem_colunas_novas, mundo.conversa = True, hoje
        pessoa("258841110006")["confirmacao"] = "pendente"
        respostas = enviar(texto("258841110006", "sim"))
        time.sleep(0.3)
        check("tabela sem as colunas novas: não responde e o registo manda correr a versão 3 do SQL",
              respostas == [] and any("versão 3" in l for l in registo), "".join(registo[-5:]))
        mundo.sem_colunas_novas = False

        time.sleep(0.3)
        tudo = "".join(registo)
        check("nenhum número de telefone no registo da função", not any(n in tudo or n[3:] in tudo for n in numeros), tudo[-800:])
    finally:
        processo.terminate()
        processo.wait(10)
        supa.shutdown()
        graph.shutdown()
    print("FUNÇÃO DO WHATSAPP SEM ERROS" if not falhas else f"{falhas} ERRO(S)")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
