-- Visitas à plataforma (registo anónimo de quem entra e por onde navega): tabela `visitas` no Supabase.
-- Como usar: no painel do Supabase, abrir "SQL Editor", colar este texto e carregar em "Run". Só uma vez,
-- no mesmo projecto das tabelas `subscritores` e `contas`. As colunas são as de plataforma/visitas.py.
-- Ver os números: abrir a plataforma com ?p=painel e escrever a palavra-passe ETE_PAINEL_SENHA.

create table if not exists public.visitas (
  id         text primary key,                   -- identificador da linha (aleatório)
  quando_utc text not null default '',           -- data e hora, em UTC
  visitante  text not null default '',           -- número aleatório guardado no aparelho (cookie, 1 ano); nunca um nome
  sessao     text not null default '',           -- número aleatório de cada visita (abrir a plataforma num separador)
  evento     text not null default '',           -- entrada (primeira página da visita) ou pagina
  pagina     text not null default '',           -- inicio, agua, cheias, alertas, sobre, zona, conta
  detalhe    text not null default '',           -- o lugar, na página de um lugar
  lingua     text not null default 'pt',         -- pt, en ou fr
  aparelho   text not null default '',           -- telemóvel, tablet, computador ou robô
  origem     text not null default ''            -- de onde veio a ligação, quando ela o diz (?origem=whatsapp)
);
create index if not exists visitas_quando on public.visitas (quando_utc);
create index if not exists visitas_visitante on public.visitas (visitante);
create index if not exists visitas_sessao on public.visitas (sessao);

-- Segurança, como nas outras tabelas: Row Level Security ligado e nenhuma regra de acesso.
-- Só a chave de serviço (service_role), guardada nos segredos do Streamlit, lê e escreve.
alter table public.visitas enable row level security;

-- Espaço: cada página vista ocupa cerca de 250 bytes; 1000 páginas por dia são cerca de 90 MB por ano
-- (um pouco mais com os índices; o plano gratuito do Supabase tem 500 MB). Para apagar as visitas com mais de um ano:
--   delete from public.visitas where quando_utc < to_char(now() - interval '1 year', 'YYYY-MM-DD');
