"""Ligar o WhatsApp do ETE: verifica cada peça e diz o que falta, pela ordem certa.

    python scripts/ligar_whatsapp.py                    # só verifica (não muda nada)
    python scripts/ligar_whatsapp.py --criar-modelos    # submete à Meta os modelos que faltam (os três, nas três línguas)
    python scripts/ligar_whatsapp.py --subscrever       # liga a conta do WhatsApp à app, para as respostas chegarem à função
    python scripts/ligar_whatsapp.py --publicar-textos  # escreve já os textos de hoje das respostas no Supabase
    python scripts/ligar_whatsapp.py --tudo             # as três coisas

No GitHub (sem pôr segredos neste computador): Actions > Ligar o WhatsApp > Run workflow.

Lê as definições do ambiente ou do ficheiro .env (nunca as mostra):
  WHATSAPP_TOKEN, WHATSAPP_PHONE_ID   o token permanente (System User) e o «Phone number ID»
  WHATSAPP_WABA_ID                    o «WhatsApp Business Account ID» (para os modelos e o webhook)
  WHATSAPP_APP_ID                     o «App ID» (só para submeter os modelos com imagem no cabeçalho)
  WHATSAPP_VERIFY_TOKEN               a palavra de verificação do webhook (a mesma na app da Meta)
  SUPABASE_URL, SUPABASE_SERVICE_KEY  a base de dados (com ETE_SUBSCRITORES=supabase)
Internet: poucos KB (a imagem de exemplo dos modelos tem cerca de 100 KB e só vai uma vez).
"""

import argparse
import json
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plataforma"))
sys.path.insert(0, str(ROOT / "scripts"))
try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except ImportError:
    pass

import alertas_whatsapp as A  # noqa: E402
import inscricoes as I  # noqa: E402

GRAPH = os.environ.get("WHATSAPP_GRAPH_URL", f"https://graph.facebook.com/{os.environ.get('WHATSAPP_API_VERSION', 'v21.0')}").rstrip("/")
falta: list[str] = []


def d(nome: str) -> str:
    return os.environ.get(nome, "").strip()


def linha(ok: bool | None, texto: str, conselho: str = "") -> None:
    marca = {True: "ok   ", False: "FALTA", None: "aviso"}[ok]
    print(f"  {marca} {texto}")
    if ok is False:
        falta.append(conselho or texto)
    elif ok is None and conselho:
        print(f"        {conselho}")


def graph(metodo: str, caminho: str, **kw):
    kw.setdefault("timeout", 60)
    cabecalhos = {"Authorization": f"Bearer {d('WHATSAPP_TOKEN')}", **kw.pop("headers", {})}
    return requests.request(metodo, f"{GRAPH}/{caminho.lstrip('/')}", headers=cabecalhos, **kw)


def erro_da_meta(r) -> str:
    try:
        e = r.json().get("error", {})
        return f"{e.get('message', '')} (código {e.get('code', '')})"[:240]
    except ValueError:
        return f"HTTP {r.status_code}"


# ----------------------------------------------------------------------------- 1. the settings
def definicoes() -> None:
    print("\n1. Definições (só se diz se existem; os valores nunca aparecem)")
    for nome, para in [("WHATSAPP_TOKEN", "enviar mensagens"), ("WHATSAPP_PHONE_ID", "o número que envia"), ("WHATSAPP_WABA_ID", "os modelos e o webhook"),
                       ("SUPABASE_URL", "a base de dados"), ("SUPABASE_SERVICE_KEY", "a base de dados"), ("WHATSAPP_VERIFY_TOKEN", "verificar o webhook")]:
        linha(bool(d(nome)), f"{nome} ({para})", f"Definir {nome} nos segredos do GitHub (e no .env, se correr aqui). Ver guias/alertas_whatsapp.md.")
    linha(True if d("WHATSAPP_APP_ID") else None, "WHATSAPP_APP_ID (só para submeter os modelos com imagem pela API)",
          "Sem ele, os modelos com imagem (alerta e fim) submetem-se à mão no WhatsApp Manager.")
    linha(d("ETE_SUBSCRITORES").lower() == "supabase" or bool(os.environ.get("GITHUB_ACTIONS")), "ETE_SUBSCRITORES=supabase",
          "No .env: ETE_SUBSCRITORES=supabase (no GitHub já está no processo).")
    teste = I.numeros_de_teste()
    if teste is None:
        print("        fase: aberto a todos (WHATSAPP_NUMEROS_TESTE vazio)")
    else:
        linha(bool(teste) or False, f"fase de teste: só {len(teste)} número(s) recebem mensagens (WHATSAPP_NUMEROS_TESTE)",
              "WHATSAPP_NUMEROS_TESTE não tem nenhum número válido: escrever os números separados por vírgulas, por exemplo 258841234567, 258821234567.")


# ----------------------------------------------------------------------------- 2. the database
def base_de_dados() -> None:
    print("\n2. Base de dados (Supabase)")
    if not (d("SUPABASE_URL") and d("SUPABASE_SERVICE_KEY")):
        linha(False, "sem SUPABASE_URL e SUPABASE_SERVICE_KEY não se pode verificar", "Criar o projecto no Supabase e pôr as duas chaves nos segredos.")
        return
    url, chave = d("SUPABASE_URL").rstrip("/"), d("SUPABASE_SERVICE_KEY")
    cab = {"apikey": chave, "Authorization": f"Bearer {chave}"}
    try:
        r = requests.get(f"{url}/rest/v1/subscritores?select=id&limit=1", headers=cab, timeout=30)
        linha(r.ok, "tabela subscritores", "No Supabase, SQL Editor: colar docs/subscritores.sql (guias/ no repositório) e carregar em Run.")
        if r.ok:
            r = requests.get(f"{url}/rest/v1/subscritores?select=confirmacao,resposta_utc,ultima_mensagem_id&limit=1", headers=cab, timeout=30)
            linha(r.ok, "colunas da conversa (confirmacao, resposta_utc, ultima_mensagem_id)", "Correr outra vez docs/subscritores.sql inteiro (versão 3) no SQL Editor.")
            pessoas = requests.get(f"{url}/rest/v1/subscritores?select=estado,confirmacao,boas_vindas_utc&estado=eq.activa", headers=cab, timeout=30)
            if pessoas.ok:
                todas = pessoas.json()
                contas = {k: sum(1 for p in todas if I.confirmacao(p) == k) for k in ("sim", "pendente", "nao")}
                print(f"        inscritos activos: {len(todas)} (disseram SIM: {contas['sim']}, por responder: {contas['pendente']}, disseram NÃO: {contas['nao']})")
        r = requests.get(f"{url}/rest/v1/whatsapp_textos?select=id,actualizado_utc", headers=cab, timeout=30)
        linha(r.ok, "tabela whatsapp_textos", "Correr outra vez docs/subscritores.sql inteiro (versão 3) no SQL Editor.")
        if r.ok:
            linhas = r.json()
            linha(True if linhas else None, f"textos de hoje das respostas: {linhas[0]['actualizado_utc'] if linhas else 'ainda nenhuns'}",
                  "Escrevem-se todas as manhãs; para os escrever já: --publicar-textos.")
    except requests.RequestException as e:
        linha(False, f"Supabase não responde ({type(e).__name__})", "Ver se SUPABASE_URL está certo e se o projecto não está em pausa.")


# ----------------------------------------------------------------------------- 3. the number and the templates
def numero_e_modelos(criar: bool) -> None:
    print("\n3. Número do WhatsApp e modelos de mensagem (Meta)")
    if not (d("WHATSAPP_TOKEN") and d("WHATSAPP_PHONE_ID")):
        linha(False, "sem WHATSAPP_TOKEN e WHATSAPP_PHONE_ID não se pode verificar", "Criar a app da Meta com o produto WhatsApp e o token permanente.")
        return
    r = graph("GET", f"{d('WHATSAPP_PHONE_ID')}?fields=display_phone_number,verified_name,quality_rating,name_status,code_verification_status")
    linha(r.ok, f"número que envia: {r.json().get('display_phone_number', '?')} ({r.json().get('verified_name', '?')}, qualidade {r.json().get('quality_rating', '?')})"
          if r.ok else f"o número não responde: {erro_da_meta(r)}", "Ver o WHATSAPP_PHONE_ID (é o «Phone number ID», não o número) e o token.")
    if not d("WHATSAPP_WABA_ID"):
        linha(False, "sem WHATSAPP_WABA_ID não se vêem os modelos", "Pôr o «WhatsApp Business Account ID» em WHATSAPP_WABA_ID.")
        return
    r = graph("GET", f"{d('WHATSAPP_WABA_ID')}/message_templates", params={"fields": "name,language,status,rejected_reason", "limit": 250})
    if not r.ok:
        linha(False, f"não foi possível ler os modelos: {erro_da_meta(r)}", "O token precisa da permissão whatsapp_business_management.")
        return
    existentes = {(m["name"], m["language"]): m for m in r.json().get("data", [])}
    import modelos_whatsapp as M

    handle = None
    for tipo in M.TIPOS:
        for lingua in M.LINGUAS:
            chave = (A.MODELOS[tipo], A.CODIGO_META[lingua])
            m = existentes.get(chave)
            if m:
                estado = m.get("status", "?")
                linha(True if estado == "APPROVED" else None if estado in ("PENDING", "IN_APPEAL") else False,
                      f"{chave[0]} ({chave[1]}): {estado}" + (f" — {m.get('rejected_reason')}" if m.get("rejected_reason") not in (None, "NONE") else ""),
                      "A Meta costuma aprovar em minutos ou poucas horas." if estado == "PENDING" else
                      f"Modelo {chave[0]} ({chave[1]}) recusado: ver o motivo no WhatsApp Manager, corrigir o texto em plataforma/alertas_whatsapp.py e submeter de novo.")
                continue
            if not criar:
                linha(False, f"{chave[0]} ({chave[1]}): não submetido", "Submeter os modelos: python scripts/ligar_whatsapp.py --criar-modelos (ou Actions > Ligar o WhatsApp).")
                continue
            if tipo != "pergunta" and handle is None:
                handle = carregar_exemplo()
            if tipo != "pergunta" and not handle:
                linha(False, f"{chave[0]} ({chave[1]}): falta WHATSAPP_APP_ID para a imagem de exemplo", "Pôr WHATSAPP_APP_ID, ou submeter este modelo à mão (docs/modelos_whatsapp.md).")
                continue
            r = graph("POST", f"{d('WHATSAPP_WABA_ID')}/message_templates", json=M.definicao_api(tipo, lingua, handle or ""))
            linha(r.ok, f"{chave[0]} ({chave[1]}): submetido ({r.json().get('status', '?')})" if r.ok else f"{chave[0]} ({chave[1]}): recusado na submissão: {erro_da_meta(r)}",
                  "Ver o motivo acima; o texto está em plataforma/alertas_whatsapp.py.")


def carregar_exemplo() -> str:
    """The example picture for the templates with the card, through the Resumable Upload API (returns its handle)."""
    if not d("WHATSAPP_APP_ID"):
        return ""
    png = (ROOT / "plataforma" / "dados" / "modelos" / "exemplo_cartao_whatsapp.png").read_bytes()
    r = requests.post(f"{GRAPH}/{d('WHATSAPP_APP_ID')}/uploads", params={"file_name": "exemplo_cartao_whatsapp.png", "file_length": len(png), "file_type": "image/png",
                                                                        "access_token": d("WHATSAPP_TOKEN")}, timeout=60)
    if not r.ok:
        print(f"        a imagem de exemplo não foi aceite: {erro_da_meta(r)}")
        return ""
    r = requests.post(f"{GRAPH}/{r.json()['id']}", headers={"Authorization": f"OAuth {d('WHATSAPP_TOKEN')}", "file_offset": "0"}, data=png, timeout=120)
    return r.json().get("h", "") if r.ok else ""


# ----------------------------------------------------------------------------- 4. the answers: the webhook and the function
def respostas(subscrever: bool) -> None:
    print("\n4. Respostas (SIM / NÃO): o webhook e a função no Supabase")
    if d("WHATSAPP_WABA_ID") and d("WHATSAPP_TOKEN"):
        if subscrever:
            r = graph("POST", f"{d('WHATSAPP_WABA_ID')}/subscribed_apps")
            linha(r.ok, "a conta do WhatsApp avisa a app de cada mensagem (subscribed_apps)" if r.ok else f"subscrição recusada: {erro_da_meta(r)}")
        else:
            r = graph("GET", f"{d('WHATSAPP_WABA_ID')}/subscribed_apps")
            ligada = r.ok and bool(r.json().get("data"))
            linha(ligada, "a conta do WhatsApp avisa a app de cada mensagem (subscribed_apps)",
                  "Ligar: python scripts/ligar_whatsapp.py --subscrever (ou Actions > Ligar o WhatsApp).")
    endereco = d("ETE_WEBHOOK_URL") or (d("SUPABASE_URL").rstrip("/") + "/functions/v1/whatsapp" if d("SUPABASE_URL") else "")
    if not endereco:
        linha(False, "sem SUPABASE_URL não se sabe o endereço da função")
        return
    print(f"        endereço do webhook (Callback URL, na app da Meta > WhatsApp > Configuration): {endereco}")
    if not d("WHATSAPP_VERIFY_TOKEN"):
        linha(False, "sem WHATSAPP_VERIFY_TOKEN não se pode testar a função", "Inventar uma palavra longa, pô-la nos segredos e na app da Meta (Verify token).")
        return
    try:
        r = requests.get(endereco, params={"hub.mode": "subscribe", "hub.verify_token": d("WHATSAPP_VERIFY_TOKEN"), "hub.challenge": "ete-4815"}, timeout=30)
        linha(r.ok and r.text == "ete-4815", "a função responde à verificação da Meta" if r.ok and r.text == "ete-4815" else f"a função não respondeu bem (HTTP {r.status_code})",
              "Publicar a função: Actions > Função das respostas do WhatsApp > Run workflow (precisa de SUPABASE_ACCESS_TOKEN nos segredos)."
              if r.status_code == 404 else "Ver se WHATSAPP_VERIFY_TOKEN é igual nos segredos do GitHub e na função (o processo da função copia-o).")
    except requests.RequestException as e:
        linha(False, f"a função não responde ({type(e).__name__})", "Publicar a função: Actions > Função das respostas do WhatsApp > Run workflow.")


# ----------------------------------------------------------------------------- 5. today's texts
def publicar_textos() -> None:
    print("\n5. Textos de hoje das respostas")
    import leitor

    boletim = leitor.boletim()
    envio = A.remetente()
    try:
        resultado = A.publicar_conversa(envio, I.loja(), boletim, A.prevista_da_cor(), leitor.serie("lugares_por_ordem"))
    except Exception as e:
        linha(False, f"não foi possível escrever os textos ({type(e).__name__})", "Ver as tabelas no ponto 2.")
        return
    linha(resultado == "publicada", f"textos de hoje: {resultado}" + ("" if boletim.get("seguro_mostrar") else " (boletim antigo: dizem «previsão indisponível» até à manhã)"),
          "Pôr ETE_SUBSCRITORES=supabase e as chaves do Supabase.")


def main() -> int:
    p = argparse.ArgumentParser(description="Verifica e liga o WhatsApp do ETE.")
    p.add_argument("--criar-modelos", action="store_true")
    p.add_argument("--subscrever", action="store_true")
    p.add_argument("--publicar-textos", action="store_true")
    p.add_argument("--tudo", action="store_true")
    a = p.parse_args()
    print("Ligar o WhatsApp do ETE")
    definicoes()
    base_de_dados()
    numero_e_modelos(a.criar_modelos or a.tudo)
    respostas(a.subscrever or a.tudo)
    if a.publicar_textos or a.tudo:
        publicar_textos()
    print("\nStreamlit (não se pode verificar daqui): nos segredos da app (share.streamlit.io > Settings > Secrets) têm de estar")
    print("  ETE_SUBSCRITORES, SUPABASE_URL, SUPABASE_SERVICE_KEY, WHATSAPP_TOKEN e WHATSAPP_PHONE_ID (a pergunta sai no momento da inscrição),")
    print("  e, durante a fase de teste, WHATSAPP_NUMEROS_TESTE igual ao do GitHub.")
    if falta:
        print(f"\nFalta {len(falta)} coisa(s), por esta ordem:")
        for i, f in enumerate(dict.fromkeys(falta), 1):
            print(f"  {i}. {f}")
        return 1
    print("\nTUDO LIGADO. Último teste: inscreva o seu próprio número na plataforma e responda SIM no WhatsApp.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
