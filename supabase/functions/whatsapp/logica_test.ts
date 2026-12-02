// deno test supabase/functions/whatsapp/      (also runs on GitHub: .github/workflows/testes.yml)
import { classificar, confirmacao, decidir, escolherConversa, linguaDe, mensagensRecebidas, normalizar, pedidoGraph, semNumeros, textoPara, type Pessoa, type Recebida } from "./logica.ts";
import { TEXTOS_BASE } from "./textos_base.ts";

function igual(a: unknown, b: unknown, nome: string) {
  const ja = JSON.stringify(a), jb = JSON.stringify(b);
  if (ja !== jb) throw new Error(`${nome}: ${ja} != ${jb}`);
}
function verdade(ok: boolean, nome: string) {
  if (!ok) throw new Error(nome);
}

const C = TEXTOS_BASE;
const agora = "2026-12-02T10:00:00+00:00";
const msg = (texto: string, carga = "", id = "wamid.1"): Recebida => ({ de: "258841234567", id, tipo: carga ? "button" : "text", texto, carga });
const ana: Pessoa = { id: "a1", nome: "Ana  Cossa", lugar: "Machubo", lingua: "pt", profissao: "pescador", estado: "activa", confirmacao: "pendente", boas_vindas_utc: agora };

Deno.test("as palavras: sim, não, sair e o resto", () => {
  igual(normalizar("  Não!! "), "nao", "normalizar");
  for (const t of ["Sim", "sim, quero", "SIM", "s", "Yes", "oui", "Quero", "ok"]) igual(classificar({ texto: t, carga: "" }), "sim", t);
  for (const t of ["Não", "nao", "NÃO OBRIGADO", "No", "non", "n"]) igual(classificar({ texto: t, carga: "" }), "nao", t);
  for (const t of ["SAIR", "Stop", "parar", "cancelar", "Arrêter", "deixar de receber"]) igual(classificar({ texto: t, carga: "" }), "sair", t);
  for (const t of ["Olá", "Bom dia", "?", "", "simples"]) igual(classificar({ texto: t, carga: "" }), "outro", t);
  igual(classificar({ texto: "Yes", carga: "ETE_NAO" }), "nao", "o botão manda mais do que a palavra");
});

Deno.test("as mensagens dentro do webhook da Meta", () => {
  const corpo = {
    object: "whatsapp_business_account",
    entry: [{
      id: "1",
      changes: [
        { field: "messages", value: { statuses: [{ id: "x", status: "read" }] } },
        { field: "messages", value: { messages: [
          { from: "258841234567", id: "w1", type: "button", button: { text: "Sim", payload: "ETE_SIM" } },
          { from: "258841234567", id: "w2", type: "interactive", interactive: { type: "button_reply", button_reply: { id: "ETE_NAO", title: "Não" } } },
          { from: "258841234567", id: "w3", type: "text", text: { body: "olá" } },
          { from: "258841234567", id: "w4", type: "audio", audio: { id: "z" } },
        ] } },
      ],
    }],
  };
  const lista = mensagensRecebidas(corpo);
  igual(lista.map((m) => [m.id, m.carga, m.texto]), [["w1", "ETE_SIM", "Sim"], ["w2", "ETE_NAO", "Não"], ["w3", "", "olá"], ["w4", "", ""]], "lidas");
  igual(mensagensRecebidas({}), [], "corpo vazio");
  igual(mensagensRecebidas(null), [], "nulo");
});

Deno.test("a regra da confirmação é a mesma da plataforma", () => {
  igual(confirmacao({ id: "1", confirmacao: "sim" }), "sim", "sim");
  igual(confirmacao({ id: "1", confirmacao: "", boas_vindas_utc: agora }), "sim", "antes de 2/12/2026, com boas-vindas");
  igual(confirmacao({ id: "1", confirmacao: "", boas_vindas_utc: "" }), "pendente", "antes de 2/12/2026, sem boas-vindas");
  igual(linguaDe(null, "Hello"), "en", "desconhecido em inglês");
  igual(linguaDe(null, "Bonjour"), "fr", "desconhecido em francês");
  igual(linguaDe({ id: "1", lingua: "xx" }), "pt", "língua estranha");
});

Deno.test("SIM: muda para sim e responde com a situação", () => {
  const d = decidir(ana, msg("Sim", "ETE_SIM"), C, agora);
  igual(d.alteracoes, { ultima_mensagem_id: "wamid.1", confirmacao: "sim", resposta_utc: agora }, "alterações");
  verdade(d.saidas.length === 1 && d.saidas[0].tipo === "texto", "sem cartão nos textos de base: só texto");
  const texto = (d.saidas[0] as { texto: string }).texto;
  verdade(texto.startsWith("Obrigado, Ana Cossa!") && texto.includes("para Machubo") && texto.includes("barco") && texto.includes("lugar=Machubo&lang=pt"), texto);
  verdade(!/\{[a-z_]+\}/.test(texto), "não ficou nenhuma {variável}");
});

Deno.test("NÃO: agradece e não muda mais nada", () => {
  const d = decidir(ana, msg("não"), C, agora);
  igual(d.alteracoes?.confirmacao, "nao", "nao");
  verdade((d.saidas[0] as { texto: string }).texto.startsWith("Obrigado pela resposta, Ana Cossa."), "agradece");
});

Deno.test("depois de NÃO, qualquer palavra traz a pergunta outra vez, com os botões", () => {
  const d = decidir({ ...ana, confirmacao: "nao" }, msg("Bom dia", "", "wamid.2"), C, agora);
  igual(d.alteracoes, { ultima_mensagem_id: "wamid.2" }, "só a última mensagem");
  const s = d.saidas[0];
  verdade(s.tipo === "botoes", "botões");
  if (s.tipo === "botoes") igual(s.botoes, [{ id: "ETE_SIM", titulo: "Sim" }, { id: "ETE_NAO", titulo: "Não" }], "botões Sim e Não");
});

Deno.test("quem já disse SIM e escreve: a situação de hoje; SAIR: deixa de receber", () => {
  const confirmada = { ...ana, confirmacao: "sim", lingua: "en" };
  const hoje = decidir(confirmada, msg("hello"), C, agora);
  igual(hoje.alteracoes, { ultima_mensagem_id: "wamid.1" }, "nada muda");
  verdade((hoje.saidas[0] as { texto: string }).texto.startsWith("Hello, Ana Cossa! Today's situation for Machubo"), "hoje em inglês");
  const sair = decidir(confirmada, msg("STOP"), C, agora);
  igual(sair.alteracoes?.confirmacao, "nao", "sair");
  verdade((sair.saidas[0] as { texto: string }).texto.startsWith("Done, Ana Cossa"), "sair em inglês");
  const naoDepoisDeSim = decidir(confirmada, msg("No"), C, agora);
  verdade((naoDepoisDeSim.saidas[0] as { texto: string }).texto.startsWith("Done, Ana Cossa"), "NÃO de quem já recebia = sair");
});

Deno.test("a mesma mensagem duas vezes não tem resposta duas vezes", () => {
  const d = decidir({ ...ana, ultima_mensagem_id: "wamid.1" }, msg("Sim", "ETE_SIM"), C, agora);
  igual([d.resposta, d.saidas.length, d.alteracoes], ["repetida", 0, null], "repetida");
});

Deno.test("quem não está inscrito: como se inscrever, na língua em que escreveu", () => {
  const d = decidir(null, msg("Bonjour"), C, agora);
  igual(d.alteracoes, null, "nada a mudar");
  verdade((d.saidas[0] as { texto: string }).texto.includes("?p=alertas&lang=fr"), "ligação para a inscrição em francês");
});

Deno.test("com o cartão do dia: imagem com o texto por baixo", () => {
  const com = structuredClone(C);
  com.linguas.pt.imagem_id = "IMG-1";
  const d = decidir(ana, msg("Sim", "ETE_SIM"), com, agora);
  verdade(d.saidas.length === 1 && d.saidas[0].tipo === "imagem", "imagem");
  const pedido = pedidoGraph("258841234567", d.saidas[0]) as { type: string; image: { id: string; caption: string } };
  verdade(pedido.type === "image" && pedido.image.id === "IMG-1" && pedido.image.caption.startsWith("Obrigado"), "pedido da imagem");
});

Deno.test("os pedidos à API do WhatsApp", () => {
  const texto = pedidoGraph("258841234567", { tipo: "texto", texto: "Olá" });
  igual(texto, { messaging_product: "whatsapp", recipient_type: "individual", to: "258841234567", type: "text", text: { body: "Olá", preview_url: true } }, "texto");
  const botoes = pedidoGraph("2588", { tipo: "botoes", texto: "Quer?", rodape: "ETE", botoes: [{ id: "ETE_SIM", titulo: "Sim" }] }) as Record<string, any>;
  igual(botoes.interactive.action.buttons, [{ type: "reply", reply: { id: "ETE_SIM", title: "Sim" } }], "botões");
});

Deno.test("textos de hoje estragados: usa os de base", () => {
  igual(escolherConversa({ versao: 2 }, C), C, "versão desconhecida");
  igual(escolherConversa(null, C), C, "nada");
  verdade(escolherConversa(structuredClone(C), C).versao === 1, "bons");
  igual(semNumeros("erro para 258841234567"), "erro para …", "sem números no registo");
  verdade(textoPara("desconhecido", null, C, "pt").includes("https://"), "com o endereço da plataforma");
});
