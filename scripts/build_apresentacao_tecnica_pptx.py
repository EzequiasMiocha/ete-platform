"""Apresentação técnica do ETE, de ponta a ponta, em PowerPoint: duas versões (inglês e português), 10 slides.

    PYTHONPATH=<pasta com python-pptx> .venv/bin/python scripts/build_apresentacao_tecnica_pptx.py

Precisa de python-pptx (e lxml), que não estão no ambiente do projecto: instalar numa pasta à parte com
    .venv/bin/pip install --target <pasta> python-pptx qrcode        (cerca de 6 MB, uma vez)
Lê as imagens de reports/apresentacao/apresentacao_tecnica/imagens/ e escreve
reports/apresentacao/apresentacao_tecnica/ETE_apresentacao_tecnica_{EN,PT}.pptx.
Estilo: fundo branco, Times New Roman, preto e carmim, sem azul (só a água nos mapas), notas do orador em todos os
slides. O último slide é a demonstração ao vivo da plataforma.
"""

import re
from datetime import datetime
from pathlib import Path

import pandas as pd
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import (XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION,
                             XL_TICK_MARK)
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "apresentacao" / "apresentacao_tecnica"
IMG = OUT / "imagens"
SERIES = ROOT / "deploy" / "ete-plataforma" / "plataforma" / "dados" / "series" / "alertas_historicos.csv"

FONT = "Times New Roman"
INK = RGBColor(0x1A, 0x1A, 0x1A)
BODY = RGBColor(0x33, 0x33, 0x33)
MUTED = RGBColor(0x5E, 0x5E, 0x5E)
CRIMSON = RGBColor(0x8C, 0x1D, 0x2C)
LINE = RGBColor(0xBF, 0xBF, 0xBF)
TINT = RGBColor(0xF4, 0xF2, 0xF2)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK_BAR = RGBColor(0x4A, 0x4A, 0x4A)
YELLOW, ORANGE, RED = RGBColor(0xE8, 0xB9, 0x0E), RGBColor(0xE6, 0x7E, 0x22), RGBColor(0xC0, 0x39, 0x2B)
W, H = 13.333, 7.5
L, CW = 0.6, 13.333 - 1.2              # left margin and content width (inches)


# ----------------------------------------------------------------------------- texts
T = {
    "en": {
        "footer": "Eyes to Earth · Technical presentation",
        "alt": {"logo": "Eyes to Earth logo: a satellite watching a water drop over the Earth",
                "flood": "Sentinel-2 images of Marracuene in the dry season and during the January 2026 flood, and the water detected",
                "radar": "Sentinel-1 radar of October 2025 and January 2026, where flood water looks black, and the Model B map of usual water and flood water",
                "colour": "Satellite photograph of the river from Marracuene to the mouth and the water-colour map: very muddy water at Marracuene, clear water at the estuary",
                "home": "Home page of the Eyes to Earth platform with today's alert level",
                "qr": "QR code that opens https://ete-platform.streamlit.app"},
        "cover": {"kicker": "Technical presentation · 18 December 2026", "title": "Eyes to Earth", "sub": "How we built it, end to end",
                  "desc": "Machine learning and satellite data for water-quality monitoring and flood alerts on the Incomati River, Marracuene, Mozambique",
                  "who": "Ezequias Miocha, Technical Lead · ETE project, funded by the IAU Office of Astronomy for Development",
                  "notes": "About 30 seconds.\n\nGood morning. Today I will show how Eyes to Earth was built, from the first satellite download to a public platform that updates itself several times a day. Nine slides on the technical work, then I will show the platform live.\n\nEverything I mention is open: the code, the models, the notebooks and the documentation are on GitHub."},
        "problem": {"title": "The problem and our two goals",
                    "points": ["No public water-quality station in the whole Incomati basin.",
                               "Floods are decided upstream, in South Africa and Eswatini.",
                               "January 2026: 239 km² flooded, a third of the district, 1,935 buildings."],
                    "goals": [("Goal 1", "How is the river water today?", "The colour of the river seen by satellite, every day."),
                              ("Goal 2", "Will the river flood in the next 10 days?", "A green, yellow, orange or red alert, and where the water arrives first.")],
                    "cap": "Figure 1. Sentinel-2, 23 Oct 2025 (dry) and 24 Jan 2026 (flood), and the water detected. Source: ESA Copernicus; ETE.",
                    "notes": "About 1 minute 30.\n\nThe Incomati rises in South Africa, crosses Eswatini and reaches the sea next to Marracuene. Its basin is 66 times the size of the district, so floods are decided far upstream.\n\nThere is no public water-quality station anywhere in the basin (the UN GEMStat archive has none), yet families, farmers and fishers use this water every day.\n\nThe January 2026 flood shows what is at stake: on 19 January the river carried about 2,990 m³/s, the highest flow since 2006 in our record; 239 km² of the district were under water, with 1,935 buildings and 46 km² of farmland.\n\nSo the project has two goals, and every technical choice serves one of them: the colour of the river every day, and a ten-day flood alert."},
        "pipeline": {"title": "The pipeline, end to end",
                     "steps": [("Data", "20 years, 43 GB: satellites, rain, river flow"),
                               ("Processing", "One grid, indices, features, labels"),
                               ("Models", "Radar water, terrain, river flow, water colour"),
                               ("Daily forecast", "51 river scenarios, alert rules, bulletin"),
                               ("Platform", "Website in 3 languages, light page, WhatsApp")],
                     "tools_label": "Built with",
                     "tools": "Google Earth Engine · Python (pandas, rasterio, scikit-learn, XGBoost) · GitHub Actions · Streamlit Community Cloud · Open-Meteo",
                     "when": "Built in four planned weeks · public since 14 November 2026",
                     "notes": "About 1 minute 30.\n\nThis is the whole system in one line.\n\nOne, data: twenty years of open satellite, rain and river data, about 43 GB, downloaded from Google Earth Engine and Copernicus.\nTwo, processing: everything on one common grid, water indices, terrain, rain indicators, and the labels to train and test the models.\nThree, models: water seen by radar, terrain susceptibility, our own river-flow model and the water-colour model.\nFour, the daily forecast: 51 river scenarios every day go through transparent alert rules and become a bulletin.\nFive, the platform: a website in Portuguese, English and French, a light page for weak connections, and WhatsApp alerts.\n\nIt was built in four planned weeks, one job per week, and it has been public since 14 November."},
        "data": {"title": "Data: twenty years of open data on one grid",
                 "head": ["Source", "What it gives us", "Pixel", "Period"],
                 "rows": [["Sentinel-2, Landsat", "Water colour, flood photographs", "10–30 m", "2006–2026"],
                          ["Sentinel-1 radar", "Water under the clouds", "10 m", "2015–2026"],
                          ["GloFAS (Copernicus)", "River flow, 51-scenario forecast", "~5 km", "1997–2026"],
                          ["CHIRPS, ERA5", "Rain and soil over the basin", "5–9 km", "2006–2026"],
                          ["Copernicus EMS", "The official 2026 flood map, our test", "—", "Jan 2026"]],
                 "big": "43 GB", "big_label": "of open data, 2006–2026; the website reads only 11 MB",
                 "dec_title": "Decisions we measured",
                 "decisions": ["One grid for everything: UTM 36S, 10 m nested in 30 m.",
                               "Radar: the darkest moment of the month keeps short floods (AUC 0.75 → 0.97).",
                               "Nothing is gap-filled: an empty month stays empty."],
                 "notes": "About 1 minute 30.\n\nEverything is open data that anyone can download today, without asking any institution: that was a design rule, so the service never depends on a request being answered.\n\nOptical satellites give the colour of the water and photographs of floods; the Sentinel-1 radar sees water through clouds; there is no public river gauge at Marracuene, so the flow comes from GloFAS, the global flood model of Copernicus, which also gives 51 forecast scenarios every day. The official Copernicus emergency map of the January 2026 flood became our independent test.\n\nThree decisions came from measuring, not assuming. One common grid, so pixels line up. For radar we keep the darkest moment of each month, because a monthly median erases a flood that lasts a few days: on the 2026 flood this took the detection from AUC 0.75 to 0.97. And we never fill gaps.\n\n43 GB in total; the website itself reads a package of about 11 MB."},
        "models": {"title": "Flood models: seeing water through the clouds",
                   "labels": ["October 2025 · dry", "January 2026 · flood", "Model B · January 2026"],
                   "legend": "Radar: water looks black. Model B: blue = usual water, red = flood water. Outline: Marracuene district.",
                   "cols": [("Model B · radar water", "XGBoost on 9 radar features. IoU 0.91, F1 0.95 against the Copernicus EMS map, tested by 3 km blocks."),
                            ("Model A · terrain", "Where the terrain favours flooding: ROC-AUC 0.96 on the 2026 flood, which it never saw."),
                            ("Fair comparison", "4 algorithms (logistic regression, Random Forest, HistGB, XGBoost), chosen by a rule fixed before the test.")],
                   "notes": "About 1 minute 30.\n\nFloods come with clouds, so we read the radar. Calm water reflects the radar away from the satellite and looks black: compare October, dry, with January, when the whole floodplain turned black.\n\nModel B is an XGBoost classifier on nine radar features. Against the official Copernicus emergency map it reaches IoU 0.91 and F1 0.95. Because part of that event had to be used for training, we tested it on 3 km blocks it never saw.\n\nModel A learns where the terrain favours flooding, from height above the river, slope and distances to water. It never saw the 2026 flood and still finds where the water went, with ROC-AUC 0.96.\n\nFor both we compared four algorithms with a selection rule written before the test. The three tree ensembles were almost tied; logistic regression was clearly worse.\n\nLimit to say aloud: in built-up areas and wet fields the radar can mistake ground for water, so public warning zones come from the official flood map, not from Model B."},
        "alerts": {"title": "Flood alerts: would it have warned us?",
                   "points": ["Every day: 51 river-flow scenarios from GloFAS, 10 days ahead.",
                              "Limits: 90th, 97th and 99.5th percentiles of 25 years of flow (164, 376, 970 m³/s).",
                              "Orange or red when half the scenarios cross; rain counts up to 7 days."],
                   "big": "5 days", "big_label": "of warning: orange on 12 January, first flood map on 17 January",
                   "series": ["River flow (m³/s)", "Yellow limit", "Orange limit", "Red limit"],
                   "lab12": "12 Jan: first orange", "lab17": "17 Jan: first flood map",
                   "cap": "Figure 2. The alert rules replayed on January 2026 (GloFAS reanalysis; replay limits 135 / 308 / 589 m³/s from 2006–2021). Source: Copernicus GloFAS and EMS; ETE.",
                   "notes": "About 1 minute 30.\n\nThe alert level is deliberately not a black box: an alert must be explainable in one sentence.\n\nEvery day GloFAS gives 51 possible futures of the river. The limits are the 90th, 97th and 99.5th percentiles of 25 years of daily flow, 1997 to 2021; the years 2022 to 2026 were kept aside to test them. A day is orange or red when at least half of the scenarios cross the limit; heavy rain over the basin can also raise the level in the first seven days.\n\nThe chart replays the rules on the January 2026 flood: orange on 12 January, five days before the first official map with flood water at Marracuene, and twelve days before the largest extent.\n\nHonest note: this replay uses the flow that happened. The skill of the real ten-day forecast is being measured this rainy season, from the archive we keep of every daily run. And if the data are missing or old, the platform says \"forecast unavailable\": it never shows green for lack of data."},
        "water": {"title": "Water quality: the tide was the missing clue",
                  "point": "Colour index NDTI measured on 5,276 images in 9 river sections; Sentinel-2 and Landsat agree on the same day (r 0.85).",
                  "big": "R² 0.19 → 0.68", "big_label": "how much of the morning colour the model explains, without and with the tide",
                  "chart_title": "Mornings muddier than usual at Marracuene",
                  "cats": ["Low tide", "Mid tide", "High tide"],
                  "cap": "Figure 3. 5 Nov 2026: satellite photograph and colour map. Chart: Sentinel-2 mornings 2017–2026; tide from 22 constituents fitted to Maputo Bay. Source: ESA; ETE.",
                  "notes": "About 1 minute 30. The most interesting scientific moment of the project.\n\nWe measure the colour of the water, which says how much mud it carries, on every clear image: 5,276 images in nine sections from the border to the mouth. Two independent satellites agree on the same day (correlation 0.85), our main check, since there is no field station.\n\nFlow, rain and season alone could not predict the colour of a given morning: R² 0.19. Then we noticed the satellite always passes at about 09:30, while the tide at that hour changes every day. There is no open tide gauge at the mouth, so we computed the tide ourselves: 22 constituents fitted to almost four years of sea level of Maputo Bay. With the tide and the latest measurement the model explains 0.68. At Marracuene, almost half the low-tide mornings are muddier than usual, against 8% at high tide.\n\nThis lets the platform forecast the colour for the coming mornings and up to 30 days. And we are clear: colour is not drinking safety; river water must always be treated."},
        "production": {"title": "Production: it runs by itself",
                       "tiles": [("every 3 h", "bulletin scheduled on GitHub Actions; a watchdog relaunches it when late"),
                                 ("0 USD", "a month: GitHub and Streamlit Community Cloud are free"),
                                 ("11 MB", "data package read by the website, out of 43 GB"),
                                 ("84", "places with their own page, in 3 languages")],
                       "line": "Never green without fresh data · tests on every change · everything open on GitHub, with documentation in English",
                       "cap": "Figure 4. Home page, English version.",
                       "notes": "About 1 minute 30.\n\nNobody needs to switch on a computer. GitHub Actions fetches the forecast, computes the alerts and the water-colour outlook, writes the bulletin and commits it; Streamlit Community Cloud serves the website from the same repository; GitHub Pages serves a light page for weak connections.\n\nThe bulletin is scheduled every three hours. GitHub often runs scheduled jobs late, so a watchdog checks every four hours and relaunches it when the bulletin is old; in practice there are several new bulletins a day.\n\nIt costs nothing to run. The website reads an 11 MB package, not the 43 GB. Every place in the district (84 names from open maps) has its own page, in Portuguese, English and French.\n\nSafety and quality: the platform never shows green without fresh data, automatic tests run on every change, and the code, models, notebooks, workshops and an English documentation are open on GitHub."},
        "limits": {"title": "What is proven, what is not yet, what comes next",
                   "cols": [("Proven", ["Orange 5 days before the 2026 flood map", "Radar map matches Copernicus (IoU 0.91)", "Two satellites agree on the colour (r 0.85)"]),
                            ("Not yet", ["Tested on one flood only", "Real forecast skill: measured this rainy season", "Colour is relative: no field samples"]),
                            ("Next", ["WhatsApp alerts: built and tested, waiting for the Meta account", "Confirm the 84 place names with communities", "Daily satellite images on GitHub (Earth Engine key)"])],
                   "notes": "About 1 minute 30.\n\nA warning service is only worth the trust it deserves, so we are as clear about limits as about results.\n\nProven: replayed on observed data, the rules turned orange five days before the first flood map; the radar map matches the official Copernicus map; two satellites agree on the colour of the water.\n\nNot yet: everything about floods was tested on one event; the skill of the real ten-day forecast will be measured over this rainy season from our archive; and the colour is a relative indicator, because there are no field measurements in this phase.\n\nNext: the WhatsApp alerts are built and tested with the Meta test number and wait for the Meta Business account and the database; the 84 place names must be confirmed with the communities; and a service-account key for Earth Engine will let GitHub refresh the satellite images every day."},
        "demo": {"title": "Live demonstration", "url": "ete-platform.streamlit.app",
                 "route_title": "What I will show",
                 "route": ["Home: today’s alert and the colour of the river", "Water quality: map, advice, the coming weeks",
                           "Floods: 10 days, warning zones, radar month by month", "A place: Machubo", "The project: models and tests"],
                 "git": "Code, models and documentation: github.com/EzequiasMiocha/ete-platform",
                 "thanks": "Thank you",
                 "notes": "Live demonstration, about 5 to 8 minutes. Open https://ete-platform.streamlit.app before the talk: the free host may need a minute to wake up. Keep the light page (ezequiasmiocha.github.io/ete-platform) ready as a backup, and switch to English with EN at the top.\n\n1. Home: the date of the bulletin at the top, today's alert level and what to do, the colour of the river with the slider between the satellite photograph and the colour map, the next ten days with the arrows.\n2. Water quality: the five colour steps, the advice for a chosen group, the forecast for the coming weeks, a past month.\n3. Floods: the ten-day chart with the 51 scenarios, where the water arrives first, the 2026 flood from space, the radar month by month, twenty years of alerts.\n4. Type Machubo in the search bar: the page of one place, with its three answers and its satellite pictures.\n5. The project: the machine-learning models with their tests, and how far to trust them.\n\nClose by inviting questions, and show the QR code so people can open the platform on their phones."},
    },
    "pt": {
        "footer": "Eyes to Earth · Apresentação técnica",
        "alt": {"logo": "Logótipo do Eyes to Earth: um satélite a observar uma gota de água sobre a Terra",
                "flood": "Imagens Sentinel-2 de Marracuene na época seca e durante a cheia de Janeiro de 2026, e a água detectada",
                "radar": "Radar Sentinel-1 de Outubro de 2025 e de Janeiro de 2026, onde a água da cheia aparece a preto, e o mapa do Modelo B com a água habitual e a água da cheia",
                "colour": "Fotografia de satélite do rio de Marracuene à foz e mapa da cor da água: água muito turva em Marracuene, água clara no estuário",
                "home": "Página inicial da plataforma Eyes to Earth com o nível de alerta de hoje",
                "qr": "Código QR que abre https://ete-platform.streamlit.app"},
        "cover": {"kicker": "Apresentação técnica · 18 de Dezembro de 2026", "title": "Eyes to Earth", "sub": "Como construímos, de ponta a ponta",
                  "desc": "Machine learning e dados de satélite para monitorizar a qualidade da água e avisar das cheias no rio Incomáti, Marracuene, Moçambique",
                  "who": "Ezequias Miocha, responsável técnico · Projecto ETE, financiado pelo IAU Office of Astronomy for Development",
                  "notes": "Cerca de 30 segundos.\n\nBom dia. Hoje vou mostrar como o Eyes to Earth foi construído, desde o primeiro download de satélite até uma plataforma pública que se actualiza sozinha várias vezes por dia. São nove slides sobre o trabalho técnico e, no fim, mostro a plataforma ao vivo.\n\nTudo o que vou referir está aberto: o código, os modelos, os notebooks e a documentação estão no GitHub."},
        "problem": {"title": "O problema e os nossos dois objectivos",
                    "points": ["Não há nenhuma estação pública de qualidade da água em toda a bacia do Incomáti.",
                               "As cheias decidem-se a montante, na África do Sul e em Essuatíni.",
                               "Janeiro de 2026: 239 km² alagados, um terço do distrito, 1 935 edifícios."],
                    "goals": [("Objectivo 1", "Como está a água do rio hoje?", "A cor do rio vista por satélite, todos os dias."),
                              ("Objectivo 2", "O rio vai alagar nos próximos 10 dias?", "Um alerta verde, amarelo, laranja ou vermelho, e onde a água chega primeiro.")],
                    "cap": "Figura 1. Sentinel-2, 23 Out 2025 (seco) e 24 Jan 2026 (cheia), e a água detectada. Fonte: ESA Copernicus; ETE.",
                    "notes": "Cerca de 1 minuto e meio.\n\nO Incomáti nasce na África do Sul, atravessa Essuatíni e chega ao mar ao lado de Marracuene. A bacia é 66 vezes maior do que o distrito: as cheias decidem-se muito a montante.\n\nNão há nenhuma estação pública de qualidade da água em toda a bacia (o arquivo GEMStat das Nações Unidas não tem nenhuma), e no entanto famílias, agricultores e pescadores usam esta água todos os dias.\n\nA cheia de Janeiro de 2026 mostra o que está em jogo: a 19 de Janeiro o rio levava cerca de 2 990 m³/s, o maior caudal desde 2006 no nosso registo; 239 km² do distrito ficaram debaixo de água, com 1 935 edifícios e 46 km² de terras agrícolas.\n\nPor isso o projecto tem dois objectivos, e cada escolha técnica serve um deles: a cor do rio todos os dias e um alerta de cheia a dez dias."},
        "pipeline": {"title": "A cadeia completa, de ponta a ponta",
                     "steps": [("Dados", "20 anos, 43 GB: satélites, chuva, caudal"),
                               ("Processamento", "Uma grelha, índices, variáveis, rótulos"),
                               ("Modelos", "Água por radar, terreno, caudal, cor da água"),
                               ("Previsão diária", "51 cenários do rio, regras de alerta, boletim"),
                               ("Plataforma", "Site em 3 línguas, página leve, WhatsApp")],
                     "tools_label": "Construído com",
                     "tools": "Google Earth Engine · Python (pandas, rasterio, scikit-learn, XGBoost) · GitHub Actions · Streamlit Community Cloud · Open-Meteo",
                     "when": "Construído em quatro semanas planeadas · público desde 14 de Novembro de 2026",
                     "notes": "Cerca de 1 minuto e meio.\n\nEste é o sistema inteiro numa linha.\n\nUm, os dados: vinte anos de dados abertos de satélite, chuva e caudal, cerca de 43 GB, descarregados do Google Earth Engine e do Copernicus.\nDois, o processamento: tudo numa grelha comum, índices de água, terreno, indicadores de chuva e os rótulos para treinar e testar os modelos.\nTrês, os modelos: a água vista por radar, a susceptibilidade do terreno, o nosso modelo de caudal e o modelo da cor da água.\nQuatro, a previsão diária: 51 cenários do rio passam por regras de alerta transparentes e tornam-se um boletim.\nCinco, a plataforma: um site em português, inglês e francês, uma página leve para ligações fracas e alertas no WhatsApp.\n\nFoi construído em quatro semanas planeadas, uma tarefa por semana, e está público desde 14 de Novembro."},
        "data": {"title": "Dados: vinte anos de dados abertos numa só grelha",
                 "head": ["Fonte", "O que nos dá", "Píxel", "Período"],
                 "rows": [["Sentinel-2, Landsat", "Cor da água, fotografias das cheias", "10–30 m", "2006–2026"],
                          ["Radar Sentinel-1", "Água debaixo das nuvens", "10 m", "2015–2026"],
                          ["GloFAS (Copernicus)", "Caudal do rio, previsão com 51 cenários", "~5 km", "1997–2026"],
                          ["CHIRPS, ERA5", "Chuva e solo em toda a bacia", "5–9 km", "2006–2026"],
                          ["Copernicus EMS", "O mapa oficial da cheia de 2026, o nosso teste", "—", "Jan 2026"]],
                 "big": "43 GB", "big_label": "de dados abertos, 2006–2026; o site lê só 11 MB",
                 "dec_title": "Decisões que medimos",
                 "decisions": ["Uma grelha para tudo: UTM 36S, 10 m dentro de 30 m.",
                               "Radar: o momento mais escuro do mês guarda as cheias curtas (AUC 0,75 → 0,97).",
                               "Nada é preenchido: um mês vazio fica vazio."],
                 "notes": "Cerca de 1 minuto e meio.\n\nTudo são dados abertos que qualquer pessoa pode descarregar hoje, sem pedir nada a nenhuma instituição: foi uma regra de desenho, para que o serviço nunca dependa de um pedido sem resposta.\n\nOs satélites ópticos dão a cor da água e as fotografias das cheias; o radar Sentinel-1 vê a água através das nuvens; não há nenhuma estação pública de caudal em Marracuene, por isso o caudal vem do GloFAS, o modelo global de cheias do Copernicus, que também dá 51 cenários de previsão por dia. O mapa oficial de emergência do Copernicus da cheia de Janeiro de 2026 tornou-se o nosso teste independente.\n\nTrês decisões vieram de medir, não de supor. Uma grelha comum, para os píxeis coincidirem. No radar guardamos o momento mais escuro de cada mês, porque a mediana mensal apaga uma cheia que dura poucos dias: na cheia de 2026 isto levou a detecção de AUC 0,75 para 0,97. E nunca preenchemos falhas.\n\nAo todo são 43 GB; o site lê um pacote de cerca de 11 MB."},
        "models": {"title": "Modelos de cheia: ver a água através das nuvens",
                   "labels": ["Outubro de 2025 · seco", "Janeiro de 2026 · cheia", "Modelo B · Janeiro de 2026"],
                   "legend": "Radar: a água aparece a preto. Modelo B: azul = água habitual, vermelho = água da cheia. Contorno: distrito de Marracuene.",
                   "cols": [("Modelo B · água por radar", "XGBoost com 9 variáveis do radar. IoU 0,91 e F1 0,95 contra o mapa do Copernicus EMS, testado em blocos de 3 km."),
                            ("Modelo A · terreno", "Onde o terreno favorece as cheias: ROC-AUC 0,96 na cheia de 2026, que nunca viu."),
                            ("Comparação justa", "4 algoritmos (regressão logística, Random Forest, HistGB, XGBoost), escolhidos por uma regra fixada antes do teste.")],
                   "notes": "Cerca de 1 minuto e meio.\n\nAs cheias vêm com nuvens, por isso lemos o radar. A água calma reflecte o radar para longe do satélite e aparece a preto: comparem Outubro, seco, com Janeiro, quando toda a planície ficou preta.\n\nO Modelo B é um classificador XGBoost com nove variáveis do radar. Contra o mapa oficial de emergência do Copernicus chega a IoU 0,91 e F1 0,95. Como parte desse evento teve de entrar no treino, testámo-lo em blocos de 3 km que nunca viu.\n\nO Modelo A aprende onde o terreno favorece as cheias, a partir da altura acima do rio, do declive e das distâncias à água. Nunca viu a cheia de 2026 e mesmo assim acerta onde a água chegou, com ROC-AUC 0,96.\n\nPara os dois comparámos quatro algoritmos com uma regra de escolha escrita antes do teste. Os três modelos de árvores ficaram quase empatados; a regressão logística ficou claramente atrás.\n\nLimite a dizer em voz alta: em zonas construídas e campos molhados o radar pode confundir o chão com água, por isso as zonas de aviso públicas vêm do mapa oficial da cheia, não do Modelo B."},
        "alerts": {"title": "Alertas de cheia: teria avisado?",
                   "points": ["Todos os dias: 51 cenários do caudal do GloFAS, 10 dias à frente.",
                              "Limites: percentis 90, 97 e 99,5 de 25 anos de caudal (164, 376, 970 m³/s).",
                              "Laranja ou vermelho quando metade dos cenários passa o limite; a chuva conta até 7 dias."],
                   "big": "5 dias", "big_label": "de antecedência: laranja a 12 de Janeiro, primeiro mapa da cheia a 17 de Janeiro",
                   "series": ["Caudal (m³/s)", "Limite amarelo", "Limite laranja", "Limite vermelho"],
                   "lab12": "12 Jan: primeiro laranja", "lab17": "17 Jan: primeiro mapa da cheia",
                   "cap": "Figura 2. As regras de alerta repetidas em Janeiro de 2026 (reanálise GloFAS; limites desta repetição 135 / 308 / 589 m³/s, de 2006–2021). Fonte: Copernicus GloFAS e EMS; ETE.",
                   "notes": "Cerca de 1 minuto e meio.\n\nO nível de alerta não é, de propósito, uma caixa preta: um alerta tem de se explicar numa frase.\n\nTodos os dias o GloFAS dá 51 futuros possíveis do rio. Os limites são os percentis 90, 97 e 99,5 de 25 anos de caudal diário, de 1997 a 2021; os anos de 2022 a 2026 ficaram de fora para os testar. Um dia é laranja ou vermelho quando pelo menos metade dos cenários passa o limite; a chuva forte na bacia também pode subir o nível nos primeiros sete dias.\n\nO gráfico repete as regras na cheia de Janeiro de 2026: laranja a 12 de Janeiro, cinco dias antes do primeiro mapa oficial com água da cheia em Marracuene, e doze dias antes da maior extensão.\n\nNota honesta: esta repetição usa o caudal que aconteceu. A qualidade da previsão real a dez dias está a ser medida nesta época chuvosa, a partir do arquivo que guardamos de cada previsão diária. E se os dados faltarem ou forem antigos, a plataforma diz «previsão indisponível»: nunca mostra verde por falta de dados."},
        "water": {"title": "Qualidade da água: a maré era a pista que faltava",
                  "point": "Índice de cor NDTI medido em 5 276 imagens, em 9 troços do rio; o Sentinel-2 e o Landsat concordam no mesmo dia (r 0,85).",
                  "big": "R² 0,19 → 0,68", "big_label": "quanto da cor da manhã o modelo explica, sem e com a maré",
                  "chart_title": "Manhãs mais turvas do que o habitual em Marracuene",
                  "cats": ["Maré baixa", "Maré média", "Maré alta"],
                  "cap": "Figura 3. 5 Nov 2026: fotografia de satélite e mapa da cor. Gráfico: manhãs do Sentinel-2 de 2017–2026; maré calculada com 22 componentes ajustadas à baía de Maputo. Fonte: ESA; ETE.",
                  "notes": "Cerca de 1 minuto e meio. O momento científico mais interessante do projecto.\n\nMedimos a cor da água, que diz quanta lama ela leva, em cada imagem limpa: 5 276 imagens em nove troços, da fronteira à foz. Dois satélites independentes concordam no mesmo dia (correlação 0,85), a nossa principal verificação, porque não há nenhuma estação no rio.\n\nO caudal, a chuva e a época do ano sozinhos não conseguiam prever a cor de uma manhã: R² 0,19. Depois reparámos que o satélite passa sempre por volta das 09:30, e a maré a essa hora muda todos os dias. Não há marégrafo com dados abertos na foz, por isso calculámos a maré: 22 componentes ajustadas a quase quatro anos de nível do mar da baía de Maputo. Com a maré e a última medição o modelo explica 0,68. Em Marracuene, quase metade das manhãs de maré baixa são mais turvas do que o habitual, contra 8% na maré alta.\n\nIsto permite prever a cor para as próximas manhãs e até 30 dias. E somos claros: a cor não diz se a água é segura para beber; a água do rio tem sempre de ser tratada."},
        "production": {"title": "Produção: funciona sozinha",
                       "tiles": [("a cada 3 h", "boletim agendado no GitHub Actions; um vigilante volta a lançá-lo quando se atrasa"),
                                 ("0 USD", "por mês: o GitHub e o Streamlit Community Cloud são gratuitos"),
                                 ("11 MB", "pacote de dados que o site lê, de 43 GB"),
                                 ("84", "lugares com página própria, em 3 línguas")],
                       "line": "Nunca verde sem dados frescos · testes a cada alteração · tudo aberto no GitHub, com documentação em inglês",
                       "cap": "Figura 4. Página inicial, versão portuguesa.",
                       "notes": "Cerca de 1 minuto e meio.\n\nNinguém precisa de ligar um computador. O GitHub Actions vai buscar a previsão, calcula os alertas e a previsão da cor da água, escreve o boletim e guarda-o; o Streamlit Community Cloud serve o site a partir do mesmo repositório; o GitHub Pages serve uma página leve para ligações fracas.\n\nO boletim está agendado de três em três horas. O GitHub atrasa muitas vezes as tarefas agendadas, por isso um vigilante verifica de quatro em quatro horas e volta a lançá-lo quando o boletim está velho; na prática saem vários boletins novos por dia.\n\nNão custa nada a manter. O site lê um pacote de 11 MB, não os 43 GB. Cada lugar do distrito (84 nomes de mapas abertos) tem a sua página, em português, inglês e francês.\n\nSegurança e qualidade: a plataforma nunca mostra verde sem dados frescos, os testes automáticos correm a cada alteração, e o código, os modelos, os notebooks, os workshops e uma documentação em inglês estão abertos no GitHub."},
        "limits": {"title": "O que está provado, o que falta e o que vem a seguir",
                   "cols": [("Provado", ["Laranja 5 dias antes do mapa da cheia de 2026", "O mapa do radar coincide com o Copernicus (IoU 0,91)", "Dois satélites concordam na cor (r 0,85)"]),
                            ("Ainda não", ["Testado numa só cheia", "Qualidade real da previsão: medida nesta época chuvosa", "A cor é relativa: sem amostras no campo"]),
                            ("A seguir", ["Alertas no WhatsApp: feitos e testados, à espera da conta Meta", "Confirmar os 84 nomes de lugares com as comunidades", "Imagens de satélite diárias no GitHub (chave do Earth Engine)"])],
                   "notes": "Cerca de 1 minuto e meio.\n\nUm serviço de avisos só vale a confiança que merece, por isso somos tão claros sobre os limites como sobre os resultados.\n\nProvado: repetidas sobre dados observados, as regras ficaram laranja cinco dias antes do primeiro mapa da cheia; o mapa do radar coincide com o mapa oficial do Copernicus; dois satélites concordam na cor da água.\n\nAinda não: tudo o que diz respeito às cheias foi testado num só evento; a qualidade da previsão real a dez dias vai ser medida nesta época chuvosa, a partir do nosso arquivo; e a cor é um indicador relativo, porque não há medições no campo nesta fase.\n\nA seguir: os alertas no WhatsApp estão feitos e testados com o número de teste da Meta e esperam pela conta Meta Business e pela base de dados; os 84 nomes de lugares têm de ser confirmados com as comunidades; e uma chave de conta de serviço do Earth Engine vai deixar o GitHub actualizar as imagens de satélite todos os dias."},
        "demo": {"title": "Demonstração ao vivo", "url": "ete-platform.streamlit.app",
                 "route_title": "O que vou mostrar",
                 "route": ["Início: o alerta de hoje e a cor do rio", "Qualidade da água: mapa, conselhos, próximas semanas",
                           "Cheias: 10 dias, zonas de aviso, radar mês a mês", "Um lugar: Machubo", "O projecto: modelos e testes"],
                 "git": "Código, modelos e documentação: github.com/EzequiasMiocha/ete-platform",
                 "thanks": "Obrigado",
                 "notes": "Demonstração ao vivo, cerca de 5 a 8 minutos. Abrir https://ete-platform.streamlit.app antes da apresentação: o alojamento gratuito pode precisar de um minuto para acordar. Ter a página leve (ezequiasmiocha.github.io/ete-platform) pronta como reserva.\n\n1. Início: a data do boletim no topo, o nível de alerta de hoje e o que fazer, a cor do rio com a barra que desliza entre a fotografia de satélite e o mapa da cor, os próximos dez dias com as setas.\n2. Qualidade da água: os cinco degraus de cor, os conselhos para um grupo escolhido, a previsão das próximas semanas, um mês do passado.\n3. Cheias: o gráfico dos dez dias com os 51 cenários, onde a água chega primeiro, a cheia de 2026 vista do espaço, o radar mês a mês, vinte anos de alertas.\n4. Escrever Machubo na barra de pesquisa: a página de um lugar, com as três respostas e as imagens de satélite.\n5. O projecto: os modelos de machine learning com os testes, e até onde confiar neles.\n\nTerminar a convidar perguntas e mostrar o código QR para as pessoas abrirem a plataforma no telemóvel."},
    },
}


# ----------------------------------------------------------------------------- helpers
def set_theme_fonts(prs):
    """Times New Roman as the theme's heading and body font, so new text in PowerPoint follows the deck."""
    master = prs.slide_masters[0]
    for rel in master.part.rels.values():
        if rel.reltype.endswith("/theme"):
            theme = rel.target_part
            root = etree.fromstring(theme.blob)
            ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
            for tag in ("a:majorFont", "a:minorFont"):
                latin = root.find(f".//a:fontScheme/{tag}/a:latin", ns)
                latin.set("typeface", FONT)
            theme._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def nbsp(t):
    """Never split a number from its unit, nor a thousand written with a space (1 935)."""
    t = re.sub(r"(\d) (\d{3})\b", "\\1\u00a0\\2", t)
    return re.sub(r"(\d) (GB|MB|km²|km|m³/s|m|h|USD)(?=[\s.,;:)]|$)", "\\1\u00a0\\2", t)


def style_run(run, size, color=BODY, bold=False, italic=False):
    f = run.font
    f.name, f.size, f.bold, f.italic = FONT, Pt(size), bold, italic
    f.color.rgb = color


def text(slide, x, y, w, h, paras, size=18, color=BODY, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         space_after=6, line=1.08, bullets=False, name=None):
    """A text box. paras: list of strings or lists of (text, {opts}) runs."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.line_spacing = line
        runs = para if isinstance(para, list) else [(para, {})]
        for t, opts in runs:
            r = p.add_run()
            r.text = nbsp(t)
            style_run(r, opts.get("size", size), opts.get("color", color), opts.get("bold", bold), opts.get("italic", False))
        if bullets:
            bullet(p, size)
    return box


def bullet(p, size):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Pt(size * 1.1))))
    pPr.set("indent", str(-int(Pt(size * 1.1))))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    buFont = etree.SubElement(pPr, qn("a:buFont"))
    buFont.set("typeface", "Arial")
    bu = etree.SubElement(pPr, qn("a:buChar"))
    bu.set("char", "•")


def rect(slide, x, y, w, h, fill=None, line=None, line_w=1.0, shape=MSO_SHAPE.RECTANGLE, name=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        s.name = name
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w)
    style = s._element.find(qn("p:style"))
    if style is not None:                                  # the default shape style draws a shadow
        s._element.remove(style)
    return s


def picture(slide, path, x, y, w=None, h=None, name=None, alt=""):
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)
    if name:
        pic.name = name
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


def title(slide, t_text):
    ph = slide.shapes.title
    ph.left, ph.top, ph.width, ph.height = Inches(L), Inches(0.42), Inches(CW), Inches(0.8)
    tf = ph.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.BOTTOM
    tf.text = ""
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = t_text
    style_run(r, 34, INK, bold=True)
    rect(slide, L, 1.32, 1.0, 0.06, fill=CRIMSON, name="Title rule")


def footer(slide, lang, n):
    text(slide, L, 7.0, 8, 0.3, [T[lang]["footer"]], size=12, color=MUTED, name="Footer")
    text(slide, W - L - 1.5, 7.0, 1.5, 0.3, [f"{n} / 10"], size=12, color=MUTED, align=PP_ALIGN.RIGHT, name="Slide number")


def notes(slide, body):
    slide.notes_slide.notes_text_frame.text = body


def chart_fonts(chart, size=12):
    chart.font.name = FONT
    chart.font.size = Pt(size)
    chart.font.color.rgb = BODY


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
    picture(s, IMG / "logo_ete.jpg", 9.05, 1.75, w=3.6, name="ETE logo", alt=T[lang]["alt"]["logo"])
    notes(s, c["notes"])


def s_problem(prs, lang):
    c = T[lang]["problem"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    text(s, L, 1.65, 4.9, 2.6, c["points"], size=18, color=BODY, space_after=12, bullets=True, line=1.1)
    picture(s, IMG / f"flood_{lang}.jpg", 5.75, 1.62, w=6.98, name="Flood figure", alt=T[lang]["alt"]["flood"])
    text(s, 5.75, 4.17, 6.98, 0.3, [c["cap"]], size=11, color=MUTED)
    for i, (lab, q, d) in enumerate(c["goals"]):
        x = L + i * (CW / 2 + 0.15)
        w = CW / 2 - 0.15
        rect(s, x, 4.75, w, 1.95, fill=TINT, name=f"Goal {i + 1}")
        text(s, x + 0.3, 4.95, w - 0.6, 0.35, [lab], size=15, color=CRIMSON, bold=True)
        text(s, x + 0.3, 5.3, w - 0.6, 0.55, [q], size=22, color=INK, bold=True)
        text(s, x + 0.3, 5.9, w - 0.6, 0.7, [d], size=16, color=BODY)
    footer(s, lang, 2)
    notes(s, c["notes"])


def s_pipeline(prs, lang):
    c = T[lang]["pipeline"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    gap, n = 0.42, len(c["steps"])
    bw = (CW - gap * (n - 1)) / n
    y, bh = 1.85, 2.75
    for i, (head, body) in enumerate(c["steps"]):
        x = L + i * (bw + gap)
        rect(s, x, y, bw, bh, fill=WHITE, line=INK, line_w=1.25, name=f"Step {i + 1}")
        text(s, x + 0.15, y + 0.15, bw - 0.3, 0.6, [str(i + 1)], size=32, color=CRIMSON, bold=True)
        text(s, x + 0.15, y + 0.78, bw - 0.3, 0.7, [head], size=19, color=INK, bold=True, line=1.0)
        text(s, x + 0.15, y + 1.5, bw - 0.3, 1.2, [body], size=16, color=BODY, line=1.1)
        if i < n - 1:
            a = rect(s, x + bw + 0.06, y + bh / 2 - 0.15, gap - 0.12, 0.3, fill=CRIMSON, shape=MSO_SHAPE.RIGHT_ARROW, name=f"Arrow {i + 1}")
    text(s, L, 5.0, CW, 0.4, [[(c["tools_label"] + ": ", {"bold": True, "color": INK}), (c["tools"], {})]], size=17, color=BODY)
    text(s, L, 5.65, CW, 0.4, [c["when"]], size=17, color=MUTED)
    footer(s, lang, 3)
    notes(s, c["notes"])


def s_data(prs, lang):
    c = T[lang]["data"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    widths = [2.15, 3.15, 1.05, 1.25]
    rows = [c["head"]] + c["rows"]
    tbl = s.shapes.add_table(len(rows), 4, Inches(L), Inches(1.7), Inches(sum(widths)), Inches(0.5 * len(rows))).table
    tbl.first_row, tbl.horz_banding = True, False
    for j, wdt in enumerate(widths):
        tbl.columns[j].width = Inches(wdt)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(0.5)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = INK if i == 0 else (WHITE if i % 2 else TINT)
            cell.margin_left = cell.margin_right = Inches(0.1)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.text = ""
            r = tf.paragraphs[0].add_run()
            r.text = nbsp(val)
            style_run(r, 14, WHITE if i == 0 else BODY, bold=(i == 0))
    text(s, L, 5.25, 2.6, 0.8, [c["big"]], size=44, color=CRIMSON, bold=True)
    text(s, L + 2.55, 5.42, 5.0, 0.7, [c["big_label"]], size=16, color=BODY, line=1.1)
    x2 = 8.65
    text(s, x2, 1.7, W - L - x2, 0.45, [c["dec_title"]], size=20, color=INK, bold=True)
    text(s, x2, 2.3, W - L - x2, 3.8, c["decisions"], size=17, color=BODY, space_after=14, bullets=True, line=1.1)
    footer(s, lang, 4)
    notes(s, c["notes"])


def s_models(prs, lang):
    c = T[lang]["models"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    iw = 9.6
    ix = (W - iw) / 2
    pw = iw / 3
    for i, lab in enumerate(c["labels"]):
        text(s, ix + i * pw, 1.55, pw, 0.3, [lab], size=14, color=INK, bold=True, align=PP_ALIGN.CENTER)
    picture(s, IMG / "radar_panels.jpg", ix, 1.9, w=iw, name="Radar and Model B", alt=T[lang]["alt"]["radar"])
    text(s, L, 5.36, CW, 0.3, [c["legend"]], size=12, color=MUTED, align=PP_ALIGN.CENTER)
    cw = (CW - 2 * 0.35) / 3
    for i, (head, body) in enumerate(c["cols"]):
        x = L + i * (cw + 0.35)
        text(s, x, 5.74, cw, 0.3, [head], size=15, color=CRIMSON, bold=True)
        text(s, x, 6.04, cw, 0.8, [body], size=13, color=BODY, line=1.05)
    footer(s, lang, 5)
    notes(s, c["notes"])


def s_alerts(prs, lang):
    c = T[lang]["alerts"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    text(s, L, 1.65, 4.3, 2.9, c["points"], size=16, color=BODY, space_after=10, bullets=True, line=1.08)
    text(s, L, 4.45, 4.3, 0.85, [c["big"]], size=48, color=CRIMSON, bold=True)
    text(s, L, 5.3, 4.2, 0.9, [c["big_label"]], size=15, color=BODY, line=1.1)
    a = pd.read_csv(SERIES, parse_dates=["data"]).set_index("data").loc["2025-12-20":"2026-02-10"]
    months = {"en": ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
              "pt": ["", "Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]}[lang]
    weekly = set(pd.date_range("2025-12-22", "2026-02-10", freq="7D"))
    cats = [f"{d.day} {months[d.month]}" if d in weekly else "" for d in a.index]
    cd = CategoryChartData()
    cd.categories = cats
    flow = [None if pd.isna(v) else float(v) for v in a["caudal_m3s"]]
    cd.add_series(c["series"][0], flow)
    for name, v in zip(c["series"][1:], (135.0, 308.0, 589.0)):
        cd.add_series(name, [v] * len(cats))
    X0, Y0, CWD, CHH = 5.15, 1.6, 7.58, 4.75                 # chart frame (inches)
    PX, PY, PW, PH = 0.085, 0.17, 0.89, 0.55                 # plot area inside it (fractions), fixed so the marks line up
    VMAX = 3500.0
    gf = s.shapes.add_chart(XL_CHART_TYPE.LINE, Inches(X0), Inches(Y0), Inches(CWD), Inches(CHH), cd)
    gf.name = "January 2026 chart"
    ch = gf.chart
    chart_fonts(ch, 12)
    ch.has_title = False
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(12)
    colours = [INK, YELLOW, ORANGE, RED]
    for i, ser in enumerate(ch.plots[0].series):
        ser.smooth = False
        ser.marker.style = XL_MARKER_STYLE.NONE
        ln = ser.format.line
        ln.color.rgb = colours[i]
        ln.width = Pt(2.75 if i == 0 else 1.5)
        if i:
            ln.dash_style = MSO_LINE_DASH_STYLE.DASH
    va = ch.value_axis
    va.minimum_scale, va.maximum_scale, va.major_unit = 0, VMAX, 500
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xE3, 0xE3, 0xE3)
    va.format.line.fill.background()
    va.tick_labels.number_format, va.tick_labels.number_format_is_linked = "0", False
    va.tick_labels.font.size = Pt(12)
    ca = ch.category_axis
    ca.format.line.color.rgb = LINE
    ca.major_tick_mark = XL_TICK_MARK.NONE
    ca.tick_label_position = XL_TICK_LABEL_POSITION.NONE     # the weekly dates are written under the plot, at their exact place
    vax = va._element
    cb = vax.find(qn("c:crossBetween"))
    if cb is None:
        cb = etree.SubElement(vax, qn("c:crossBetween"))
    cb.set("val", "midCat")                                   # points on the tick marks: first day at the left edge
    plot_area = ch._chartSpace.find(qn("c:chart")).find(qn("c:plotArea"))
    old = plot_area.find(qn("c:layout"))
    if old is not None:
        plot_area.remove(old)
    layout = etree.fromstring(
        '<c:layout xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart"><c:manualLayout>'
        '<c:layoutTarget val="inner"/><c:xMode val="edge"/><c:yMode val="edge"/>'
        f'<c:x val="{PX}"/><c:y val="{PY}"/><c:w val="{PW}"/><c:h val="{PH}"/></c:manualLayout></c:layout>')
    plot_area.insert(0, layout)
    disp = ch._chartSpace.find(qn("c:chart")).find(qn("c:dispBlanksAs"))
    if disp is not None:
        disp.set("val", "gap")
    days = list(a.index)
    flow_series = ch.plots[0].series[0]
    top, bottom = Y0 + CHH * PY, Y0 + CHH * (PY + PH)
    for idx, d in enumerate(days):
        if d in weekly:
            x = X0 + CWD * (PX + PW * idx / (len(days) - 1))
            text(s, x - 0.45, bottom + 0.06, 0.9, 0.28, [f"{d.day} {months[d.month]}"], size=12, color=MUTED, align=PP_ALIGN.CENTER)
    for day, key, side in (("2026-01-12", "lab12", -1), ("2026-01-17", "lab17", 1)):
        idx = days.index(pd.Timestamp(day))
        mk = flow_series.points[idx].marker
        mk.style = XL_MARKER_STYLE.CIRCLE
        mk.size = 9
        mk.format.fill.solid()
        mk.format.fill.fore_color.rgb = CRIMSON
        mk.format.line.color.rgb = CRIMSON
        x = X0 + CWD * (PX + PW * idx / (len(days) - 1))
        ln = s.shapes.add_connector(1, Inches(x), Inches(top - 0.05), Inches(x), Inches(bottom))
        ln.line.color.rgb = CRIMSON
        ln.line.width = Pt(1.5)
        ln.name = f"Line {day}"
        lw = 3.0
        lx = x - lw - 0.06 if side < 0 else x + 0.06
        text(s, lx, Y0 + 0.02, lw, top - Y0 - 0.1, c[key].split(": "), size=13, color=CRIMSON, bold=True,
             align=PP_ALIGN.RIGHT if side < 0 else PP_ALIGN.LEFT, anchor=MSO_ANCHOR.BOTTOM, space_after=0, line=1.0)
    text(s, 5.15, 6.4, 7.58, 0.5, [c["cap"]], size=11, color=MUTED, line=1.05)
    footer(s, lang, 6)
    notes(s, c["notes"])


def s_water(prs, lang):
    c = T[lang]["water"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    picture(s, IMG / "colour_pair.jpg", L, 1.6, h=4.55, name="Water colour", alt=T[lang]["alt"]["colour"])
    x2 = 6.05
    w2 = W - L - x2
    text(s, x2, 1.6, w2, 1.0, [c["point"]], size=17, color=BODY, line=1.1)
    text(s, x2, 2.6, w2, 0.75, [c["big"]], size=40, color=CRIMSON, bold=True)
    text(s, x2, 3.35, w2, 0.4, [c["big_label"]], size=14, color=BODY)
    text(s, x2, 3.95, w2, 0.35, [c["chart_title"]], size=15, color=INK, bold=True)
    cd = CategoryChartData()
    cd.categories = c["cats"]
    cd.add_series(c["chart_title"], (47, 20, 8))
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x2), Inches(4.3), Inches(w2), Inches(1.95), cd)
    gf.name = "Tide chart"
    ch = gf.chart
    chart_fonts(ch, 14)
    ch.has_title = False
    ch.has_legend = False
    plot = ch.plots[0]
    plot.gap_width = 70
    plot.has_data_labels = True
    dls = plot.data_labels
    dls.number_format, dls.number_format_is_linked = '0"%"', False
    dls.position = XL_LABEL_POSITION.OUTSIDE_END
    dls.font.size, dls.font.bold, dls.font.name = Pt(15), True, FONT
    for i, pt in enumerate(plot.series[0].points):
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = CRIMSON if i == 0 else DARK_BAR
    va = ch.value_axis
    va.visible = False
    va.has_major_gridlines = False
    va.minimum_scale, va.maximum_scale = 0, 60
    ch.category_axis.format.line.color.rgb = LINE
    ch.category_axis.tick_labels.font.size = Pt(14)
    text(s, L, 6.3, CW, 0.5, [c["cap"]], size=11, color=MUTED, line=1.05)
    footer(s, lang, 7)
    notes(s, c["notes"])


def s_production(prs, lang):
    c = T[lang]["production"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    tw, th, g = 3.45, 1.95, 0.3
    for i, (num, lab) in enumerate(c["tiles"]):
        x = L + (i % 2) * (tw + g)
        y = 1.65 + (i // 2) * (th + g)
        rect(s, x, y, tw, th, fill=TINT, name=f"Figure {i + 1}")
        text(s, x + 0.25, y + 0.18, tw - 0.5, 0.75, [num], size=38, color=CRIMSON, bold=True)
        text(s, x + 0.25, y + 0.95, tw - 0.5, 0.95, [lab], size=15, color=BODY, line=1.08)
    pw = 4.9
    px = W - L - pw
    pic = picture(s, IMG / f"home_{lang}.jpg", px, 1.65, w=pw, name="Platform home page", alt=T[lang]["alt"]["home"])
    pic.line.color.rgb = LINE
    pic.line.width = Pt(0.75)
    text(s, px, 1.65 + pic.height / 914400 + 0.08, pw, 0.3, [c["cap"]], size=11, color=MUTED)
    text(s, L, 6.25, CW, 0.5, [c["line"]], size=16, color=INK, bold=True)
    footer(s, lang, 8)
    notes(s, c["notes"])


def s_limits(prs, lang):
    c = T[lang]["limits"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    cw = (CW - 2 * 0.35) / 3
    for i, (head, items) in enumerate(c["cols"]):
        x = L + i * (cw + 0.35)
        fill = INK if i == 1 else (CRIMSON if i == 0 else DARK_BAR)
        rect(s, x, 1.7, cw, 0.6, fill=fill, name=f"{head} header")
        text(s, x + 0.25, 1.7, cw - 0.5, 0.6, [head], size=22, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        rect(s, x, 2.3, cw, 4.35, fill=TINT, name=f"{head} body")
        text(s, x + 0.25, 2.55, cw - 0.5, 4.0, items, size=18, color=BODY, space_after=16, bullets=True, line=1.1)
    footer(s, lang, 9)
    notes(s, c["notes"])


def s_demo(prs, lang):
    c = T[lang]["demo"]
    s = prs.slides.add_slide(prs.slide_layouts[5])
    title(s, c["title"])
    text(s, L, 1.75, 7.5, 0.8, [c["url"]], size=40, color=CRIMSON, bold=True)
    text(s, L, 2.75, 7.5, 0.4, [c["route_title"]], size=20, color=INK, bold=True)
    paras = [[(f"{i + 1}   ", {"bold": True, "color": CRIMSON}), (step, {})] for i, step in enumerate(c["route"])]
    text(s, L, 3.25, 7.6, 2.9, paras, size=19, color=BODY, space_after=9, line=1.05)
    text(s, L, 6.2, 8.0, 0.4, [c["git"]], size=15, color=MUTED)
    picture(s, IMG / "qr_platform.png", 9.55, 1.8, w=3.0, name="QR code", alt=T[lang]["alt"]["qr"])
    text(s, 9.55, 4.95, 3.0, 0.4, [c["url"]], size=13, color=MUTED, align=PP_ALIGN.CENTER)
    text(s, 9.55, 5.5, 3.0, 0.7, [c["thanks"]], size=30, color=INK, bold=True, align=PP_ALIGN.CENTER)
    footer(s, lang, 10)
    notes(s, c["notes"])


def build(lang):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    set_theme_fonts(prs)
    for make in (s_cover, s_problem, s_pipeline, s_data, s_models, s_alerts, s_water, s_production, s_limits, s_demo):
        make(prs, lang)
    cp = prs.core_properties
    cp.title = "Eyes to Earth: " + T[lang]["cover"]["sub"]
    cp.author = "ETE project"
    cp.created = cp.modified = datetime(2026, 12, 18)
    out = OUT / f"ETE_apresentacao_tecnica_{lang.upper()}.pptx"
    prs.save(out)
    print(out.relative_to(ROOT), f"{out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for lang in ("en", "pt"):
        build(lang)
