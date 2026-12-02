// Gerado por scripts/modelos_whatsapp.py a partir de plataforma/alertas_whatsapp.py. Não editar à mão.
// As respostas da conversa sem a situação do dia: só se usam enquanto a tabela whatsapp_textos estiver vazia.
import type { Conversa } from "./logica.ts";

export const TEXTOS_BASE: Conversa = {
 "versao": 1,
 "emitido_utc": "",
 "app_url": "https://ete-platform.streamlit.app",
 "linguas": {
  "pt": {
   "sim": "Obrigado, {nome}! A partir de agora recebe as notificações do ETE para {lugar}.\n\nCheias nos próximos 10 dias: Previsão indisponível\nÁgua do rio em Marracuene: Trate sempre a água antes de beber.\n{pessoal}\n\nVamos escrever-lhe sempre que houver perigo de cheia, e quando o perigo passar. Para deixar de receber, escreva SAIR.\n\nMais detalhes e o mapa: {link}",
   "nao": "Obrigado pela resposta, {nome}. Não vamos enviar notificações. Quando quiser recebê-las, escreva SIM nesta conversa ou volte a inscrever-se na plataforma: {inscricao}",
   "sair": "Pronto, {nome}: deixou de receber as notificações do ETE. Para voltar a recebê-las, escreva SIM nesta conversa.",
   "pergunta": "Olá, {nome}! Quer receber as notificações do ETE para os próximos dias? Carregue em Sim ou Não.",
   "hoje": "Olá, {nome}! A situação de hoje para {lugar}:\n\nCheias nos próximos 10 dias: Previsão indisponível\nÁgua do rio em Marracuene: Trate sempre a água antes de beber.\n\nPara deixar de receber, escreva SAIR.\nMais detalhes e o mapa: {link}",
   "desconhecido": "Olá! Este é o número dos alertas de cheia do ETE (Eyes to Earth) para o rio Incomáti. Para os receber, inscreva-se na plataforma: {inscricao}",
   "botoes": [
    "Sim",
    "Não"
   ],
   "respostas": [
    "ETE_SIM",
    "ETE_NAO"
   ],
   "rodape": "Eyes to Earth · não substitui os avisos do INGD",
   "sem_nome": "amigo(a)",
   "sem_perfil": "Guarde este número: é por aqui que avisamos.",
   "imagem_id": ""
  },
  "en": {
   "sim": "Thank you, {nome}! From now on you will receive the ETE notifications for {lugar}.\n\nFloods in the next 10 days: Forecast unavailable\nRiver water at Marracuene: Always treat the water before drinking.\n{pessoal}\n\nWe will write to you whenever there is a danger of flooding, and when the danger is over. To stop these messages, write STOP.\n\nMore details and the map: {link}",
   "nao": "Thank you for your answer, {nome}. We will not send you notifications. Whenever you want them, write YES in this chat or sign up again on the platform: {inscricao}",
   "sair": "Done, {nome}: you will no longer receive the ETE notifications. To receive them again, write YES in this chat.",
   "pergunta": "Hello, {nome}! Would you like to receive the ETE notifications for the coming days? Tap Yes or No.",
   "hoje": "Hello, {nome}! Today's situation for {lugar}:\n\nFloods in the next 10 days: Forecast unavailable\nRiver water at Marracuene: Always treat the water before drinking.\n\nTo stop these messages, write STOP.\nMore details and the map: {link}",
   "desconhecido": "Hello! This is the ETE (Eyes to Earth) flood alert number for the Incomati River. To receive the alerts, sign up on the platform: {inscricao}",
   "botoes": [
    "Yes",
    "No"
   ],
   "respostas": [
    "ETE_SIM",
    "ETE_NAO"
   ],
   "rodape": "Eyes to Earth · does not replace INGD warnings",
   "sem_nome": "friend",
   "sem_perfil": "Save this number: this is where we will warn you.",
   "imagem_id": ""
  },
  "fr": {
   "sim": "Merci, {nome} ! À partir de maintenant, vous recevez les notifications de l'ETE pour {lugar}.\n\nCrues dans les 10 prochains jours : Prévision indisponible\nEau du fleuve à Marracuene : Traitez toujours l'eau avant de la boire.\n{pessoal}\n\nNous vous écrirons à chaque danger de crue, et quand le danger sera passé. Pour ne plus recevoir ces messages, écrivez STOP.\n\nPlus de détails et la carte : {link}",
   "nao": "Merci pour votre réponse, {nome}. Nous ne vous enverrons pas de notifications. Quand vous le souhaiterez, écrivez OUI dans cette conversation ou inscrivez-vous à nouveau sur la plateforme : {inscricao}",
   "sair": "C'est fait, {nome} : vous ne recevrez plus les notifications de l'ETE. Pour les recevoir à nouveau, écrivez OUI dans cette conversation.",
   "pergunta": "Bonjour, {nome} ! Souhaitez-vous recevoir les notifications de l'ETE pour les prochains jours ? Touchez Oui ou Non.",
   "hoje": "Bonjour, {nome} ! La situation d'aujourd'hui pour {lugar} :\n\nCrues dans les 10 prochains jours : Prévision indisponible\nEau du fleuve à Marracuene : Traitez toujours l'eau avant de la boire.\n\nPour ne plus recevoir ces messages, écrivez STOP.\nPlus de détails et la carte : {link}",
   "desconhecido": "Bonjour ! Ceci est le numéro des alertes de crue de l'ETE (Eyes to Earth) pour le fleuve Incomati. Pour les recevoir, inscrivez-vous sur la plateforme : {inscricao}",
   "botoes": [
    "Oui",
    "Non"
   ],
   "respostas": [
    "ETE_SIM",
    "ETE_NAO"
   ],
   "rodape": "Eyes to Earth · ne remplace pas les alertes de l'INGD",
   "sem_nome": "ami(e)",
   "sem_perfil": "Enregistrez ce numéro : c'est par ici que nous vous préviendrons.",
   "imagem_id": ""
  }
 },
 "lugares": {
  "Machavo": {
   "sufixo": "p=zona&lugar=Machavo&",
   "pt": "Machavo foi dos primeiros lugares a alagar na cheia de 2026.",
   "en": "Machavo was among the first places to flood in 2026.",
   "fr": "Machavo a été parmi les premiers lieux inondés en 2026."
  },
  "Macanda": {
   "sufixo": "p=zona&lugar=Macanda&",
   "pt": "Macanda foi dos primeiros lugares a alagar na cheia de 2026.",
   "en": "Macanda was among the first places to flood in 2026.",
   "fr": "Macanda a été parmi les premiers lieux inondés en 2026."
  },
  "Machubo": {
   "sufixo": "p=zona&lugar=Machubo&",
   "pt": "Machubo ficou na margem da cheia de 2026.",
   "en": "Machubo was at the edge of the 2026 flood.",
   "fr": "Machubo était au bord de la crue de 2026."
  },
  "Mecaline": {
   "sufixo": "p=zona&lugar=Mecaline&",
   "pt": "Mecaline alagou na cheia grande de 2026.",
   "en": "Mecaline flooded in the big flood of 2026.",
   "fr": "Mecaline a été inondé lors de la grande crue de 2026."
  },
  "Aldeia Verde": {
   "sufixo": "p=zona&lugar=Aldeia%20Verde&",
   "pt": "Aldeia Verde alagou na cheia grande de 2026.",
   "en": "Aldeia Verde flooded in the big flood of 2026.",
   "fr": "Aldeia Verde a été inondé lors de la grande crue de 2026."
  },
  "M. Pateque": {
   "sufixo": "p=zona&lugar=M.%20Pateque&",
   "pt": "M. Pateque alagou na cheia grande de 2026.",
   "en": "M. Pateque flooded in the big flood of 2026.",
   "fr": "M. Pateque a été inondé lors de la grande crue de 2026."
  },
  "Incanine": {
   "sufixo": "p=zona&lugar=Incanine&",
   "pt": "Incanine alagou na cheia grande de 2026.",
   "en": "Incanine flooded in the big flood of 2026.",
   "fr": "Incanine a été inondé lors de la grande crue de 2026."
  },
  "D’lhelo": {
   "sufixo": "p=zona&lugar=D%E2%80%99lhelo&",
   "pt": "D’lhelo alagou na cheia grande de 2026.",
   "en": "D’lhelo flooded in the big flood of 2026.",
   "fr": "D’lhelo a été inondé lors de la grande crue de 2026."
  },
  "Augusto Sa": {
   "sufixo": "p=zona&lugar=Augusto%20Sa&",
   "pt": "Augusto Sa alagou na cheia grande de 2026.",
   "en": "Augusto Sa flooded in the big flood of 2026.",
   "fr": "Augusto Sa a été inondé lors de la grande crue de 2026."
  },
  "Macaneta": {
   "sufixo": "p=zona&lugar=Macaneta&",
   "pt": "Macaneta alagou na cheia grande de 2026.",
   "en": "Macaneta flooded in the big flood of 2026.",
   "fr": "Macaneta a été inondé lors de la grande crue de 2026."
  },
  "Pateque": {
   "sufixo": "p=zona&lugar=Pateque&",
   "pt": "Pateque alagou na cheia grande de 2026.",
   "en": "Pateque flooded in the big flood of 2026.",
   "fr": "Pateque a été inondé lors de la grande crue de 2026."
  },
  "Marracuene Agricola": {
   "sufixo": "p=zona&lugar=Marracuene%20Agricola&",
   "pt": "Marracuene Agricola alagou na cheia grande de 2026.",
   "en": "Marracuene Agricola flooded in the big flood of 2026.",
   "fr": "Marracuene Agricola a été inondé lors de la grande crue de 2026."
  },
  "Augusto Mota": {
   "sufixo": "p=zona&lugar=Augusto%20Mota&",
   "pt": "Augusto Mota alagou na cheia grande de 2026.",
   "en": "Augusto Mota flooded in the big flood of 2026.",
   "fr": "Augusto Mota a été inondé lors de la grande crue de 2026."
  },
  "J. Campos": {
   "sufixo": "p=zona&lugar=J.%20Campos&",
   "pt": "J. Campos alagou na cheia grande de 2026.",
   "en": "J. Campos flooded in the big flood of 2026.",
   "fr": "J. Campos a été inondé lors de la grande crue de 2026."
  },
  "Duna Matimane": {
   "sufixo": "p=zona&lugar=Duna%20Matimane&",
   "pt": "Duna Matimane alagou na cheia grande de 2026.",
   "en": "Duna Matimane flooded in the big flood of 2026.",
   "fr": "Duna Matimane a été inondé lors de la grande crue de 2026."
  },
  "Mecisa": {
   "sufixo": "p=zona&lugar=Mecisa&",
   "pt": "Mecisa alagou na cheia grande de 2026.",
   "en": "Mecisa flooded in the big flood of 2026.",
   "fr": "Mecisa a été inondé lors de la grande crue de 2026."
  },
  "Linchiça": {
   "sufixo": "p=zona&lugar=Linchi%C3%A7a&",
   "pt": "Linchiça alagou na cheia grande de 2026.",
   "en": "Linchiça flooded in the big flood of 2026.",
   "fr": "Linchiça a été inondé lors de la grande crue de 2026."
  },
  "Augusto": {
   "sufixo": "p=zona&lugar=Augusto&",
   "pt": "Augusto alagou na cheia grande de 2026.",
   "en": "Augusto flooded in the big flood of 2026.",
   "fr": "Augusto a été inondé lors de la grande crue de 2026."
  },
  "Marracuene": {
   "sufixo": "p=zona&lugar=Marracuene&",
   "pt": "Marracuene alagou na cheia grande de 2026.",
   "en": "Marracuene flooded in the big flood of 2026.",
   "fr": "Marracuene a été inondé lors de la grande crue de 2026."
  },
  "Kushal Natha": {
   "sufixo": "p=zona&lugar=Kushal%20Natha&",
   "pt": "Kushal Natha alagou na cheia grande de 2026.",
   "en": "Kushal Natha flooded in the big flood of 2026.",
   "fr": "Kushal Natha a été inondé lors de la grande crue de 2026."
  },
  "Madambo": {
   "sufixo": "p=zona&lugar=Madambo&",
   "pt": "Madambo alagou na cheia grande de 2026.",
   "en": "Madambo flooded in the big flood of 2026.",
   "fr": "Madambo a été inondé lors de la grande crue de 2026."
  },
  "Magaia": {
   "sufixo": "p=zona&lugar=Magaia&",
   "pt": "Magaia ficou na margem da cheia de 2026.",
   "en": "Magaia was at the edge of the 2026 flood.",
   "fr": "Magaia était au bord de la crue de 2026."
  },
  "Xavier": {
   "sufixo": "p=zona&lugar=Xavier&",
   "pt": "Xavier ficou na margem da cheia de 2026.",
   "en": "Xavier was at the edge of the 2026 flood.",
   "fr": "Xavier était au bord de la crue de 2026."
  },
  "Michafutene": {
   "sufixo": "p=zona&lugar=Michafutene&",
   "pt": "Michafutene ficou na margem da cheia de 2026.",
   "en": "Michafutene was at the edge of the 2026 flood.",
   "fr": "Michafutene était au bord de la crue de 2026."
  },
  "Bachite": {
   "sufixo": "p=zona&lugar=Bachite&",
   "pt": "Bachite ficou na margem da cheia de 2026.",
   "en": "Bachite was at the edge of the 2026 flood.",
   "fr": "Bachite était au bord de la crue de 2026."
  },
  "Moveja": {
   "sufixo": "p=zona&lugar=Moveja&",
   "pt": "Moveja ficou na margem da cheia de 2026.",
   "en": "Moveja was at the edge of the 2026 flood.",
   "fr": "Moveja était au bord de la crue de 2026."
  },
  "Uchaca": {
   "sufixo": "p=zona&lugar=Uchaca&",
   "pt": "Uchaca ficou na margem da cheia de 2026.",
   "en": "Uchaca was at the edge of the 2026 flood.",
   "fr": "Uchaca était au bord de la crue de 2026."
  },
  "Romand": {
   "sufixo": "p=zona&lugar=Romand&",
   "pt": "Romand ficou na margem da cheia de 2026.",
   "en": "Romand was at the edge of the 2026 flood.",
   "fr": "Romand était au bord de la crue de 2026."
  },
  "Pozemane": {
   "sufixo": "p=zona&lugar=Pozemane&",
   "pt": "Pozemane ficou na margem da cheia de 2026.",
   "en": "Pozemane was at the edge of the 2026 flood.",
   "fr": "Pozemane était au bord de la crue de 2026."
  },
  "Manochovane": {
   "sufixo": "p=zona&lugar=Manochovane&",
   "pt": "Manochovane ficou na margem da cheia de 2026.",
   "en": "Manochovane was at the edge of the 2026 flood.",
   "fr": "Manochovane était au bord de la crue de 2026."
  },
  "Mafôfo": {
   "sufixo": "p=zona&lugar=Maf%C3%B4fo&",
   "pt": "Mafôfo ficou na margem da cheia de 2026.",
   "en": "Mafôfo was at the edge of the 2026 flood.",
   "fr": "Mafôfo était au bord de la crue de 2026."
  },
  "Luiz": {
   "sufixo": "p=zona&lugar=Luiz&",
   "pt": "Luiz ficou na margem da cheia de 2026.",
   "en": "Luiz was at the edge of the 2026 flood.",
   "fr": "Luiz était au bord de la crue de 2026."
  },
  "Chivingoane": {
   "sufixo": "p=zona&lugar=Chivingoane&",
   "pt": "Chivingoane ficou na margem da cheia de 2026.",
   "en": "Chivingoane was at the edge of the 2026 flood.",
   "fr": "Chivingoane était au bord de la crue de 2026."
  },
  "Cadjele": {
   "sufixo": "p=zona&lugar=Cadjele&",
   "pt": "Cadjele ficou na margem da cheia de 2026.",
   "en": "Cadjele was at the edge of the 2026 flood.",
   "fr": "Cadjele était au bord de la crue de 2026."
  },
  "Bana": {
   "sufixo": "p=zona&lugar=Bana&",
   "pt": "Bana ficou na margem da cheia de 2026.",
   "en": "Bana was at the edge of the 2026 flood.",
   "fr": "Bana était au bord de la crue de 2026."
  },
  "São Francisco Xavier": {
   "sufixo": "p=zona&lugar=S%C3%A3o%20Francisco%20Xavier&",
   "pt": "São Francisco Xavier ficou na margem da cheia de 2026.",
   "en": "São Francisco Xavier was at the edge of the 2026 flood.",
   "fr": "São Francisco Xavier était au bord de la crue de 2026."
  },
  "C. Dique": {
   "sufixo": "p=zona&lugar=C.%20Dique&",
   "pt": "C. Dique ficou na margem da cheia de 2026.",
   "en": "C. Dique was at the edge of the 2026 flood.",
   "fr": "C. Dique était au bord de la crue de 2026."
  },
  "Rodrigues": {
   "sufixo": "p=zona&lugar=Rodrigues&",
   "pt": "Rodrigues ficou na margem da cheia de 2026.",
   "en": "Rodrigues was at the edge of the 2026 flood.",
   "fr": "Rodrigues était au bord de la crue de 2026."
  },
  "Mateu": {
   "sufixo": "p=zona&lugar=Mateu&",
   "pt": "Mateu ficou na margem da cheia de 2026.",
   "en": "Mateu was at the edge of the 2026 flood.",
   "fr": "Mateu était au bord de la crue de 2026."
  },
  "Lopes": {
   "sufixo": "p=zona&lugar=Lopes&",
   "pt": "Lopes ficou na margem da cheia de 2026.",
   "en": "Lopes was at the edge of the 2026 flood.",
   "fr": "Lopes était au bord de la crue de 2026."
  },
  "Albazin": {
   "sufixo": "p=zona&lugar=Albazin&",
   "pt": "Albazin ficou na margem da cheia de 2026.",
   "en": "Albazin was at the edge of the 2026 flood.",
   "fr": "Albazin était au bord de la crue de 2026."
  },
  "Sulemane Jafar": {
   "sufixo": "p=zona&lugar=Sulemane%20Jafar&",
   "pt": "Sulemane Jafar ficou na margem da cheia de 2026.",
   "en": "Sulemane Jafar was at the edge of the 2026 flood.",
   "fr": "Sulemane Jafar était au bord de la crue de 2026."
  },
  "Bairro dos Pescadores": {
   "sufixo": "p=zona&lugar=Bairro%20dos%20Pescadores&",
   "pt": "Bairro dos Pescadores ficou na margem da cheia de 2026.",
   "en": "Bairro dos Pescadores was at the edge of the 2026 flood.",
   "fr": "Bairro dos Pescadores était au bord de la crue de 2026."
  },
  "Guava": {
   "sufixo": "p=zona&lugar=Guava&",
   "pt": "Guava ficou fora das zonas de aviso em 2026.",
   "en": "Guava was outside the warning zones in 2026.",
   "fr": "Guava était hors des zones d'alerte en 2026."
  },
  "SARIFA LAND": {
   "sufixo": "p=zona&lugar=SARIFA%20LAND&",
   "pt": "SARIFA LAND ficou fora das zonas de aviso em 2026.",
   "en": "SARIFA LAND was outside the warning zones in 2026.",
   "fr": "SARIFA LAND était hors des zones d'alerte en 2026."
  },
  "Zibine": {
   "sufixo": "p=zona&lugar=Zibine&",
   "pt": "Zibine ficou fora das zonas de aviso em 2026.",
   "en": "Zibine was outside the warning zones in 2026.",
   "fr": "Zibine était hors des zones d'alerte en 2026."
  },
  "T’chale": {
   "sufixo": "p=zona&lugar=T%E2%80%99chale&",
   "pt": "T’chale ficou fora das zonas de aviso em 2026.",
   "en": "T’chale was outside the warning zones in 2026.",
   "fr": "T’chale était hors des zones d'alerte en 2026."
  },
  "Siema": {
   "sufixo": "p=zona&lugar=Siema&",
   "pt": "Siema ficou fora das zonas de aviso em 2026.",
   "en": "Siema was outside the warning zones in 2026.",
   "fr": "Siema était hors des zones d'alerte en 2026."
  },
  "Santa Maria": {
   "sufixo": "p=zona&lugar=Santa%20Maria&",
   "pt": "Santa Maria ficou fora das zonas de aviso em 2026.",
   "en": "Santa Maria was outside the warning zones in 2026.",
   "fr": "Santa Maria était hors des zones d'alerte en 2026."
  },
  "Muemesa": {
   "sufixo": "p=zona&lugar=Muemesa&",
   "pt": "Muemesa ficou fora das zonas de aviso em 2026.",
   "en": "Muemesa was outside the warning zones in 2026.",
   "fr": "Muemesa était hors des zones d'alerte en 2026."
  },
  "Muambe": {
   "sufixo": "p=zona&lugar=Muambe&",
   "pt": "Muambe ficou fora das zonas de aviso em 2026.",
   "en": "Muambe was outside the warning zones in 2026.",
   "fr": "Muambe était hors des zones d'alerte en 2026."
  },
  "Mechise": {
   "sufixo": "p=zona&lugar=Mechise&",
   "pt": "Mechise ficou fora das zonas de aviso em 2026.",
   "en": "Mechise was outside the warning zones in 2026.",
   "fr": "Mechise était hors des zones d'alerte en 2026."
  },
  "Maluco": {
   "sufixo": "p=zona&lugar=Maluco&",
   "pt": "Maluco ficou fora das zonas de aviso em 2026.",
   "en": "Maluco was outside the warning zones in 2026.",
   "fr": "Maluco était hors des zones d'alerte en 2026."
  },
  "Mali": {
   "sufixo": "p=zona&lugar=Mali&",
   "pt": "Mali ficou fora das zonas de aviso em 2026.",
   "en": "Mali was outside the warning zones in 2026.",
   "fr": "Mali était hors des zones d'alerte en 2026."
  },
  "Madzela": {
   "sufixo": "p=zona&lugar=Madzela&",
   "pt": "Madzela ficou fora das zonas de aviso em 2026.",
   "en": "Madzela was outside the warning zones in 2026.",
   "fr": "Madzela était hors des zones d'alerte en 2026."
  },
  "Macumbine": {
   "sufixo": "p=zona&lugar=Macumbine&",
   "pt": "Macumbine ficou fora das zonas de aviso em 2026.",
   "en": "Macumbine was outside the warning zones in 2026.",
   "fr": "Macumbine était hors des zones d'alerte en 2026."
  },
  "Jassua": {
   "sufixo": "p=zona&lugar=Jassua&",
   "pt": "Jassua ficou fora das zonas de aviso em 2026.",
   "en": "Jassua was outside the warning zones in 2026.",
   "fr": "Jassua était hors des zones d'alerte en 2026."
  },
  "Jafar": {
   "sufixo": "p=zona&lugar=Jafar&",
   "pt": "Jafar ficou fora das zonas de aviso em 2026.",
   "en": "Jafar was outside the warning zones in 2026.",
   "fr": "Jafar était hors des zones d'alerte en 2026."
  },
  "Infulene": {
   "sufixo": "p=zona&lugar=Infulene&",
   "pt": "Infulene ficou fora das zonas de aviso em 2026.",
   "en": "Infulene was outside the warning zones in 2026.",
   "fr": "Infulene était hors des zones d'alerte en 2026."
  },
  "Habele": {
   "sufixo": "p=zona&lugar=Habele&",
   "pt": "Habele ficou fora das zonas de aviso em 2026.",
   "en": "Habele was outside the warning zones in 2026.",
   "fr": "Habele était hors des zones d'alerte en 2026."
  },
  "Gundane": {
   "sufixo": "p=zona&lugar=Gundane&",
   "pt": "Gundane ficou fora das zonas de aviso em 2026.",
   "en": "Gundane was outside the warning zones in 2026.",
   "fr": "Gundane était hors des zones d'alerte en 2026."
  },
  "Cimo": {
   "sufixo": "p=zona&lugar=Cimo&",
   "pt": "Cimo ficou fora das zonas de aviso em 2026.",
   "en": "Cimo was outside the warning zones in 2026.",
   "fr": "Cimo était hors des zones d'alerte en 2026."
  },
  "Dique": {
   "sufixo": "p=zona&lugar=Dique&",
   "pt": "Dique ficou fora das zonas de aviso em 2026.",
   "en": "Dique was outside the warning zones in 2026.",
   "fr": "Dique était hors des zones d'alerte en 2026."
  },
  "Cumbeza": {
   "sufixo": "p=zona&lugar=Cumbeza&",
   "pt": "Cumbeza ficou fora das zonas de aviso em 2026.",
   "en": "Cumbeza was outside the warning zones in 2026.",
   "fr": "Cumbeza était hors des zones d'alerte en 2026."
  },
  "Chinguize": {
   "sufixo": "p=zona&lugar=Chinguize&",
   "pt": "Chinguize ficou fora das zonas de aviso em 2026.",
   "en": "Chinguize was outside the warning zones in 2026.",
   "fr": "Chinguize était hors des zones d'alerte en 2026."
  },
  "Chibacuze": {
   "sufixo": "p=zona&lugar=Chibacuze&",
   "pt": "Chibacuze ficou fora das zonas de aviso em 2026.",
   "en": "Chibacuze was outside the warning zones in 2026.",
   "fr": "Chibacuze était hors des zones d'alerte en 2026."
  },
  "Chambeze": {
   "sufixo": "p=zona&lugar=Chambeze&",
   "pt": "Chambeze ficou fora das zonas de aviso em 2026.",
   "en": "Chambeze was outside the warning zones in 2026.",
   "fr": "Chambeze était hors des zones d'alerte en 2026."
  },
  "Canzemane": {
   "sufixo": "p=zona&lugar=Canzemane&",
   "pt": "Canzemane ficou fora das zonas de aviso em 2026.",
   "en": "Canzemane was outside the warning zones in 2026.",
   "fr": "Canzemane était hors des zones d'alerte en 2026."
  },
  "Bitche": {
   "sufixo": "p=zona&lugar=Bitche&",
   "pt": "Bitche ficou fora das zonas de aviso em 2026.",
   "en": "Bitche was outside the warning zones in 2026.",
   "fr": "Bitche était hors des zones d'alerte en 2026."
  },
  "Bambate": {
   "sufixo": "p=zona&lugar=Bambate&",
   "pt": "Bambate ficou fora das zonas de aviso em 2026.",
   "en": "Bambate was outside the warning zones in 2026.",
   "fr": "Bambate était hors des zones d'alerte en 2026."
  },
  "Agostinho": {
   "sufixo": "p=zona&lugar=Agostinho&",
   "pt": "Agostinho ficou fora das zonas de aviso em 2026.",
   "en": "Agostinho was outside the warning zones in 2026.",
   "fr": "Agostinho était hors des zones d'alerte en 2026."
  },
  "Santa Margarida": {
   "sufixo": "p=zona&lugar=Santa%20Margarida&",
   "pt": "Santa Margarida ficou fora das zonas de aviso em 2026.",
   "en": "Santa Margarida was outside the warning zones in 2026.",
   "fr": "Santa Margarida était hors des zones d'alerte en 2026."
  },
  "Rafael": {
   "sufixo": "p=zona&lugar=Rafael&",
   "pt": "Rafael ficou fora das zonas de aviso em 2026.",
   "en": "Rafael was outside the warning zones in 2026.",
   "fr": "Rafael était hors des zones d'alerte en 2026."
  },
  "Mememo": {
   "sufixo": "p=zona&lugar=Mememo&",
   "pt": "Mememo ficou fora das zonas de aviso em 2026.",
   "en": "Mememo was outside the warning zones in 2026.",
   "fr": "Mememo était hors des zones d'alerte en 2026."
  },
  "C. Boquisso": {
   "sufixo": "p=zona&lugar=C.%20Boquisso&",
   "pt": "C. Boquisso ficou fora das zonas de aviso em 2026.",
   "en": "C. Boquisso was outside the warning zones in 2026.",
   "fr": "C. Boquisso était hors des zones d'alerte en 2026."
  },
  "Mapulango": {
   "sufixo": "p=zona&lugar=Mapulango&",
   "pt": "Mapulango ficou fora das zonas de aviso em 2026.",
   "en": "Mapulango was outside the warning zones in 2026.",
   "fr": "Mapulango était hors des zones d'alerte en 2026."
  },
  "V. Coelho": {
   "sufixo": "p=zona&lugar=V.%20Coelho&",
   "pt": "V. Coelho ficou fora das zonas de aviso em 2026.",
   "en": "V. Coelho was outside the warning zones in 2026.",
   "fr": "V. Coelho était hors des zones d'alerte en 2026."
  },
  "Magide": {
   "sufixo": "p=zona&lugar=Magide&",
   "pt": "Magide ficou fora das zonas de aviso em 2026.",
   "en": "Magide was outside the warning zones in 2026.",
   "fr": "Magide était hors des zones d'alerte en 2026."
  },
  "Dr. Gonçalves": {
   "sufixo": "p=zona&lugar=Dr.%20Gon%C3%A7alves&",
   "pt": "Dr. Gonçalves ficou fora das zonas de aviso em 2026.",
   "en": "Dr. Gonçalves was outside the warning zones in 2026.",
   "fr": "Dr. Gonçalves était hors des zones d'alerte en 2026."
  },
  "Mabolana": {
   "sufixo": "p=zona&lugar=Mabolana&",
   "pt": "Mabolana ficou fora das zonas de aviso em 2026.",
   "en": "Mabolana was outside the warning zones in 2026.",
   "fr": "Mabolana était hors des zones d'alerte en 2026."
  },
  "Guamba": {
   "sufixo": "p=zona&lugar=Guamba&",
   "pt": "Guamba ficou fora das zonas de aviso em 2026.",
   "en": "Guamba was outside the warning zones in 2026.",
   "fr": "Guamba était hors des zones d'alerte en 2026."
  },
  "Neves": {
   "sufixo": "p=zona&lugar=Neves&",
   "pt": "Neves ficou fora das zonas de aviso em 2026.",
   "en": "Neves was outside the warning zones in 2026.",
   "fr": "Neves était hors des zones d'alerte en 2026."
  },
  "Zintaba": {
   "sufixo": "p=zona&lugar=Zintaba&",
   "pt": "Zintaba ficou fora das zonas de aviso em 2026.",
   "en": "Zintaba was outside the warning zones in 2026.",
   "fr": "Zintaba était hors des zones d'alerte en 2026."
  },
  "Sebastião Massibe": {
   "sufixo": "p=zona&lugar=Sebasti%C3%A3o%20Massibe&",
   "pt": "Sebastião Massibe ficou fora das zonas de aviso em 2026.",
   "en": "Sebastião Massibe was outside the warning zones in 2026.",
   "fr": "Sebastião Massibe était hors des zones d'alerte en 2026."
  }
 },
 "dicas": {
  "60_mais": {
   "pt": "Se houver alerta: se precisar de ajuda para sair de casa, combine já com um vizinho ou familiar.",
   "en": "If there is an alert: if you need help to leave home, arrange it now with a neighbour or relative.",
   "fr": "En cas d'alerte : si vous avez besoin d'aide pour quitter votre maison, organisez-le dès maintenant avec un voisin ou un proche."
  },
  "menos_18": {
   "pt": "Se houver alerta: fique junto da sua família e siga as instruções dos adultos e das autoridades.",
   "en": "If there is an alert: stay with your family and follow the instructions of adults and the authorities.",
   "fr": "En cas d'alerte : restez avec votre famille et suivez les consignes des adultes et des autorités."
  },
  "agricultor": {
   "pt": "Se houver alerta: leve o gado e guarde as sementes e a colheita em lugar alto.",
   "en": "If there is an alert: move livestock and store seeds and harvest in a high place.",
   "fr": "En cas d'alerte : déplacez le bétail et mettez semences et récoltes en hauteur."
  },
  "pescador": {
   "pt": "Se houver alerta: não vá ao rio de barco enquanto durar o alerta.",
   "en": "If there is an alert: do not go on the river by boat while the alert lasts.",
   "fr": "En cas d'alerte : n'allez pas sur le fleuve en bateau tant que l'alerte dure."
  },
  "comerciante": {
   "pt": "Se houver alerta: guarde a mercadoria em lugar alto.",
   "en": "If there is an alert: store your goods in a high place.",
   "fr": "En cas d'alerte : mettez vos marchandises en hauteur."
  },
  "professor": {
   "pt": "Se houver alerta: combine com a escola como avisar as famílias dos alunos.",
   "en": "If there is an alert: agree with the school how to warn the pupils' families.",
   "fr": "En cas d'alerte : convenez avec l'école de la façon de prévenir les familles des élèves."
  },
  "transporte": {
   "pt": "Se houver alerta: não atravesse estradas nem pontes cobertas de água.",
   "en": "If there is an alert: do not drive across roads or bridges covered by water.",
   "fr": "En cas d'alerte : ne traversez pas les routes ni les ponts recouverts d'eau."
  },
  "lider": {
   "pt": "Se houver alerta: partilhe este aviso com a sua comunidade.",
   "en": "If there is an alert: share this warning with your community.",
   "fr": "En cas d'alerte : partagez cet avis avec votre communauté."
  },
  "protecao_civil": {
   "pt": "Se houver alerta: partilhe este aviso com a sua equipa e a comunidade.",
   "en": "If there is an alert: share this warning with your team and the community.",
   "fr": "En cas d'alerte : partagez cet avis avec votre équipe et la communauté."
  }
 }
};
