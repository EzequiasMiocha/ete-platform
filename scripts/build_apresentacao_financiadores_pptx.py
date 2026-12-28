"""Apresentação do ETE para os financiadores (não técnicos), em PowerPoint: inglês e português, 10 slides.

    PYTHONPATH=<pasta com python-pptx> .venv/bin/python scripts/build_apresentacao_financiadores_pptx.py

Conta a construção desde a base, em linguagem simples: o problema, a ideia, os passos, a arquitectura, como o
computador aprende, a prova na cheia de 2026, a cor da água, onde estamos e a demonstração ao vivo (último slide).
Sem gráficos técnicos; os números e as explicações técnicas ficam nas notas do orador («Se perguntarem»).
Usa as funções de desenho de scripts/build_apresentacao_tecnica_pptx.py (a versão técnica detalhada).
Escreve reports/apresentacao/apresentacao_financiadores/ETE_apresentacao_{EN,PT}.pptx.
"""

import importlib.util
from datetime import datetime
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("base", ROOT / "scripts" / "build_apresentacao_tecnica_pptx.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

OUT = ROOT / "reports" / "apresentacao" / "apresentacao_financiadores"
IMG = OUT / "imagens"
W, H, L, CW = B.W, B.H, B.L, B.CW
INK, BODY, MUTED, CRIMSON, TINT, WHITE, LINE = B.INK, B.BODY, B.MUTED, B.CRIMSON, B.TINT, B.WHITE, B.LINE
text, rect, picture, title, notes = B.text, B.rect, B.picture, B.title, B.notes

T = {
    "en": {
        "footer": "Eyes to Earth · How we built it",
        "cover": {"kicker": "Project presentation · 18 December 2026", "title": "Eyes to Earth", "sub": "How we built it, from the ground up",
                  "desc": "Satellites and machine learning to watch the water of the Incomati River and to warn Marracuene of floods",
                  "who": "Ezequias Miocha, Technical Lead · ETE project, funded by the IAU Office of Astronomy for Development",
                  "alt": "Eyes to Earth logo: a satellite watching a water drop over the Earth",
                  "notes": "About 30 seconds.\n\nGood morning, and thank you for supporting this project. Today I will tell you, step by step and without jargon, how we built Eyes to Earth: why it was needed, the idea, how we built it, how it works, how we know it works, and where we are today. At the end I will show you the platform live, as anyone in Marracuene would use it."},
        "why": {"title": "Why this project",
                "points": ["Families, farmers and fishers use the Incomati every day, but no public station measures its water.",
                           "Its floods start far away, in South Africa and Eswatini, and arrive without a local warning.",
                           [("January 2026: a third of Marracuene district was under water.", {"bold": True, "color": INK})]],
                "labels": ["October 2025 · dry season", "24 January 2026 · flood"],
                "cap": "The same area seen by the Sentinel-2 satellite (ESA Copernicus).",
                "alt": ["Satellite photograph of Marracuene in the dry season, October 2025", "Satellite photograph of Marracuene on 24 January 2026, with the floodplain under brown flood water"],
                "notes": "About 1 minute 30.\n\nThe Incomati is the river of Marracuene. Families drink and wash with it, farmers irrigate, fishers live from it. But the United Nations world archive of water quality has no public station anywhere in the river basin.\n\nAnd its floods do not start here: the river comes from South Africa and Eswatini, so the water that floods Marracuene fell days earlier, far away. The information to warn people exists, in satellites and in global flood models, but it did not reach the people who need it.\n\nThe two photographs show the same place from space: on the left in October 2025, on the right on 24 January 2026. A third of the district was under water.\n\nIf asked: about 239 km² flooded inside the district, 1,935 buildings and 46 km² of farmland in the flooded area; the river peaked at about 2,990 m³/s on 19 January (GloFAS estimate)."},
        "idea": {"title": "Our answer: eyes in the sky",
                 "lead": "Satellites pass over Marracuene every few days. For free, they see the river, the colour of its water and where floods spread.",
                 "q": [("1", "How is the river water today?", "Clearer, usual or muddier than usual, section by section."),
                       ("2", "Will the river flood in the next 10 days?", "Green, yellow, orange or red, and the places the water reaches first.")],
                 "end": "Every day, in plain words, on any phone.",
                 "cap": "What people see: the home page of the platform.",
                 "alt": "Home page of the Eyes to Earth platform showing today's alert level",
                 "notes": "About 1 minute.\n\nOur idea was simple: use the eyes we already have in the sky. European and American satellites pass over Marracuene every few days, free of charge. They see the river, the colour of its water, and where the water spreads during a flood.\n\nSo the platform answers two questions, every day. One: how is the river water today, compared with what is normal for this time of year? Two: will the river flood in the next ten days, and which places get water first?\n\nThe answer must be readable by anyone: one sentence, one colour, in Portuguese, English or French, on a cheap phone. On the right you see exactly that: the home page says today there is no sign of flooding.\n\nIf asked: the satellites are Sentinel-1 and Sentinel-2 (European Copernicus programme) and Landsat (NASA/USGS); the river forecast comes from GloFAS, the global flood service of Copernicus."},
        "steps": {"title": "How we built it, step by step",
                  "items": [("Before", "Plan", "Two questions, open data only, a four-week plan"),
                            ("Week 1", "Collect", "20 years of free satellite images, rain and river data"),
                            ("Week 2", "Prepare", "Everything on one common map of the district"),
                            ("Week 3", "Teach and test", "The computer learns from past floods and is tested on a real one"),
                            ("Week 4", "Build", "The website and the automatic daily bulletin"),
                            ("14 November", "Open", "Public, running by itself, improving every week")],
                  "end": "Each step was checked against real data before we moved to the next one.",
                  "notes": "About 1 minute 30.\n\nThis is how we built it, from the base.\n\nFirst we planned: two questions, a four-week plan, and one rule: only open data that anyone can download, so the service never depends on someone answering a request.\n\nWeek one, we collected twenty years of free satellite images, rain and river data: about 43 gigabytes.\nWeek two, we prepared it: everything placed on one common map of the district, so that every image lines up with every other one.\nWeek three, we taught the computer, using past floods as examples, and tested it on a real flood it had never seen.\nWeek four, we built the website and the bulletin that updates itself.\n\nOn 14 November the platform went public. Since then we improve it every week: three languages, a page for each place, a better view on phones, and updates several times a day.\n\nIf asked: Python, Google Earth Engine for the satellite archive, scikit-learn and XGBoost for the models, GitHub for the code and the daily runs, Streamlit for the website."},
        "arch": {"title": "How it works: the architecture",
                 "rowA": "Built once, on the project computer",
                 "a": [("20 years of data", "Satellite images, rain, river flow"), ("Teach and test", "The computer learns from past floods")],
                 "down": "trained models",
                 "rowB": "Runs by itself, several times a day",
                 "b": [("Fresh data", "10-day river forecast, rain, new satellite images"), ("Models and rules", "Our trained models and simple alert rules"),
                       ("Bulletin", "Alert level, colour of the water, advice"), ("People", "Website on any phone, 3 languages, message for community leaders")],
                 "end": "Built on free services (GitHub, Streamlit, Copernicus, NASA): it costs nothing to run, and everything is open on GitHub.",
                 "notes": "About 1 minute 30. This is the slide to keep in mind.\n\nThe system has two parts.\n\nThe top part was built once, on our project computer: we gathered twenty years of data and used it to teach and test the computer. The result is a set of trained models.\n\nThe bottom part runs by itself, several times a day, on free internet services, without anyone switching on a computer. It takes fresh data (the river forecast for the next ten days, the rain, new satellite images), passes it through our trained models and simple alert rules, writes a bulletin, and publishes it on the website and in a short message that community leaders can forward by WhatsApp or SMS.\n\nIt costs nothing to run, and everything (the code, the models and the documentation) is open on GitHub.\n\nIf asked: the daily part runs on GitHub Actions every three hours with a watchdog that relaunches it when GitHub is late; the website runs on Streamlit Community Cloud; a light page on GitHub Pages is the backup for weak connections; if fresh data is missing the platform says \"forecast unavailable\" and never shows green."},
        "learn": {"title": "Teaching the computer to see a flood",
                  "p": ["Like teaching a child: we showed it thousands of examples of “water” and “not water” from years of satellite images.",
                        "It learned the pattern by itself. Then we tested it on parts of the 2026 flood it had never seen."],
                  "big": "91%", "big_label": "of the flooded area agrees with the official European emergency map",
                  "labels": ["Radar image, January 2026", "What the computer finds"],
                  "legend": "red: flood water · blue: the river",
                  "alt": ["Radar satellite image of January 2026 in which the flood water appears black", "Map made by the model: flood water in red, the river in blue"],
                  "notes": "About 1 minute 30.\n\nHow does a computer learn to see a flood? Like a child. We showed it thousands of small pieces of satellite images, each one labelled \"water\" or \"not water\", taken from years of the river and from part of the 2026 flood. The computer found the pattern by itself.\n\nFloods come with clouds, so we use a radar satellite, which sees through clouds, day and night. On the left, the radar image of January 2026: the flooded plain looks black. On the right, what our computer recognises: flood water in red, the normal river in blue.\n\nThen the honest test. The European emergency service Copernicus made the official map of the January 2026 flood. We cut it into squares of 3 km, and each square was checked by a model that had never seen it. Our map agrees with the official one on 91% of the flooded area.\n\nIf asked: Model B, an XGBoost classifier on nine radar features from Sentinel-1; IoU 0.91 and F1 0.95, tested on 3 km blocks it never saw, so the honest name of the test is \"new places of the same flood\", not \"a new flood\"; four algorithms were compared with a rule fixed before the test. A second model (terrain), never shown the 2026 flood, reaches ROC-AUC 0.96 on it."},
        "proof": {"title": "Would it have warned us? Yes, five days early",
                  "lead": "We replayed our alert rules on the January 2026 flood, day by day.",
                  "events": [("12 Jan", "Our alert turns orange"), ("14 Jan", "Our alert turns red"),
                             ("17 Jan", "First official flood map of Marracuene"), ("19 Jan", "The river at its highest")],
                  "gap": "5 days of warning",
                  "end": "Replayed with the river flow that really happened. This rainy season we keep every daily forecast to measure the real thing.",
                  "notes": "About 1 minute 30.\n\nThe question every funder should ask: would it have worked? We replayed our alert rules on the January 2026 flood, day by day.\n\nOn 12 January our alert turned orange: get ready. On 14 January it turned red: flood likely. On 17 January the European emergency service published its first map showing flood water at Marracuene. On 19 January the river reached its highest level.\n\nSo our rules would have warned five days before the first official flood map.\n\nAnd we are honest about it: this replay uses the river flow that really happened. A real forecast made on 12 January would have had its own errors. That is why, this rainy season, we keep every daily forecast, to measure how good the real forecasts are.\n\nIf asked: the alert compares the 51 scenarios of the GloFAS river forecast with limits taken from 25 years of river flow (90th, 97th and 99.5th percentiles: 164, 376 and 970 m³/s); orange or red when half the scenarios cross; seven-day rain over the basin far above normal for the season also raises the level."},
        "water": {"title": "The colour of the river, every day",
                  "labels": ["Satellite photo", "Colour map"],
                  "p": ["The satellite measures how muddy the water is, from the border to the sea.",
                        "Each day is compared with ten years of the same river: clearer, usual or muddier than usual.",
                        "Our discovery: the tide changes the colour every morning. Adding it made the forecast more than three times better."],
                  "warn": "The colour is not a drinking test: river water must always be treated.",
                  "cap": "5 November 2026, from Marracuene to the sea (Sentinel-2).",
                  "alt": "Satellite photograph of the river from Marracuene to the sea and the colour map: very muddy water at Marracuene, clear water at the mouth",
                  "notes": "About 1 minute 30.\n\nThe second promise is the water. Mud in the water changes its colour, and the satellite measures that colour on every clear image, from the border with South Africa to the sea.\n\nA number alone means nothing to people, so we compare each day with ten years of the same river, at the same time of year: clearer than usual, usual, or muddier than usual. On the left the photograph, on the right the colour map: very muddy water at Marracuene, clear sea water at the mouth.\n\nOur most interesting discovery: the tide. The satellite passes always at the same hour, but the tide at that hour changes every day, and with it the colour of the river. When we added the tide, our forecast of the colour became more than three times better.\n\nOne thing we always say: the colour shows mud, not germs. River water must always be treated before drinking, and the platform gives simple advice for that.\n\nIf asked: colour index NDTI on 5,276 images in nine river sections; two independent satellites agree (r 0.85); the forecast model explains 68% of the variation with the tide against 19% without it; there are no field water samples in this phase, so the colour is a relative indicator."},
        "today": {"title": "Where we are today, and what comes next",
                  "tiles": [("14 Nov", "open to everyone on the internet"), ("Every day", "updated by itself, several times a day"),
                            ("0", "cost to run: only free services"), ("3 · 84", "languages · places with their own page")],
                  "next_title": "Next",
                  "next": ["WhatsApp alerts: ready and tested, waiting for the business account",
                           "Confirm the place names with the communities",
                           "Measure the real forecasts during this rainy season"],
                  "limits": "Honest limits: tested on one flood; no water samples taken on the ground yet.",
                  "notes": "About 1 minute 30.\n\nWhere are we today? The platform has been public since 14 November. It updates itself several times a day. It costs nothing to run. It speaks Portuguese, English and French, and each of the 84 named places in the district has its own page.\n\nWhat comes next. The WhatsApp alerts are built and tested with a test number; they go live as soon as the WhatsApp Business account is set up. The place names come from open maps and must be confirmed with the communities. And during this rainy season we will measure how good the real forecasts are.\n\nTwo honest limits: everything about floods was tested on one flood, and there are no water samples taken on the ground in this phase, so the water colour is an indicator, not a laboratory measurement.\n\nIf asked: code, models, notebooks, both workshops and an English documentation are public on GitHub (github.com/EzequiasMiocha/ete-platform)."},
        "demo": {"title": "Live demonstration", "url": "ete-platform.streamlit.app",
                 "route_title": "What I will show",
                 "route": ["The home page: today’s alert and the colour of the river", "The water: what to do with it, the coming weeks",
                           "The floods: the next 10 days and where the water arrives first", "A place: Machubo, seen from space", "The project: how far to trust it"],
                 "git": "Everything is open: github.com/EzequiasMiocha/ete-platform",
                 "thanks": "Thank you", "alt": "QR code that opens https://ete-platform.streamlit.app",
                 "notes": "Live demonstration, about 5 to 8 minutes. Open https://ete-platform.streamlit.app a few minutes before: the free host may need a minute to wake up. Keep the light page (ezequiasmiocha.github.io/ete-platform) ready as a backup. Switch to English with EN at the top.\n\n1. Home: the date of the bulletin, today's level and what to do, the colour of the river (drag the bar between the photograph and the colour map), the next ten days.\n2. Water quality: the advice for a chosen group, the next weeks.\n3. Floods: the ten days, where the water arrives first, the 2026 flood seen from space.\n4. Type Machubo in the search bar: the page of one place, with its satellite pictures before and during the flood.\n5. The project: how far to trust it.\n\nClose by inviting questions and showing the QR code, so people can open the platform on their phones."},
    },
    "pt": {
        "footer": "Eyes to Earth · Como construímos",
        "cover": {"kicker": "Apresentação do projecto · 18 de Dezembro de 2026", "title": "Eyes to Earth", "sub": "Como construímos, desde a base",
                  "desc": "Satélites e machine learning para vigiar a água do rio Incomáti e avisar Marracuene das cheias",
                  "who": "Ezequias Miocha, responsável técnico · Projecto ETE, financiado pelo IAU Office of Astronomy for Development",
                  "alt": "Logótipo do Eyes to Earth: um satélite a observar uma gota de água sobre a Terra",
                  "notes": "Cerca de 30 segundos.\n\nBom dia, e obrigado por apoiarem este projecto. Hoje vou contar, passo a passo e sem jargão, como construímos o Eyes to Earth: porque era preciso, a ideia, como o construímos, como funciona, como sabemos que funciona e onde estamos hoje. No fim mostro a plataforma ao vivo, tal como qualquer pessoa de Marracuene a usaria."},
        "why": {"title": "Porquê este projecto",
                "points": ["Famílias, agricultores e pescadores usam o Incomáti todos os dias, mas nenhuma estação pública mede a sua água.",
                           "As cheias começam longe, na África do Sul e em Essuatíni, e chegam sem um aviso local.",
                           [("Janeiro de 2026: um terço do distrito de Marracuene ficou debaixo de água.", {"bold": True, "color": INK})]],
                "labels": ["Outubro de 2025 · época seca", "24 de Janeiro de 2026 · cheia"],
                "cap": "A mesma zona vista pelo satélite Sentinel-2 (ESA Copernicus).",
                "alt": ["Fotografia de satélite de Marracuene na época seca, Outubro de 2025", "Fotografia de satélite de Marracuene a 24 de Janeiro de 2026, com a planície coberta pela água castanha da cheia"],
                "notes": "Cerca de 1 minuto e meio.\n\nO Incomáti é o rio de Marracuene. As famílias bebem e lavam com ele, os agricultores regam, os pescadores vivem dele. Mas o arquivo mundial das Nações Unidas sobre a qualidade da água não tem nenhuma estação pública em toda a bacia do rio.\n\nE as cheias não começam aqui: o rio vem da África do Sul e de Essuatíni, por isso a água que alaga Marracuene caiu dias antes, muito longe. A informação para avisar as pessoas existe, nos satélites e nos modelos globais de cheias, mas não chegava a quem precisa dela.\n\nAs duas fotografias mostram o mesmo sítio visto do espaço: à esquerda em Outubro de 2025, à direita a 24 de Janeiro de 2026. Um terço do distrito ficou debaixo de água.\n\nSe perguntarem: cerca de 239 km² alagados dentro do distrito, 1 935 edifícios e 46 km² de terras agrícolas na zona alagada; o rio atingiu cerca de 2 990 m³/s a 19 de Janeiro (estimativa do GloFAS)."},
        "idea": {"title": "A nossa resposta: olhos no céu",
                 "lead": "Os satélites passam por Marracuene de poucos em poucos dias. De graça, vêem o rio, a cor da sua água e por onde a cheia se espalha.",
                 "q": [("1", "Como está a água do rio hoje?", "Mais clara, habitual ou mais turva do que o habitual, troço a troço."),
                       ("2", "O rio vai alagar nos próximos 10 dias?", "Verde, amarelo, laranja ou vermelho, e os lugares onde a água chega primeiro.")],
                 "end": "Todos os dias, em palavras simples, em qualquer telemóvel.",
                 "cap": "O que as pessoas vêem: a página inicial da plataforma.",
                 "alt": "Página inicial da plataforma Eyes to Earth com o nível de alerta de hoje",
                 "notes": "Cerca de 1 minuto.\n\nA nossa ideia foi simples: usar os olhos que já temos no céu. Satélites europeus e americanos passam por Marracuene de poucos em poucos dias, de graça. Vêem o rio, a cor da sua água e por onde a água se espalha numa cheia.\n\nPor isso a plataforma responde a duas perguntas, todos os dias. Uma: como está a água do rio hoje, comparada com o normal desta época do ano? Duas: o rio vai alagar nos próximos dez dias, e que lugares recebem água primeiro?\n\nA resposta tem de ser legível por qualquer pessoa: uma frase, uma cor, em português, inglês ou francês, num telemóvel barato. À direita vêem exactamente isso: a página inicial diz que hoje não há sinais de cheia.\n\nSe perguntarem: os satélites são o Sentinel-1 e o Sentinel-2 (programa europeu Copernicus) e o Landsat (NASA/USGS); a previsão do rio vem do GloFAS, o serviço global de cheias do Copernicus."},
        "steps": {"title": "Como construímos, passo a passo",
                  "items": [("Antes", "Planear", "Duas perguntas, só dados abertos, um plano de quatro semanas"),
                            ("Semana 1", "Recolher", "20 anos de imagens de satélite, chuva e caudal, de graça"),
                            ("Semana 2", "Preparar", "Tudo num só mapa comum do distrito"),
                            ("Semana 3", "Ensinar e testar", "O computador aprende com cheias passadas e é testado numa real"),
                            ("Semana 4", "Construir", "O site e o boletim diário automático"),
                            ("14 de Novembro", "Abrir", "Pública, a funcionar sozinha, a melhorar todas as semanas")],
                  "end": "Cada passo foi verificado com dados reais antes de passarmos ao seguinte.",
                  "notes": "Cerca de 1 minuto e meio.\n\nFoi assim que construímos, desde a base.\n\nPrimeiro planeámos: duas perguntas, um plano de quatro semanas e uma regra: só dados abertos, que qualquer pessoa pode descarregar, para que o serviço nunca dependa de alguém responder a um pedido.\n\nNa semana um recolhemos vinte anos de imagens de satélite, chuva e caudal do rio, de graça: cerca de 43 gigabytes.\nNa semana dois preparámos tudo: num só mapa comum do distrito, para que cada imagem coincida com todas as outras.\nNa semana três ensinámos o computador, com cheias passadas como exemplos, e testámo-lo numa cheia real que nunca tinha visto.\nNa semana quatro construímos o site e o boletim que se actualiza sozinho.\n\nA 14 de Novembro a plataforma ficou pública. Desde então melhoramo-la todas as semanas: três línguas, uma página para cada lugar, melhor no telemóvel e actualizações várias vezes por dia.\n\nSe perguntarem: Python, Google Earth Engine para o arquivo de satélite, scikit-learn e XGBoost para os modelos, GitHub para o código e para as corridas diárias, Streamlit para o site."},
        "arch": {"title": "Como funciona: a arquitectura",
                 "rowA": "Construído uma vez, no computador do projecto",
                 "a": [("20 anos de dados", "Imagens de satélite, chuva, caudal do rio"), ("Ensinar e testar", "O computador aprende com cheias passadas")],
                 "down": "modelos treinados",
                 "rowB": "Funciona sozinho, várias vezes por dia",
                 "b": [("Dados frescos", "Previsão do rio a 10 dias, chuva, novas imagens de satélite"), ("Modelos e regras", "Os nossos modelos treinados e regras de alerta simples"),
                       ("Boletim", "Nível de alerta, cor da água, conselhos"), ("Pessoas", "Site em qualquer telemóvel, 3 línguas, mensagem para os líderes comunitários")],
                 "end": "Feito com serviços gratuitos (GitHub, Streamlit, Copernicus, NASA): não custa nada a manter, e está tudo aberto no GitHub.",
                 "notes": "Cerca de 1 minuto e meio. Este é o slide a reter.\n\nO sistema tem duas partes.\n\nA parte de cima foi construída uma vez, no computador do projecto: juntámos vinte anos de dados e usámo-los para ensinar e testar o computador. O resultado é um conjunto de modelos treinados.\n\nA parte de baixo funciona sozinha, várias vezes por dia, em serviços gratuitos da internet, sem ninguém ligar um computador. Vai buscar dados frescos (a previsão do rio para os próximos dez dias, a chuva, novas imagens de satélite), passa-os pelos nossos modelos treinados e por regras de alerta simples, escreve um boletim e publica-o no site e numa mensagem curta que os líderes comunitários podem reencaminhar por WhatsApp ou SMS.\n\nNão custa nada a manter, e está tudo aberto no GitHub: o código, os modelos e a documentação.\n\nSe perguntarem: a parte diária corre no GitHub Actions de três em três horas, com um vigilante que a volta a lançar quando o GitHub se atrasa; o site corre no Streamlit Community Cloud; uma página leve no GitHub Pages é a reserva para ligações fracas; se faltarem dados frescos, a plataforma diz «previsão indisponível» e nunca mostra verde."},
        "learn": {"title": "Ensinar o computador a ver uma cheia",
                  "p": ["Como ensinar uma criança: mostrámos-lhe milhares de exemplos de «água» e «não água», de anos de imagens de satélite.",
                        "Aprendeu o padrão sozinho. Depois testámo-lo em partes da cheia de 2026 que nunca tinha visto."],
                  "big": "91%", "big_label": "da área alagada coincide com o mapa oficial de emergência europeu",
                  "labels": ["Imagem de radar, Janeiro de 2026", "O que o computador encontra"],
                  "legend": "vermelho: água da cheia · azul: o rio",
                  "alt": ["Imagem de satélite de radar de Janeiro de 2026, em que a água da cheia aparece a preto", "Mapa feito pelo modelo: água da cheia a vermelho, o rio a azul"],
                  "notes": "Cerca de 1 minuto e meio.\n\nComo é que um computador aprende a ver uma cheia? Como uma criança. Mostrámos-lhe milhares de pedacinhos de imagens de satélite, cada um com a etiqueta «água» ou «não água», tirados de vários anos do rio e de parte da cheia de 2026. O computador encontrou o padrão sozinho.\n\nAs cheias vêm com nuvens, por isso usamos um satélite de radar, que vê através das nuvens, de dia e de noite. À esquerda, a imagem de radar de Janeiro de 2026: a planície alagada aparece a preto. À direita, o que o nosso computador reconhece: a água da cheia a vermelho, o rio normal a azul.\n\nDepois, o teste honesto. O serviço europeu de emergência Copernicus fez o mapa oficial da cheia de Janeiro de 2026. Dividimo-lo em quadrados de 3 km, e cada quadrado foi verificado por um modelo que nunca o tinha visto. O nosso mapa coincide com o oficial em 91% da área alagada.\n\nSe perguntarem: Modelo B, um classificador XGBoost com nove variáveis do radar Sentinel-1; IoU 0,91 e F1 0,95, testado em blocos de 3 km que nunca viu, por isso o nome honesto do teste é «lugares novos da mesma cheia», não «uma cheia nova»; comparámos quatro algoritmos com uma regra fixada antes do teste. Um segundo modelo (terreno), que nunca viu a cheia de 2026, chega a ROC-AUC 0,96 nela."},
        "proof": {"title": "Teria avisado? Sim, cinco dias antes",
                  "lead": "Repetimos as nossas regras de alerta na cheia de Janeiro de 2026, dia a dia.",
                  "events": [("12 Jan", "O nosso alerta fica laranja"), ("14 Jan", "O nosso alerta fica vermelho"),
                             ("17 Jan", "Primeiro mapa oficial da cheia em Marracuene"), ("19 Jan", "O rio no ponto mais alto")],
                  "gap": "5 dias de aviso",
                  "end": "Repetido com o caudal que realmente aconteceu. Nesta época chuvosa guardamos cada previsão diária para medir a previsão real.",
                  "notes": "Cerca de 1 minuto e meio.\n\nA pergunta que qualquer financiador deve fazer: teria funcionado? Repetimos as nossas regras de alerta na cheia de Janeiro de 2026, dia a dia.\n\nA 12 de Janeiro o nosso alerta ficou laranja: preparem-se. A 14 de Janeiro ficou vermelho: cheia provável. A 17 de Janeiro o serviço europeu de emergência publicou o primeiro mapa com água da cheia em Marracuene. A 19 de Janeiro o rio chegou ao ponto mais alto.\n\nOu seja, as nossas regras teriam avisado cinco dias antes do primeiro mapa oficial da cheia.\n\nE somos honestos: esta repetição usa o caudal que realmente aconteceu. Uma previsão feita a 12 de Janeiro teria os seus próprios erros. Por isso, nesta época chuvosa, guardamos cada previsão diária, para medir a qualidade das previsões reais.\n\nSe perguntarem: o alerta compara os 51 cenários da previsão do rio do GloFAS com limites tirados de 25 anos de caudal (percentis 90, 97 e 99,5: 164, 376 e 970 m³/s); laranja ou vermelho quando metade dos cenários passa o limite; a chuva de sete dias na bacia, muito acima do normal da época, também sobe o nível."},
        "water": {"title": "A cor do rio, todos os dias",
                  "labels": ["Fotografia de satélite", "Mapa da cor"],
                  "p": ["O satélite mede quanta lama a água leva, da fronteira ao mar.",
                        "Cada dia é comparado com dez anos do mesmo rio: mais clara, habitual ou mais turva do que o habitual.",
                        "A nossa descoberta: a maré muda a cor todas as manhãs. Ao juntá-la, a previsão ficou mais de três vezes melhor."],
                  "warn": "A cor não é um teste para beber: a água do rio tem sempre de ser tratada.",
                  "cap": "5 de Novembro de 2026, de Marracuene ao mar (Sentinel-2).",
                  "alt": "Fotografia de satélite do rio de Marracuene ao mar e o mapa da cor: água muito turva em Marracuene, água clara na foz",
                  "notes": "Cerca de 1 minuto e meio.\n\nA segunda promessa é a água. A lama muda a cor da água, e o satélite mede essa cor em cada imagem limpa, da fronteira com a África do Sul até ao mar.\n\nUm número sozinho não diz nada às pessoas, por isso comparamos cada dia com dez anos do mesmo rio, na mesma época do ano: mais clara do que o habitual, habitual ou mais turva do que o habitual. À esquerda a fotografia, à direita o mapa da cor: água muito turva em Marracuene, água do mar limpa na foz.\n\nA nossa descoberta mais interessante: a maré. O satélite passa sempre à mesma hora, mas a maré a essa hora muda todos os dias, e com ela a cor do rio. Quando juntámos a maré, a nossa previsão da cor ficou mais de três vezes melhor.\n\nUma coisa que dizemos sempre: a cor mostra lama, não micróbios. A água do rio tem sempre de ser tratada antes de beber, e a plataforma dá conselhos simples para isso.\n\nSe perguntarem: índice de cor NDTI em 5 276 imagens, em nove troços do rio; dois satélites independentes concordam (r 0,85); o modelo de previsão explica 68% da variação com a maré, contra 19% sem ela; não há amostras de água no campo nesta fase, por isso a cor é um indicador relativo."},
        "today": {"title": "Onde estamos hoje e o que vem a seguir",
                  "tiles": [("14 Nov", "aberta a todos na internet"), ("Todos os dias", "actualiza-se sozinha, várias vezes por dia"),
                            ("0", "custo de manutenção: só serviços gratuitos"), ("3 · 84", "línguas · lugares com página própria")],
                  "next_title": "A seguir",
                  "next": ["Alertas no WhatsApp: prontos e testados, à espera da conta de empresa",
                           "Confirmar os nomes dos lugares com as comunidades",
                           "Medir as previsões reais nesta época chuvosa"],
                  "limits": "Limites, com honestidade: testado numa só cheia; ainda sem amostras de água recolhidas no terreno.",
                  "notes": "Cerca de 1 minuto e meio.\n\nOnde estamos hoje? A plataforma é pública desde 14 de Novembro. Actualiza-se sozinha várias vezes por dia. Não custa nada a manter. Fala português, inglês e francês, e cada um dos 84 lugares com nome no distrito tem a sua página.\n\nO que vem a seguir. Os alertas no WhatsApp estão feitos e testados com um número de teste; ficam activos logo que a conta WhatsApp Business estiver criada. Os nomes dos lugares vêm de mapas abertos e têm de ser confirmados com as comunidades. E nesta época chuvosa vamos medir a qualidade das previsões reais.\n\nDois limites, com honestidade: tudo o que diz respeito às cheias foi testado numa só cheia, e nesta fase não há amostras de água recolhidas no terreno, por isso a cor da água é um indicador, não uma medição de laboratório.\n\nSe perguntarem: o código, os modelos, os notebooks, os dois workshops e uma documentação em inglês estão públicos no GitHub (github.com/EzequiasMiocha/ete-platform)."},
        "demo": {"title": "Demonstração ao vivo", "url": "ete-platform.streamlit.app",
                 "route_title": "O que vou mostrar",
                 "route": ["A página inicial: o alerta de hoje e a cor do rio", "A água: o que fazer com ela, as próximas semanas",
                           "As cheias: os próximos 10 dias e onde a água chega primeiro", "Um lugar: Machubo, visto do espaço", "O projecto: até onde confiar"],
                 "git": "Está tudo aberto: github.com/EzequiasMiocha/ete-platform",
                 "thanks": "Obrigado", "alt": "Código QR que abre https://ete-platform.streamlit.app",
                 "notes": "Demonstração ao vivo, cerca de 5 a 8 minutos. Abrir https://ete-platform.streamlit.app uns minutos antes: o alojamento gratuito pode precisar de um minuto para acordar. Ter a página leve (ezequiasmiocha.github.io/ete-platform) pronta como reserva.\n\n1. Início: a data do boletim, o nível de hoje e o que fazer, a cor do rio (arrastar a barra entre a fotografia e o mapa da cor), os próximos dez dias.\n2. Qualidade da água: os conselhos para um grupo escolhido, as próximas semanas.\n3. Cheias: os dez dias, onde a água chega primeiro, a cheia de 2026 vista do espaço.\n4. Escrever Machubo na barra de pesquisa: a página de um lugar, com as imagens de satélite antes e durante a cheia.\n5. O projecto: até onde confiar.\n\nTerminar a convidar perguntas e a mostrar o código QR, para as pessoas abrirem a plataforma no telemóvel."},
    },
}


def footer(slide, lang, n):
    text(slide, L, 7.0, 8, 0.3, [T[lang]["footer"]], size=12, color=MUTED, name="Footer")
    text(slide, W - L - 1.5, 7.0, 1.5, 0.3, [f"{n} / 10"], size=12, color=MUTED, align=PP_ALIGN.RIGHT, name="Slide number")


def arrow(slide, x, y, w, h, kind=MSO_SHAPE.RIGHT_ARROW, name="Arrow"):
    return rect(slide, x, y, w, h, fill=CRIMSON, shape=kind, name=name)


# ----------------------------------------------------------------------------- slides
def s_cover(prs, lang):
    c = T[lang]["cover"]
    s = prs.slides.add_slide(prs.slide_layouts[6])
    text(s, L, 1.55, 8.0, 0.4, [c["kicker"]], size=16, color=MUTED)
    text(s, L, 2.05, 8.0, 1.0, [c["title"]], size=60, color=INK, bold=True, name="Title")
    text(s, L, 3.05, 8.0, 0.6, [c["sub"]], size=30, color=CRIMSON)
    rect(s, L, 3.85, 1.0, 0.06, fill=CRIMSON, name="Rule")
    text(s, L, 4.15, 7.6, 1.0, [c["desc"]], size=18, color=BODY, line=1.15)
    text(s, L, 5.45, 7.6, 0.7, [c["who"]], size=15, color=MUTED, line=1.15)
    picture(s, IMG / "logo_ete.jpg", 9.05, 1.75, w=3.6, name="ETE logo", alt=c["alt"])
    notes(s, c["notes"])


def s_why(prs, lang):
    c = T[lang]["why"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    text(s, L, 1.8, 5.3, 4.6, c["points"], size=21, color=BODY, space_after=22, bullets=True, line=1.1)
    ph, pw = 4.65, 4.65 * 900 / 1359
    x0 = W - L - (2 * pw + 0.2)
    for i, (img, lab) in enumerate(zip(("foto_antes.jpg", "foto_cheia.jpg"), c["labels"])):
        x = x0 + i * (pw + 0.2)
        text(s, x, 1.6, pw, 0.32, [lab], size=15, color=INK, bold=True, align=PP_ALIGN.CENTER)
        picture(s, IMG / img, x, 1.98, h=ph, name=f"Photo {i + 1}", alt=c["alt"][i])
    text(s, x0, 6.68, 2 * pw + 0.2, 0.28, [c["cap"]], size=12, color=MUTED, align=PP_ALIGN.CENTER)
    footer(s, lang, 2)
    notes(s, c["notes"])


def s_idea(prs, lang):
    c = T[lang]["idea"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    lw = 6.3
    text(s, L, 1.65, lw, 1.05, [c["lead"]], size=20, color=BODY, line=1.1)
    for i, (n, q, d) in enumerate(c["q"]):
        y = 2.95 + i * 1.5
        rect(s, L, y, lw, 1.32, fill=TINT, name=f"Question {n}")
        text(s, L + 0.25, y + 0.15, 0.5, 0.6, [n], size=34, color=CRIMSON, bold=True)
        text(s, L + 0.85, y + 0.17, lw - 1.1, 0.45, [q], size=21, color=INK, bold=True)
        text(s, L + 0.85, y + 0.67, lw - 1.1, 0.6, [d], size=16, color=BODY, line=1.05)
    text(s, L, 6.08, lw, 0.45, [c["end"]], size=20, color=CRIMSON, bold=True)
    pw = 5.45
    px = W - L - pw
    pic = picture(s, IMG / f"inicio_{lang}.jpg", px, 1.75, w=pw, name="Platform home page", alt=c["alt"])
    pic.line.color.rgb = LINE
    pic.line.width = Pt(0.75)
    text(s, px, 1.75 + pic.height / 914400 + 0.1, pw, 0.3, [c["cap"]], size=12, color=MUTED)
    footer(s, lang, 3)
    notes(s, c["notes"])


def s_steps(prs, lang):
    c = T[lang]["steps"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    n = len(c["items"])
    colw = CW / n
    ly = 2.95                                                   # the timeline
    rect(s, L + colw / 2, ly - 0.015, CW - colw, 0.03, fill=INK, name="Timeline")
    for i, (when, head, body) in enumerate(c["items"]):
        cx = L + colw * (i + 0.5)
        text(s, cx - colw / 2 + 0.05, 2.0, colw - 0.1, 0.65, [when], size=16, color=CRIMSON, bold=True, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.BOTTOM, line=1.0)
        d = 0.62
        circ = rect(s, cx - d / 2, ly - d / 2, d, d, fill=CRIMSON if i < n - 1 else INK, shape=MSO_SHAPE.OVAL, name=f"Step {i + 1}")
        tf = circ.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(i + 1)
        B.style_run(r, 20, WHITE, bold=True)
        text(s, cx - colw / 2 + 0.08, 3.5, colw - 0.16, 0.45, [head], size=19, color=INK, bold=True, align=PP_ALIGN.CENTER, line=1.0)
        text(s, cx - colw / 2 + 0.08, 4.0, colw - 0.16, 1.6, [body], size=15, color=BODY, align=PP_ALIGN.CENTER, line=1.08)
    text(s, L, 5.95, CW, 0.45, [c["end"]], size=18, color=MUTED, align=PP_ALIGN.CENTER)
    footer(s, lang, 4)
    notes(s, c["notes"])


def box(s, x, y, w, h, head, body, name):
    rect(s, x, y, w, h, fill=WHITE, line=INK, line_w=1.25, name=name)
    text(s, x + 0.15, y + 0.12, w - 0.3, 0.4, [head], size=17, color=INK, bold=True, line=1.0)
    text(s, x + 0.15, y + 0.55, w - 0.3, h - 0.6, [body], size=14, color=BODY, line=1.05)


def s_arch(prs, lang):
    c = T[lang]["arch"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    gap = 0.45
    colw = (CW - 3 * gap) / 4
    xs = [L + i * (colw + gap) for i in range(4)]
    # band A: built once
    rect(s, L - 0.15, 1.55, CW + 0.3, 1.85, fill=TINT, name="Built once")
    text(s, L, 1.62, CW, 0.32, [c["rowA"]], size=15, color=CRIMSON, bold=True)
    for i, (head, body) in enumerate(c["a"]):
        box(s, xs[i], 2.0, colw, 1.22, head, body, f"Built once {i + 1}")
    arrow(s, xs[0] + colw + 0.06, 2.0 + 0.61 - 0.13, gap - 0.12, 0.26, name="Arrow A")
    # down to the models of band B
    ax = xs[1] + colw / 2
    arrow(s, ax - 0.15, 3.25, 0.3, 0.72, kind=MSO_SHAPE.DOWN_ARROW, name="Trained models")
    text(s, ax + 0.25, 3.43, 3.0, 0.32, [c["down"]], size=14, color=CRIMSON, bold=True)
    # band B: every day
    rect(s, L - 0.15, 4.0, CW + 0.3, 2.15, fill=TINT, name="Every day")
    for i, (head, body) in enumerate(c["b"]):
        box(s, xs[i], 4.12, colw, 1.5, head, body, f"Every day {i + 1}")
        if i < 3:
            arrow(s, xs[i] + colw + 0.06, 4.12 + 0.75 - 0.13, gap - 0.12, 0.26, name=f"Arrow B{i + 1}")
    text(s, L, 5.72, CW, 0.32, [c["rowB"]], size=15, color=CRIMSON, bold=True)
    text(s, L, 6.35, CW, 0.5, [c["end"]], size=15, color=INK, line=1.05)
    footer(s, lang, 5)
    notes(s, c["notes"])


def s_learn(prs, lang):
    c = T[lang]["learn"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    lw = 4.7                                                # text column; the images start right of it
    text(s, L, 1.7, lw, 2.75, c["p"], size=19, color=BODY, space_after=14, line=1.1)
    rect(s, L, 4.55, lw, 1.85, fill=TINT, name="Result")
    text(s, L + 0.3, 4.6, lw - 0.6, 0.95, [c["big"]], size=54, color=CRIMSON, bold=True)
    text(s, L + 0.3, 5.55, lw - 0.6, 0.8, [c["big_label"]], size=17, color=INK, line=1.05)
    gap = 0.25
    x0 = L + lw + 0.45
    iw = (W - L - x0 - gap) / 2
    ih = iw * 901 / 827
    for i, (img, lab) in enumerate(zip(("radar_cheia.jpg", "modelo_cheia.jpg"), c["labels"])):
        x = x0 + i * (iw + gap)
        text(s, x, 1.75, iw, 0.32, [lab], size=15, color=INK, bold=True, align=PP_ALIGN.CENTER)
        picture(s, IMG / img, x, 2.13, h=ih, name=f"Radar {i + 1}", alt=c["alt"][i])
    text(s, x0 + iw + gap, 2.13 + ih + 0.1, iw, 0.3, [c["legend"]], size=13, color=MUTED, align=PP_ALIGN.CENTER)
    footer(s, lang, 6)
    notes(s, c["notes"])


def s_proof(prs, lang):
    c = T[lang]["proof"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    text(s, L, 1.65, CW, 0.45, [c["lead"]], size=20, color=BODY)
    x_start, x_end = L + 1.5, W - L - 1.5                   # 12 to 19 January
    day0, day1 = 12, 19
    xpos = lambda d: x_start + (d - day0) / (day1 - day0) * (x_end - x_start)
    ly = 4.05
    rect(s, x_start - 0.9, ly - 0.015, x_end - x_start + 1.8, 0.03, fill=INK, name="Date line")
    colours = [B.ORANGE, B.RED, INK, INK]
    for i, ((date, what), col) in enumerate(zip(c["events"], colours)):
        d = int(date.split()[0])
        cx = xpos(d)
        dia = 0.42
        rect(s, cx - dia / 2, ly - dia / 2, dia, dia, fill=col, shape=MSO_SHAPE.OVAL, name=f"Event {i + 1}")
        text(s, cx - 1.2, ly + 0.32, 2.4, 0.4, [date], size=19, color=INK, bold=True, align=PP_ALIGN.CENTER)
        text(s, cx - 1.25, ly + 0.75, 2.5, 1.0, [what], size=16, color=BODY, align=PP_ALIGN.CENTER, line=1.05)
    # the five days between the orange alert and the first official map
    x12, x17 = xpos(12), xpos(17)
    rect(s, x12, 3.25, x17 - x12, 0.05, fill=CRIMSON, name="Five days")
    rect(s, x12 - 0.025, 3.1, 0.05, 0.35, fill=CRIMSON, name="Tick 12")
    rect(s, x17 - 0.025, 3.1, 0.05, 0.35, fill=CRIMSON, name="Tick 17")
    text(s, x12, 2.45, x17 - x12, 0.6, [c["gap"]], size=26, color=CRIMSON, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)
    text(s, L, 6.2, CW, 0.6, [c["end"]], size=16, color=MUTED, align=PP_ALIGN.CENTER, line=1.05)
    footer(s, lang, 7)
    notes(s, c["notes"])


def s_water(prs, lang):
    c = T[lang]["water"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    ih = 4.6
    iw = ih * 1170 / 1036
    for i, lab in enumerate(c["labels"]):
        text(s, L + i * iw / 2, 1.62, iw / 2, 0.32, [lab], size=15, color=INK, bold=True, align=PP_ALIGN.CENTER)
    picture(s, IMG / "cor_foto_e_mapa.jpg", L, 2.0, h=ih, name="Water colour", alt=c["alt"])
    text(s, L, 6.66, iw, 0.28, [c["cap"]], size=12, color=MUTED)
    x2 = L + iw + 0.5
    w2 = W - L - x2
    text(s, x2, 1.75, w2, 3.4, c["p"], size=19, color=BODY, space_after=16, bullets=True, line=1.1)
    rect(s, x2, 5.25, w2, 1.2, fill=TINT, name="Warning")
    text(s, x2 + 0.3, 5.25, w2 - 0.6, 1.2, [c["warn"]], size=18, color=CRIMSON, bold=True, anchor=MSO_ANCHOR.MIDDLE, line=1.05)
    footer(s, lang, 8)
    notes(s, c["notes"])


def s_today(prs, lang):
    c = T[lang]["today"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    tw, th, g = 3.3, 2.0, 0.3
    for i, (num, lab) in enumerate(c["tiles"]):
        x = L + (i % 2) * (tw + g)
        y = 1.7 + (i // 2) * (th + g)
        rect(s, x, y, tw, th, fill=TINT, name=f"Figure {i + 1}")
        text(s, x + 0.25, y + 0.2, tw - 0.5, 0.75, [num], size=34, color=CRIMSON, bold=True)
        text(s, x + 0.25, y + 1.0, tw - 0.5, 0.95, [lab], size=16, color=BODY, line=1.05)
    x2 = L + 2 * tw + g + 0.6
    w2 = W - L - x2
    text(s, x2, 1.7, w2, 0.45, [c["next_title"]], size=24, color=INK, bold=True)
    text(s, x2, 2.3, w2, 3.0, c["next"], size=19, color=BODY, space_after=16, bullets=True, line=1.1)
    text(s, x2, 5.35, w2, 0.9, [c["limits"]], size=15, color=MUTED, line=1.1)
    footer(s, lang, 9)
    notes(s, c["notes"])


def s_demo(prs, lang):
    c = T[lang]["demo"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    text(s, L, 1.75, 8.3, 0.8, [c["url"]], size=40, color=CRIMSON, bold=True)
    text(s, L, 2.75, 8.0, 0.4, [c["route_title"]], size=20, color=INK, bold=True)
    paras = [[(f"{i + 1}   ", {"bold": True, "color": CRIMSON}), (step, {})] for i, step in enumerate(c["route"])]
    text(s, L, 3.25, 8.4, 2.9, paras, size=19, color=BODY, space_after=9, line=1.05)
    text(s, L, 6.2, 8.4, 0.4, [c["git"]], size=15, color=MUTED)
    picture(s, IMG / "qr_plataforma.png", 9.55, 1.8, w=3.0, name="QR code", alt=c["alt"])
    text(s, 9.55, 4.95, 3.0, 0.4, [c["url"]], size=13, color=MUTED, align=PP_ALIGN.CENTER)
    text(s, 9.55, 5.5, 3.0, 0.7, [c["thanks"]], size=30, color=INK, bold=True, align=PP_ALIGN.CENTER)
    footer(s, lang, 10)
    notes(s, c["notes"])


def build(lang):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    B.set_theme_fonts(prs)
    for make in (s_cover, s_why, s_idea, s_steps, s_arch, s_learn, s_proof, s_water, s_today, s_demo):
        make(prs, lang)
    cp = prs.core_properties
    cp.title = "Eyes to Earth: " + T[lang]["cover"]["sub"]
    cp.author = "ETE project"
    cp.created = cp.modified = datetime(2026, 12, 18)
    out = OUT / f"ETE_apresentacao_{lang.upper()}.pptx"
    prs.save(out)
    print(out.relative_to(ROOT), f"{out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for lang in ("en", "pt"):
        build(lang)
