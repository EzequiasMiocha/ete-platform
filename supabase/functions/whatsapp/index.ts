// ETE: the answers to the WhatsApp conversation (Supabase Edge Function «whatsapp»).
//
// Meta calls this address (the «webhook») every time someone writes to the ETE number or taps a button:
//   GET  once, when the webhook is set up: we answer the challenge if the verify token is right;
//   POST for each message: we check Meta's signature, read the person's row in `subscritores`, change
//        `confirmacao` (sim / nao) and answer within the 24 hours WhatsApp allows for free replies.
// The rules are in logica.ts; the words in the table whatsapp_textos (or textos_base.ts).
//
// Settings (supabase secrets set ...; SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are given by Supabase):
//   WHATSAPP_TOKEN, WHATSAPP_PHONE_ID   the same as for the morning alerts
//   WHATSAPP_VERIFY_TOKEN               any long word, written the same in the Meta app (Webhooks)
//   META_APP_SECRET                     the app secret (Meta app > Settings > Basic): proves a call is from Meta
// Published by .github/workflows/whatsapp_funcao.yml, with --no-verify-jwt (Meta does not send a Supabase key).
// Phone numbers never go to the log.

import { decidir, escolherConversa, mensagensRecebidas, pedidoGraph, semNumeros, type Pessoa, type Recebida } from "./logica.ts";
import { TEXTOS_BASE } from "./textos_base.ts";

const definicao = (nome: string, defeito = "") => Deno.env.get(nome) ?? defeito;

function iguais(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let diferenca = 0;
  for (let i = 0; i < a.length; i++) diferenca |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diferenca === 0;
}

/** X-Hub-Signature-256: the HMAC-SHA256 of the raw body with the app secret. */
export async function assinaturaValida(corpo: ArrayBuffer, cabecalho: string | null, segredo: string): Promise<boolean> {
  if (!segredo || !cabecalho || !cabecalho.startsWith("sha256=")) return false;
  const chave = await crypto.subtle.importKey("raw", new TextEncoder().encode(segredo), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const assinatura = new Uint8Array(await crypto.subtle.sign("HMAC", chave, corpo));
  const hex = Array.from(assinatura, (b) => b.toString(16).padStart(2, "0")).join("");
  return iguais(hex, cabecalho.slice(7).toLowerCase());
}

class Base {
  constructor(private url: string, private chave: string) {}

  private cabecalhos(extra: Record<string, string> = {}) {
    return { apikey: this.chave, Authorization: `Bearer ${this.chave}`, "Content-Type": "application/json", ...extra };
  }

  async pessoa(numero: string): Promise<Pessoa | null> {
    const filtro = `telefone=eq.${encodeURIComponent(numero)}&estado=eq.activa&select=*&order=criado_utc.desc&limit=1`;
    const r = await fetch(`${this.url}/rest/v1/subscritores?${filtro}`, { headers: this.cabecalhos() });
    if (!r.ok) throw new Error(`subscritores: HTTP ${r.status}`);
    const linhas = await r.json() as Pessoa[];
    return linhas[0] ?? null;
  }

  async actualizar(id: string, alteracoes: Record<string, string>): Promise<void> {
    const r = await fetch(`${this.url}/rest/v1/subscritores?id=eq.${encodeURIComponent(id)}`, {
      method: "PATCH",
      headers: this.cabecalhos({ Prefer: "return=minimal" }),
      body: JSON.stringify(alteracoes),
    });
    if (!r.ok) {
      const texto = await r.text();
      throw new Error(texto.includes("PGRST204")
        ? "a tabela subscritores não tem as colunas novas: correr docs/subscritores.sql (versão 3) no Supabase"
        : `actualizar: HTTP ${r.status}`);
    }
  }

  async conversa(): Promise<unknown> {
    const r = await fetch(`${this.url}/rest/v1/whatsapp_textos?id=eq.hoje&select=dados`, { headers: this.cabecalhos() });
    if (!r.ok) return null;
    const linhas = await r.json() as { dados: unknown }[];
    return linhas[0]?.dados ?? null;
  }
}

async function enviar(corpo: Record<string, unknown>): Promise<boolean> {
  const graph = definicao("WHATSAPP_GRAPH_URL", "https://graph.facebook.com/v21.0").replace(/\/$/, "");
  const r = await fetch(`${graph}/${definicao("WHATSAPP_PHONE_ID")}/messages`, {
    method: "POST",
    headers: { Authorization: `Bearer ${definicao("WHATSAPP_TOKEN")}`, "Content-Type": "application/json" },
    body: JSON.stringify(corpo),
  });
  if (!r.ok) console.error(`whatsapp: o envio falhou (HTTP ${r.status}): ${semNumeros((await r.text()).slice(0, 300))}`);
  return r.ok;
}

async function tratarUma(base: Base, m: Recebida, conversa: ReturnType<typeof escolherConversa>): Promise<string> {
  const pessoa = await base.pessoa(m.de);
  const decisao = decidir(pessoa, m, conversa, new Date().toISOString().slice(0, 19) + "+00:00");
  if (decisao.resposta === "repetida") return decisao.resposta;
  await enviar({ messaging_product: "whatsapp", status: "read", message_id: m.id });     // the two blue ticks
  if (pessoa && decisao.alteracoes) await base.actualizar(pessoa.id, decisao.alteracoes);
  for (const saida of decisao.saidas) await enviar(pedidoGraph(m.de, saida));
  return decisao.resposta;
}

export async function tratar(req: Request): Promise<Response> {
  const url = new URL(req.url);
  if (req.method === "GET") {
    const verificar = definicao("WHATSAPP_VERIFY_TOKEN");
    if (url.searchParams.get("hub.mode") === "subscribe" && verificar && url.searchParams.get("hub.verify_token") === verificar) {
      return new Response(url.searchParams.get("hub.challenge") ?? "", { status: 200 });
    }
    return new Response(url.searchParams.has("hub.mode") ? "token errado" : "ETE: respostas do WhatsApp", { status: url.searchParams.has("hub.mode") ? 403 : 200 });
  }
  if (req.method !== "POST") return new Response("método não aceite", { status: 405 });
  const bruto = await req.arrayBuffer();
  if (!(await assinaturaValida(bruto, req.headers.get("x-hub-signature-256"), definicao("META_APP_SECRET")))) {
    return new Response("assinatura inválida", { status: 401 });
  }
  let corpo: unknown;
  try {
    corpo = JSON.parse(new TextDecoder().decode(bruto));
  } catch {
    return new Response("ok", { status: 200 });
  }
  const recebidas = mensagensRecebidas(corpo);
  if (!recebidas.length) return new Response("ok", { status: 200 });                  // delivery receipts and the like
  const base = new Base(definicao("SUPABASE_URL").replace(/\/$/, ""), definicao("ETE_SUPABASE_CHAVE") || definicao("SUPABASE_SERVICE_ROLE_KEY"));
  const conversa = escolherConversa(await base.conversa().catch(() => null), TEXTOS_BASE);
  const resultados: string[] = [];
  for (const m of recebidas) {
    try {
      resultados.push(await tratarUma(base, m, conversa));
    } catch (erro) {
      resultados.push("erro");
      console.error(`whatsapp: ${semNumeros(String((erro as Error)?.message ?? erro))}`);
    }
  }
  console.log(`whatsapp: ${resultados.join(", ")}`);
  // always 200 after a valid signature: otherwise Meta repeats the same message for days
  return new Response("ok", { status: 200 });
}

const porta = Deno.env.get("ETE_PORTA_LOCAL");                 // only in the tests (scripts/testar_webhook_whatsapp.py)
if (porta) Deno.serve({ port: Number(porta), hostname: "127.0.0.1", onListen: () => console.log("pronto") }, tratar);
else Deno.serve(tratar);
