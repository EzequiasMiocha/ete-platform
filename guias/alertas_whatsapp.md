# Alertas de cheia no WhatsApp

Quem visita a plataforma pode deixar o número de WhatsApp e o lugar onde vive. Logo a seguir recebe
no WhatsApp **«Bem-vindo(a) ao ETE»** e a pergunta **«Quer receber as notificações para os próximos
dias?»**, com os botões Sim e Não. Quem responde **SIM** recebe logo a situação dos próximos 10 dias e,
a partir daí, uma mensagem curta sempre que o alerta de cheia for **laranja ou vermelho** (o nível,
pelo menos dois lugares que podem alagar, o dela primeiro se estiver em risco, o que fazer e a ligação
para a plataforma) e outra quando o perigo passa. Quem responde **NÃO** recebe um agradecimento e mais
nada, até voltar a escrever para o número do ETE ou a inscrever-se na plataforma.

## A conversa (desde 2/12/2026)

| A pessoa | O que acontece | Quem responde |
|---|---|---|
| inscreve-se na plataforma | «Bem-vindo(a) ao ETE» e a pergunta, com os botões Sim e Não (modelo `ete_boas_vindas_pergunta`) | a plataforma, no momento (ou o envio da manhã, se a API não estava ligada) |
| carrega em **Sim** ou escreve SIM (também *sim, quero*, *ok*, YES, OUI) | fica `confirmacao = sim`; recebe «Obrigado…», o cartão do dia e os próximos 10 dias, o que a cheia de 2026 fez ao seu lugar e o conselho do seu perfil | a função `supabase/functions/whatsapp` |
| carrega em **Não** ou escreve NÃO (NO, NON) | fica `confirmacao = nao`; recebe «Obrigado pela resposta… Quando quiser, escreva SIM ou volte a inscrever-se» | a função |
| escreve **SAIR** (STOP, PARAR, CANCELAR) | deixa de receber (`confirmacao = nao`) e recebe a confirmação | a função |
| escreve outra coisa (*olá*, *bom dia*…) | quem disse SIM recebe a situação de hoje; quem não disse recebe a pergunta outra vez, com os botões | a função |
| volta a inscrever-se na plataforma depois de NÃO | a pergunta outra vez | a plataforma |
| não está inscrito e escreve | como se inscrever, com a ligação | a função |

Só quem disse SIM recebe alertas. As respostas da função não são modelos: o WhatsApp deixa responder
livremente durante 24 horas depois de a pessoa escrever (e essas respostas não se pagam). Os textos
estão em `plataforma/alertas_whatsapp.py` (`TEXTOS_CONVERSA`); todas as manhãs o envio diário escreve-os
com a situação de hoje na tabela `whatsapp_textos` do Supabase, de onde a função os lê. Inscrições
feitas antes de 2/12/2026 que já tinham recebido as boas-vindas contam como SIM.

O Streamlit não consegue receber mensagens, por isso as respostas vão para uma função pequena no
Supabase (a mesma base de dados das inscrições). A Meta chama-a de cada vez que alguém escreve; ela
confirma a assinatura da Meta, muda a linha da pessoa e responde. Os números nunca vão para o registo.

## Como funciona, passo a passo

1. **Inscrição** (na plataforma): janela de convite na primeira visita, página **Alertas** e botão
   "Receber alertas no WhatsApp" na barra do topo. Pede o número, onde vive, a língua (PT, EN, FR),
   o nome completo (obrigatório: as mensagens tratam a pessoa pelo nome) e um "Aceito" obrigatório.
   Quem tem conta na plataforma (plataforma/contas.py) encontra o formulário já preenchido. Quem quer sair escreve o número na mesma página.
2. **Todas as manhãs**, depois do boletim, o pipeline diário corre `scripts/send_whatsapp_alerts.py`:
   - só com um boletim válido (nunca com dados antigos);
   - alerta laranja ou vermelho: mensagem de alerta a todos os que responderam SIM;
   - se o nível subir, nova mensagem logo; se o alerta durar, um lembrete de 2 em 2 dias;
   - quando o nível desce abaixo de laranja: mensagem de fim de alerta;
   - quem se inscreveu e ainda não recebeu a pergunta das boas-vindas recebe-a (com a API ligada também no
     Streamlit Cloud, a pergunta sai logo no momento da inscrição);
   - os alertas só vão para quem respondeu SIM;
   - os textos das respostas, com a situação de hoje, são escritos na tabela `whatsapp_textos`.
3. O registo do que foi enviado fica em `plataforma/dados/boletim/avisos_whatsapp.json`: datas,
   níveis e quantidades, **nunca números de telefone**.

As regras (que níveis avisam, de quantos em quantos dias o lembrete) estão em `config/config.yaml`,
na secção `whatsapp`.

## Conselho próprio para cada tipo de pessoa

Sexo, idade e profissão são opcionais no formulário. Quando a pessoa os indica, o alerta junta ao
conselho do nível uma frase a mais (a idade conta primeiro, depois a profissão):

| Quem | Frase a mais |
|---|---|
| 60 anos ou mais | Se precisar de ajuda para sair de casa, combine já com um vizinho ou familiar. |
| Menos de 18 anos | Fique junto da sua família e siga as instruções dos adultos e das autoridades. |
| Agricultor(a) | Leve o gado e guarde as sementes e a colheita em lugar alto. |
| Pescador(a) | Não vá ao rio de barco enquanto durar o alerta. |
| Comerciante | Guarde a mercadoria em lugar alto. |
| Professor(a) | Combine com a escola como avisar as famílias dos alunos. |
| Motorista / transportador(a) | Não atravesse estradas nem pontes cobertas de água. |
| Líder comunitário / protecção civil | Partilhe este aviso com a sua comunidade (e a sua equipa). |

As frases estão em `plataforma/alertas_whatsapp.py` (`DICAS`), nas três línguas. Convém que a equipa
e o INGD as revejam antes de abrir as inscrições ao público.

## Ficheiro Excel para acompanhar os subscritores

```bash
.venv/bin/python scripts/ver_subscritores.py --excel
```

Cria `data/private/subscritores_AAAA-MM-DD.xlsx` com quatro folhas:
- **Subscritores**: uma linha por pessoa, todas as variáveis, respostas por extenso, com filtros;
- **Resumo**: inscrições activas, saídas, alertas enviados, e contagens e percentagens por sexo,
  idade, profissão, lugar e língua (com gráficos por idade e por profissão);
- **Envios**: cada alerta enviado (data, tipo, nível, quantas pessoas, modo);
- **Dicionário**: o que quer dizer cada coluna e os valores possíveis.

O ficheiro tem números de telefone: é só para a equipa e não deve ser partilhado.

## Dois modos de envio

| Modo | Quando | O que acontece |
|---|---|---|
| **Envio assistido** | Enquanto a API do WhatsApp não está pronta. Só no computador do projecto. | É criada uma página em `data/private/caixa_de_saida/` com um botão por pessoa. Alguém da equipa abre a página num telefone ou computador com WhatsApp e carrega em cada botão: o WhatsApp abre com a mensagem já escrita, basta enviar. Serve para um piloto com dezenas de pessoas. Apagar a página depois de enviar. |
| **Automático (API oficial)** | Quando `WHATSAPP_TOKEN` e `WHATSAPP_PHONE_ID` estão definidos. | As mensagens saem sozinhas, pelos servidores da Meta, com os modelos aprovados abaixo. Funciona também no GitHub Actions. |

Nos servidores do GitHub o envio assistido não corre: os números ficariam num servidor partilhado.

Para ver o que seria enviado hoje, sem enviar nem gravar nada:

```bash
.venv/bin/python scripts/send_whatsapp_alerts.py --ensaio
```

## Onde ficam os dados: a base de dados `subscritores`

Tudo o que as pessoas escrevem no formulário vai para uma única tabela, **`subscritores`**:

| Coluna | O que guarda |
|---|---|
| `id` | identificador da inscrição |
| `criado_utc` | quando a pessoa se inscreveu |
| `nome` | nome completo (usado no início de cada mensagem) |
| `telefone` | número de WhatsApp, formato internacional sem "+" (258841234567) |
| `lugar` | bairro ou lugar escolhido (vazio = "outro lugar / não sei") |
| `lingua` | pt, en ou fr |
| `sexo` | mulher, homem ou vazio (prefere não dizer) — opcional |
| `faixa_etaria` | menos_18, 18_29, 30_44, 45_59, 60_mais ou vazio — opcional |
| `profissao` | agricultor, pescador, comerciante, estudante, professor, saude, funcionario, lider, protecao_civil, transporte, domestico, desempregado, reformado, outra, ou vazio — opcional |
| `consentimento` | quando marcou "Aceito" |
| `estado` | `activa` ou `removido` |
| `boas_vindas_utc` | quando recebeu a mensagem de boas-vindas |
| `removido_utc` | quando pediu para sair |
| `ultimo_envio_utc` | quando recebeu o último alerta ou fim de alerta |
| `envios` | quantos alertas e fins de alerta já recebeu |
| `confirmacao` | a resposta à pergunta das boas-vindas: `pendente`, `sim` ou `nao` |
| `resposta_utc` | quando respondeu |
| `ultima_mensagem_id` | a última mensagem da pessoa já tratada (o WhatsApp às vezes entrega a mesma duas vezes) |

A tabela `whatsapp_textos` tem uma só linha, «hoje»: os textos das respostas com a situação do dia,
nas três línguas. Não tem dados pessoais.

A tabela existe em dois sítios, conforme a definição `ETE_SUBSCRITORES`:

| Onde | Quando | Como se vê |
|---|---|---|
| **SQLite**, no computador do projecto: `data/private/subscritores.db` (por defeito) | Testes e envio a partir do computador | `.venv/bin/python scripts/ver_subscritores.py` |
| **Supabase**, uma base de dados Postgres na internet (plano gratuito) | Plataforma publicada e envio diário no GitHub | No painel do Supabase: Table Editor > `subscritores`; ou o mesmo comando com `ETE_SUBSCRITORES=supabase` no `.env` |

A pasta `data/private/` nunca vai para o Git. No Streamlit Community Cloud o disco do servidor
apaga-se quando a aplicação reinicia, por isso a plataforma publicada tem de usar o Supabase.
Enquanto não estiver configurado, o formulário diz "As inscrições abrem em breve" em vez de aceitar
números que se perderiam.

Criar a base no Supabase (uma vez, cerca de 10 minutos):
1. Criar uma conta em supabase.com e um projecto novo (região mais próxima: a de África do Sul, se existir na lista).
2. No painel, "SQL Editor": colar o conteúdo de `docs/subscritores.sql` e carregar em "Run". Cria a tabela `subscritores` fechada ao público.
3. Em "Project Settings > API", copiar o **Project URL** e a chave **service_role** (secreta).
4. Pôr nos segredos do Streamlit (Settings > Secrets) e nos segredos do GitHub (Settings > Secrets and variables > Actions):
   `ETE_SUBSCRITORES = "supabase"`, `SUPABASE_URL = "<Project URL>"`, `SUPABASE_SERVICE_KEY = "<chave service_role>"`.
   No computador, as mesmas três linhas no ficheiro `.env`.

A chave service_role dá acesso total à base: nunca a pôr no código, no repositório nem em mensagens.
No plano gratuito, o Supabase pausa projectos sem actividade durante uma semana; o envio diário lê
a tabela todas as manhãs e mantém-no activo.

Para retirar alguém à mão: no Table Editor, mudar `estado` para `removido`. No envio assistido (sem API)
as respostas chegam ao telefone da equipa: marcar à mão `confirmacao` como `sim` ou `nao`.

## As mensagens (versão 2)

Cada alerta traz no topo o **cartão de situação** do dia (`plataforma/cartao_whatsapp.py`):
uma imagem com o nível de cheia em grande, a **quantidade** de água (o caudal previsto para 10 dias,
com o limite amarelo) e a **qualidade** (a cor da água prevista em Marracuene, um quadrado por dia).
Por baixo, o texto, só com palavras (sem emojis), que começa pelo nome completo da pessoa («Olá, Ana Cossa!»,
«Atenção, Ana Cossa: ALERTA LARANJA…», «Boas notícias, Ana Cossa: terminou o alerta…»; a quem se inscreveu
antes de o nome ser pedido, «amigo(a)»), e dois botões: **Ver a previsão completa**, que abre a página
do lugar da pessoa na plataforma (`?p=zona&lugar=...`), e **Deixar de receber**.

| Mensagem | Quando | O que diz |
|---|---|---|
| Boas-vindas com a pergunta | **logo** depois da inscrição (com a API ligada; senão, na corrida da manhã seguinte) | «Bem-vindo(a) ao ETE», a inscrição para o lugar da pessoa e a pergunta, com os botões Sim e Não (sem imagem) |
| Resposta a SIM (da função) | quando a pessoa responde SIM | o cartão do dia, cheias nos próximos 10 dias (em palavras, com as datas: «verde até 18/11, laranja de 19/11 a 24/11»), a cor da água, o que a cheia de 2026 fez ao lugar da pessoa e um conselho para o seu perfil |
| Alerta | laranja ou vermelho; de 2 em 2 dias enquanto durar; logo se subir | nível e dia, pelo menos dois lugares que podem alagar (o da pessoa primeiro), o que fazer (com o conselho do perfil), os 10 dias em palavras, com as datas, a cor da água |
| Fim do alerta | quando o nível desce abaixo de laranja | fim do alerta, a cor da água e o cuidado com a água depois de uma cheia |

A página **Alertas** da plataforma mostra a conversa exactamente como chega (a pergunta, o «Sim» da
pessoa e a resposta), com os números de hoje. No envio assistido (sem API) o texto leva as ligações escritas no fim e a página
da equipa mostra o cartão ao lado de cada mensagem, para o anexar à mão.

## Testar de graça, na plataforma publicada (número de teste da Meta)

Antes de abrir ao público, a conversa inteira testa-se na própria plataforma publicada, sem pagar nada e
sem cartão: a Meta dá um número de teste que só envia para até 5 números escolhidos; o Supabase, o GitHub
e o Streamlit são gratuitos. Durante o teste o segredo `WHATSAPP_NUMEROS_TESTE` tem os números da equipa
(os mesmos da lista da Meta): só eles recebem mensagens. Quem mais se inscrever fica guardado, a página
diz-lhe que o serviço está em fase de teste, e recebe a pergunta das boas-vindas quando o serviço abrir.

1. **Supabase:** conta e projecto; SQL Editor com `subscritores.sql`; copiar o Project URL, a chave
   service_role e um Access Token (passo A da secção seguinte).
2. **Meta:** developers.facebook.com > criar app (Business) > juntar WhatsApp. Em WhatsApp > API Setup estão o
   número de teste, o Phone number ID e o WhatsApp Business Account ID; em «To», juntar o seu número
   (e até mais 4) e confirmar com o código. App ID e App secret: App settings > Basic.
3. **Token permanente (grátis):** business.facebook.com > Settings > System users > Add (Admin) > Assign assets
   (a app e a conta do WhatsApp) > Generate token, sem prazo, com `whatsapp_business_messaging` e
   `whatsapp_business_management`.
4. **Palavra de verificação:** `python3 -c "import secrets; print(secrets.token_urlsafe(24))"`.
5. **Segredos do GitHub:** os nove da lista do passo C da secção seguinte e mais `WHATSAPP_NUMEROS_TESTE`
   (os números da equipa, separados por vírgulas, por exemplo `258841234567, 258821234567`).
6. **Segredos do Streamlit** (share.streamlit.io > a app > Settings > Secrets):
   ```
   ETE_SUBSCRITORES = "supabase"
   SUPABASE_URL = "..."
   SUPABASE_SERVICE_KEY = "..."
   WHATSAPP_TOKEN = "..."
   WHATSAPP_PHONE_ID = "..."
   WHATSAPP_NUMEROS_TESTE = "258841234567, 258821234567"
   ```
7. **GitHub > Actions:** «Função das respostas do WhatsApp» (o fim do registo diz o endereço do webhook); na app da
   Meta, WhatsApp > Configuration > Webhook: esse endereço e a palavra, Verify and save, e subscrever `messages`;
   depois «Ligar o WhatsApp» > tudo, e «verificar» até os modelos estarem aprovados.
8. **Testar em https://ete-platform.streamlit.app/?p=alertas:** inscrever um número da equipa; no WhatsApp: Sim,
   «olá», SAIR, «olá», Não. No Supabase (Table Editor > subscritores) a coluna `confirmacao` muda a cada resposta.
   Inscrever também um número que não está na lista: a página diz «fase de teste» e não chega nada.

**Abrir ao público:** apagar `WHATSAPP_NUMEROS_TESTE` no GitHub e no Streamlit, trocar o número de teste por um
número próprio (e juntar um meio de pagamento na Meta). Na manhã seguinte, quem se inscreveu durante o teste
recebe a pergunta.

Nunca escrever tokens, chaves ou o App secret em mensagens, conversas ou ficheiros do repositório.

## Pôr a funcionar (go-live), passo a passo

O código já está todo no repositório. O que falta são contas e chaves que só o responsável do projecto
pode criar (pedem identificação). Depois de cada passo, o assistente diz se ficou bem e o que falta:
**GitHub > Actions > Ligar o WhatsApp > Run workflow** (escolher «verificar»), ou no computador
`python scripts/ligar_whatsapp.py`.

**A. Base de dados (Supabase, grátis, cerca de 10 minutos)**
1. Em supabase.com, criar uma conta e um projecto novo.
2. SQL Editor: colar o conteúdo de `guias/subscritores.sql` e carregar em Run (cria as duas tabelas, fechadas ao público).
3. Project Settings > API: copiar o **Project URL** e a chave **service_role** (secreta; em «Legacy API keys», se aparecer assim).
4. Account > Access Tokens: criar um **access token** (serve só para o GitHub publicar a função).

**B. WhatsApp (Meta, cerca de 30 minutos, mais a aprovação)**
1. business.facebook.com: conta Meta Business. developers.facebook.com: app do tipo Business com o produto **WhatsApp**.
2. Juntar um número do projecto que **não** esteja a ser usado na aplicação WhatsApp normal (pode ser um cartão novo) e verificá-lo por SMS.
3. Criar um **System User** com um token permanente, com as permissões `whatsapp_business_messaging` e `whatsapp_business_management`.
4. Apontar: o **Phone number ID**, o **WhatsApp Business Account ID**, o **App ID** e o **App secret** (app > Settings > Basic).
5. Inventar uma palavra longa para a verificação do webhook (por exemplo 30 letras e números ao acaso).

**C. Segredos**
- GitHub (Settings > Secrets and variables > Actions > New repository secret):
  `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_ID`, `WHATSAPP_WABA_ID`, `WHATSAPP_APP_ID`, `META_APP_SECRET`, `WHATSAPP_VERIFY_TOKEN`,
  `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `SUPABASE_ACCESS_TOKEN` (e, só durante a fase de teste, `WHATSAPP_NUMEROS_TESTE`).
- Streamlit (share.streamlit.io > a app > Settings > Secrets), para a pergunta sair no momento da inscrição:
  ```
  ETE_SUBSCRITORES = "supabase"
  SUPABASE_URL = "..."
  SUPABASE_SERVICE_KEY = "..."
  WHATSAPP_TOKEN = "..."
  WHATSAPP_PHONE_ID = "..."
  ```

**D. Ligar (no GitHub, Actions)**
1. **Função das respostas do WhatsApp > Run workflow**: publica a função no Supabase com os segredos dela e escreve no fim o endereço do webhook (`https://<projecto>.supabase.co/functions/v1/whatsapp`).
2. Na app da Meta, WhatsApp > Configuration > Webhook: **Callback URL** = esse endereço; **Verify token** = a palavra do passo B5; carregar em «Verify and save»; em «Webhook fields», subscrever **messages**.
3. **Ligar o WhatsApp > Run workflow > tudo**: submete os três modelos nas três línguas (`docs/modelos_whatsapp.md`), liga a conta do WhatsApp à app e escreve os textos de hoje. A Meta aprova os modelos em minutos ou poucas horas.
4. **Ligar o WhatsApp > verificar**, até dizer TUDO LIGADO.
5. Último teste: inscrever o seu próprio número na plataforma, carregar em Sim no WhatsApp e ver chegar a situação dos próximos 10 dias. Depois escrever SAIR e ver a confirmação.

Enquanto alguma peça faltar, nada se estraga: sem Supabase o formulário diz «As inscrições abrem em
breve»; sem API, a pergunta sai no envio da manhã (ou no envio assistido, no computador do projecto);
sem os modelos aprovados, a Meta recusa o envio e o envio da manhã tenta outra vez no dia seguinte.

**Custos.** A Meta cobra cada mensagem de modelo entregue, com um preço por região e por categoria.
Moçambique está na região "Resto de África"; tabelas de terceiros indicam cerca de **0,004 USD por
mensagem Utility** (e 5 a 6 vezes mais para Marketing). Com 1000 inscritos: cerca de 4 USD por cada
alerta enviado a todos, mais 0,004 USD por cada pergunta de boas-vindas. As respostas da função (a SIM,
NÃO, SAIR e às outras palavras) não se pagam: são dadas nas 24 horas a seguir à mensagem da pessoa. Confirmar na tabela oficial
(developers.facebook.com/docs/whatsapp/pricing) antes de abrir as inscrições ao público. O envio
assistido não tem custo além dos dados do telefone.

## Privacidade e boas práticas

- Só se guarda o necessário: número, lugar, língua, nome completo e a data do consentimento.
- Os números nunca aparecem na plataforma, nunca vão para o GitHub e nunca ficam nos registos de envio.
- Ninguém recebe alertas sem ter respondido SIM no WhatsApp.
- Quem sai deixa de receber no envio seguinte. O pedido para sair é feito na página Alertas, com o número, ou escrevendo SAIR no WhatsApp.
- Não usar a lista para outro fim (por exemplo, publicidade). Só alertas de cheia.
- Não usar programas não oficiais que automatizam o WhatsApp do telefone: violam as regras do
  WhatsApp e o número do projecto pode ser bloqueado.

## Ficheiros

| O quê | Onde |
|---|---|
| Base de dados `subscritores` (SQLite ou Supabase) e regras dos números | `plataforma/inscricoes.py` |
| Criar a tabela no Supabase | `docs/subscritores.sql` |
| Ver os subscritores e criar o Excel | `scripts/ver_subscritores.py` (`--excel`) e `plataforma/relatorio_subscritores.py` |
| Decidir, escrever e enviar; os textos da conversa | `plataforma/alertas_whatsapp.py` |
| A função que responde (SIM / NÃO / SAIR) | `supabase/functions/whatsapp/` (`logica.ts` as regras, `index.ts` a rede, `textos_base.ts` gerado) |
| Publicar a função | `.github/workflows/whatsapp_funcao.yml` (Actions > Função das respostas do WhatsApp) |
| Verificar e ligar tudo | `scripts/ligar_whatsapp.py` (Actions > Ligar o WhatsApp) |
| Modelos para a Meta e textos de base da função | `scripts/modelos_whatsapp.py` → `docs/modelos_whatsapp.md` e `textos_base.ts` |
| Comando diário | `scripts/send_whatsapp_alerts.py` (chamado pelo `scripts/run_daily_pipeline.py`, passo 5) |
| Página e convite na plataforma | `plataforma/app.py` (`pagina_alertas`, `convite_alertas`) |
| Teste (simula uma cheia inteira, sem enviar nada) | `cd plataforma && python testar_alertas.py` |
| Teste da função, de ponta a ponta (precisa do Deno; corre sempre no GitHub) | `deno test supabase/functions/whatsapp/` e `python scripts/testar_webhook_whatsapp.py` |
