// The rules of the ETE WhatsApp conversation, with no network: what a reply means, what changes in the
// person's row of `subscritores` and what to answer. index.ts does the network part.
//
// The words of the answers come from the table whatsapp_textos, written every morning by
// plataforma/alertas_whatsapp.py (conversa_de_hoje), with today's situation already in them.
// textos_base.ts holds the same texts without the situation, for the days before the first morning run.
// texto_conversa() in alertas_whatsapp.py follows exactly the same rules (the tests compare both).

export type Lingua = "pt" | "en" | "fr";
export const LINGUAS: Lingua[] = ["pt", "en", "fr"];

export interface TextosLingua {
  sim: string;
  nao: string;
  sair: string;
  pergunta: string;
  hoje: string;
  desconhecido: string;
  botoes: string[];
  respostas: string[];
  rodape: string;
  sem_nome: string;
  sem_perfil: string;
  imagem_id: string;
}

export interface Conversa {
  versao: number;
  emitido_utc: string;
  app_url: string;
  linguas: Record<Lingua, TextosLingua>;
  lugares: Record<string, { sufixo: string } & Partial<Record<Lingua, string>>>;
  dicas: Record<string, Record<Lingua, string>>;
}

export interface Pessoa {
  id: string;
  nome?: string;
  lugar?: string;
  lingua?: string;
  faixa_etaria?: string;
  profissao?: string;
  estado?: string;
  confirmacao?: string;
  boas_vindas_utc?: string;
  ultima_mensagem_id?: string;
}

/** One message a person sent us. */
export interface Recebida {
  de: string;
  id: string;
  tipo: string;
  texto: string;
  carga: string;
}

export type Resposta = "sim" | "nao" | "sair" | "outro";

export type Saida =
  | { tipo: "texto"; texto: string }
  | { tipo: "imagem"; imagem_id: string; legenda: string }
  | { tipo: "botoes"; texto: string; rodape: string; botoes: { id: string; titulo: string }[] };

export interface Decisao {
  resposta: Resposta | "repetida" | "desconhecido";
  alteracoes: Record<string, string> | null;
  saidas: Saida[];
}

const SIM = new Set(["sim", "s", "yes", "y", "oui", "quero", "claro", "ok", "okay", "aceito", "aceitar", "1"]);
const NAO = new Set(["nao", "n", "no", "non", "2"]);
const SAIR = new Set(["sair", "parar", "pare", "stop", "cancelar", "remover", "arreter", "unsubscribe"]);
const INGLES = new Set(["yes", "no", "hello", "hi", "hey", "stop", "good", "please", "thanks"]);
const FRANCES = new Set(["oui", "non", "bonjour", "salut", "merci", "bonsoir"]);
export const LIMITE_LEGENDA = 1024;          // WhatsApp: the text under a picture

/** The messages inside a webhook from Meta (delivery receipts and other changes are left out). */
export function mensagensRecebidas(corpo: unknown): Recebida[] {
  const lista: Recebida[] = [];
  const entradas = (corpo as { entry?: unknown[] })?.entry;
  if (!Array.isArray(entradas)) return lista;
  for (const entrada of entradas) {
    const mudancas = (entrada as { changes?: unknown[] })?.changes;
    if (!Array.isArray(mudancas)) continue;
    for (const mudanca of mudancas) {
      const m = mudanca as { field?: string; value?: { messages?: unknown[] } };
      if (m?.field !== "messages" || !Array.isArray(m.value?.messages)) continue;
      for (const bruta of m.value!.messages!) {
        const msg = bruta as Record<string, any>;
        if (typeof msg?.from !== "string" || typeof msg?.id !== "string") continue;
        let texto = "";
        let carga = "";
        if (msg.type === "text") texto = String(msg.text?.body ?? "");
        else if (msg.type === "button") {
          texto = String(msg.button?.text ?? "");
          carga = String(msg.button?.payload ?? "");
        } else if (msg.type === "interactive") {
          const escolha = msg.interactive?.button_reply ?? msg.interactive?.list_reply ?? {};
          texto = String(escolha.title ?? "");
          carga = String(escolha.id ?? "");
        }
        lista.push({ de: msg.from.replace(/\D/g, ""), id: msg.id, tipo: String(msg.type ?? ""), texto, carga });
      }
    }
  }
  return lista;
}

/** Lower case, no accents, no punctuation: «Não!» -> «nao». */
export function normalizar(texto: string): string {
  return texto.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
}

export function classificar(m: Pick<Recebida, "texto" | "carga">): Resposta {
  if (m.carga === "ETE_SIM") return "sim";
  if (m.carga === "ETE_NAO") return "nao";
  const t = normalizar(m.texto);
  if (!t) return "outro";
  const primeira = t.split(" ")[0];
  if (SAIR.has(primeira) || t === "deixar de receber" || t === "ne plus recevoir") return "sair";
  if (SIM.has(primeira)) return "sim";
  if (NAO.has(primeira)) return "nao";
  return "outro";
}

/** The same rule as inscricoes.confirmacao(): before 2/12/2026 there was no question. */
export function confirmacao(p: Pessoa): "sim" | "nao" | "pendente" {
  const v = p.confirmacao ?? "";
  if (v === "sim" || v === "nao" || v === "pendente") return v;
  return p.boas_vindas_utc ? "sim" : "pendente";
}

export function linguaDe(p: Pessoa | null, texto = ""): Lingua {
  if (p && LINGUAS.includes(p.lingua as Lingua)) return p.lingua as Lingua;
  if (p) return "pt";
  const primeira = normalizar(texto).split(" ")[0] ?? "";
  if (INGLES.has(primeira)) return "en";
  if (FRANCES.has(primeira)) return "fr";
  return "pt";
}

/** One answer for one person: the gaps {nome}, {lugar}, {pessoal}, {link} and {inscricao} filled in. */
export function textoPara(tipo: keyof Omit<TextosLingua, "botoes" | "respostas" | "rodape" | "sem_nome" | "sem_perfil" | "imagem_id">,
  pessoa: Pessoa | null, conversa: Conversa, lingua: Lingua): string {
  const textos = conversa.linguas[lingua];
  const lugar = String(pessoa?.lugar ?? "");
  const sitio = conversa.lugares[lugar] ?? { sufixo: "" };
  const partes: string[] = sitio[lingua] ? [sitio[lingua]!] : [];
  for (const chave of [pessoa?.faixa_etaria ?? "", pessoa?.profissao ?? ""]) {
    if (chave && conversa.dicas[chave]) {
      partes.push(conversa.dicas[chave][lingua]);
      break;
    }
  }
  const nome = String(pessoa?.nome ?? "").split(/\s+/).filter(Boolean).join(" ").slice(0, 60);
  const valores: Record<string, string> = {
    nome: nome || textos.sem_nome,
    lugar: lugar || "Marracuene",
    pessoal: partes.join(" ") || textos.sem_perfil,
    link: `${conversa.app_url}/?${sitio.sufixo ?? ""}lang=${lingua}`,
    inscricao: `${conversa.app_url}/?p=alertas&lang=${lingua}`,
  };
  let texto = textos[tipo];
  for (const [chave, valor] of Object.entries(valores)) texto = texto.replaceAll(`{${chave}}`, valor);
  return texto;
}

/** Today's situation (after SIM, or when someone who said SIM writes again): the card with the text under it. */
function situacao(tipo: "sim" | "hoje", pessoa: Pessoa, conversa: Conversa, lingua: Lingua): Saida[] {
  const texto = textoPara(tipo, pessoa, conversa, lingua);
  const imagem = conversa.linguas[lingua].imagem_id;
  if (!imagem) return [{ tipo: "texto", texto }];
  if (texto.length <= LIMITE_LEGENDA) return [{ tipo: "imagem", imagem_id: imagem, legenda: texto }];
  return [{ tipo: "imagem", imagem_id: imagem, legenda: "" }, { tipo: "texto", texto }];
}

function pergunta(pessoa: Pessoa, conversa: Conversa, lingua: Lingua): Saida {
  const t = conversa.linguas[lingua];
  return {
    tipo: "botoes",
    texto: textoPara("pergunta", pessoa, conversa, lingua),
    rodape: t.rodape,
    botoes: t.respostas.map((id, i) => ({ id, titulo: t.botoes[i] })),
  };
}

/**
 * What to do with one message.
 *  - someone not on the list (or who left on the platform): how to sign up;
 *  - SIM: from now on they receive (answer: thank you and the next 10 days, with the card);
 *  - NÃO: thank you, and nothing more until they write again or sign up again on the platform;
 *  - SAIR / STOP: they stop receiving;
 *  - anything else: today's situation to whoever said SIM, the question again to whoever has not.
 */
export function decidir(pessoa: Pessoa | null, m: Recebida, conversa: Conversa, agora: string): Decisao {
  if (!pessoa) {
    const lingua = linguaDe(null, m.texto);
    return { resposta: "desconhecido", alteracoes: null, saidas: [{ tipo: "texto", texto: textoPara("desconhecido", null, conversa, lingua) }] };
  }
  if (pessoa.ultima_mensagem_id && pessoa.ultima_mensagem_id === m.id) {
    return { resposta: "repetida", alteracoes: null, saidas: [] };          // Meta sometimes delivers the same message twice
  }
  const lingua = linguaDe(pessoa);
  const resposta = classificar(m);
  const estado = confirmacao(pessoa);
  const alteracoes: Record<string, string> = { ultima_mensagem_id: m.id };
  let saidas: Saida[];
  if (resposta === "sim") {
    if (estado !== "sim") Object.assign(alteracoes, { confirmacao: "sim", resposta_utc: agora });
    saidas = situacao(estado === "sim" ? "hoje" : "sim", pessoa, conversa, lingua);
  } else if (resposta === "nao" || resposta === "sair") {
    Object.assign(alteracoes, { confirmacao: "nao", resposta_utc: agora });
    saidas = [{ tipo: "texto", texto: textoPara(resposta === "sair" || estado === "sim" ? "sair" : "nao", pessoa, conversa, lingua) }];
  } else {
    saidas = estado === "sim" ? situacao("hoje", pessoa, conversa, lingua) : [pergunta(pessoa, conversa, lingua)];
  }
  return { resposta, alteracoes, saidas };
}

/** The request to the WhatsApp Cloud API for one answer. */
export function pedidoGraph(para: string, s: Saida): Record<string, unknown> {
  const base = { messaging_product: "whatsapp", recipient_type: "individual", to: para };
  if (s.tipo === "texto") return { ...base, type: "text", text: { body: s.texto, preview_url: true } };
  if (s.tipo === "imagem") return { ...base, type: "image", image: s.legenda ? { id: s.imagem_id, caption: s.legenda } : { id: s.imagem_id } };
  return {
    ...base,
    type: "interactive",
    interactive: {
      type: "button",
      body: { text: s.texto },
      footer: { text: s.rodape },
      action: { buttons: s.botoes.map((b) => ({ type: "reply", reply: { id: b.id, title: b.titulo.slice(0, 20) } })) },
    },
  };
}

/** Today's texts when they are there and look right; otherwise the base texts. */
export function escolherConversa(daBase: unknown, base: Conversa): Conversa {
  const c = daBase as Conversa | null;
  if (c && c.versao === 1 && c.linguas && LINGUAS.every((l) => typeof c.linguas[l]?.sim === "string") && c.lugares && c.dicas) return c;
  return base;
}

/** Long runs of digits (phone numbers) out of anything that goes to the log. */
export function semNumeros(texto: string): string {
  return texto.replace(/\d{7,}/g, "…");
}
