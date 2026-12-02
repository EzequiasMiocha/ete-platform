-- Base de dados dos alertas no WhatsApp: tabelas `subscritores` e `whatsapp_textos` no Supabase.
-- Como usar: no painel do Supabase, abrir "SQL Editor", colar este texto todo e carregar em "Run".
-- Pode correr-se mais de uma vez: não apaga nada e só acrescenta o que faltar.
-- As colunas são as mesmas da base local (plataforma/inscricoes.py).

create table if not exists public.subscritores (
  id               text primary key,                 -- identificador da inscrição
  criado_utc       text not null default '',         -- quando a pessoa se inscreveu
  nome             text not null default '',         -- nome (opcional)
  telefone         text not null default '',         -- número de WhatsApp, formato internacional sem "+" (258841234567)
  lugar            text not null default '',         -- bairro ou lugar escolhido
  lingua           text not null default 'pt',       -- pt, en ou fr
  sexo             text not null default '',         -- mulher, homem ou vazio (prefere não dizer)
  faixa_etaria     text not null default '',         -- menos_18, 18_29, 30_44, 45_59, 60_mais ou vazio
  profissao        text not null default '',         -- agricultor, pescador, comerciante, ... ou vazio
  consentimento    text not null default '',         -- quando marcou "Aceito"
  estado           text not null default 'activa',   -- activa ou removido
  boas_vindas_utc  text not null default '',         -- quando recebeu as boas-vindas
  removido_utc     text not null default '',         -- quando pediu para sair
  ultimo_envio_utc text not null default '',         -- quando recebeu o último alerta
  envios           text not null default '0',        -- quantos alertas recebeu
  confirmacao      text not null default '',         -- resposta à pergunta das boas-vindas: pendente, sim ou nao
  resposta_utc     text not null default '',         -- quando respondeu
  ultima_mensagem_id text not null default ''        -- a última mensagem da pessoa já tratada pela função
);

create index if not exists subscritores_telefone on public.subscritores (telefone);

-- Segurança: com Row Level Security ligado e sem nenhuma regra de acesso, ninguém lê nem escreve
-- pela internet com a chave pública. Só a chave de serviço (service_role), guardada nos segredos do
-- Streamlit e do GitHub, tem acesso. Nunca pôr a chave de serviço no código nem no repositório.
alter table public.subscritores enable row level security;

-- Versão 2 (2026-10-14): sexo, faixa etária, profissão e o registo dos envios por pessoa.
-- Numa tabela criada antes desta data, correr também estas linhas (não estragam nada se já existirem).
alter table public.subscritores add column if not exists sexo             text not null default '';  -- mulher, homem ou vazio
alter table public.subscritores add column if not exists faixa_etaria     text not null default '';  -- menos_18, 18_29, 30_44, 45_59, 60_mais
alter table public.subscritores add column if not exists profissao        text not null default '';  -- agricultor, pescador, ...
alter table public.subscritores add column if not exists ultimo_envio_utc text not null default '';  -- último alerta recebido
alter table public.subscritores add column if not exists envios           text not null default '0'; -- quantos alertas recebeu

-- Versão 3 (2026-12-02): a conversa no WhatsApp. Quem se inscreve recebe «Bem-vindo(a) ao ETE» e a pergunta
-- «Quer receber as notificações para os próximos dias?»; a resposta (SIM ou NÃO) fica em `confirmacao`.
-- Numa tabela criada antes desta data, estas linhas acrescentam as colunas (não estragam nada se já existirem).
alter table public.subscritores add column if not exists confirmacao        text not null default '';  -- pendente, sim ou nao
alter table public.subscritores add column if not exists resposta_utc       text not null default '';  -- quando respondeu
alter table public.subscritores add column if not exists ultima_mensagem_id text not null default '';  -- a última mensagem tratada

-- Os textos das respostas, com a situação de hoje (escritos todas as manhãs pelo envio diário; sem dados pessoais).
-- A função supabase/functions/whatsapp lê a linha «hoje» para responder a quem escreve.
create table if not exists public.whatsapp_textos (
  id              text primary key,                  -- «hoje»
  actualizado_utc text not null default '',          -- quando foi escrita
  dados           jsonb not null default '{}'::jsonb -- os textos nas três línguas, os lugares e os conselhos
);
alter table public.whatsapp_textos enable row level security;
