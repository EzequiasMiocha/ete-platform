"""Testes do registo das visitas (visitas.py), sem o navegador e numa base de dados temporária.

    cd plataforma && python testar_visitas.py

Verifica: o tipo de aparelho a partir do navegador (telemóvel, tablet, computador, robô); a origem da
ligação (só uma palavra curta); que só se guardam os campos permitidos (nada de nomes, números, IP ou
texto livre); gravar e ler na base de dados; as contas do painel da equipa (pessoas, visitas, páginas,
primeira vez ou regresso, percurso de cada visita, robôs fora das contas); e a leitura do Supabase às
páginas de 1000 linhas.
"""

import os
import sqlite3
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(tempfile.mkdtemp()) / "visitas_teste.db"
os.environ["ETE_SUBSCRITORES_DB"] = str(BASE)
os.environ["ETE_SUBSCRITORES"] = "sqlite"

import contas
import visitas as V

falhas = 0


def verificar(nome: str, condicao: bool, detalhe: str = "") -> None:
    global falhas
    falhas += 0 if condicao else 1
    print(f"{'ok   ' if condicao else 'FALHA'} {nome}" + (f"  ({detalhe})" if detalhe and not condicao else ""))


ANDROID = "Mozilla/5.0 (Linux; Android 13; SM-A135F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36"
IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
TABLET = "Mozilla/5.0 (Linux; Android 12; SM-X200) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
WINDOWS = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
VIGIA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/131.0 Safari/537.36"

# the device and the origin
verificar("telemóveis Android e iPhone", V.aparelho(ANDROID) == "telemóvel" and V.aparelho(IPHONE) == "telemóvel")
verificar("tablet e computador", V.aparelho(TABLET) == "tablet" and V.aparelho(WINDOWS) == "computador")
verificar("o vigia e os motores de busca são robôs", V.aparelho(VIGIA) == V.ROBO and V.aparelho("Googlebot/2.1") == V.ROBO)
verificar("o vigia é robô pela ligação, mesmo com um navegador normal", V.aparelho(WINDOWS, "vigia") == V.ROBO)
verificar("sem navegador: desconhecido", V.aparelho("") == "desconhecido")
verificar("origem dita na ligação", V.origem({"origem": "WhatsApp"}) == "whatsapp" and V.origem({"utm_source": "linkedin"}) == "linkedin"
          and V.origem({"fbclid": "abc"}) == "facebook" and V.origem({}) == "")
verificar("a origem é só uma palavra curta", V.origem({"origem": "<script>alert(1)</script>" + "x" * 50}) == "scriptalert1script" + "x" * 12)

# only the allowed fields, cleaned
pessoa, outra, robo = V.novo_id(), V.novo_id(), V.novo_id()
r = V.linha(pessoa, V.novo_id(8), "entrada", "inicio", lingua="en", aparelho_="telemóvel")
verificar("uma linha tem só os campos da tabela", list(r) == V.CAMPOS)
r = V.linha("ezequias@gmail.com", "84 123 4567", "apagar", "inicio", "Machubo\x00\n" + "a" * 100, lingua="xx")
verificar("números que não são aleatórios não entram", r["visitante"] == "" and r["sessao"] == "")
verificar("evento, língua e lugar limpos", r["evento"] == "pagina" and r["lingua"] == "pt" and r["detalhe"] == ("Machubo" + "a" * 53))

# writing and reading
inicio = datetime(2026, 12, 20, 8, 0, tzinfo=timezone.utc)
s1, s2, s3, s4 = (V.novo_id(8) for _ in range(4))
linhas = [  # day 1: a person on a phone opens three pages, a robot opens one
    V.linha(pessoa, s1, "entrada", "inicio", lingua="pt", aparelho_="telemóvel", origem_="whatsapp", quando=inicio),
    V.linha(pessoa, s1, "pagina", "cheias", lingua="pt", aparelho_="telemóvel", origem_="whatsapp", quando=inicio + timedelta(minutes=2)),
    V.linha(pessoa, s1, "pagina", "zona", "Machubo", lingua="pt", aparelho_="telemóvel", origem_="whatsapp", quando=inicio + timedelta(minutes=5)),
    V.linha(robo, s3, "entrada", "inicio", aparelho_=V.ROBO, quando=inicio + timedelta(hours=1)),
    # day 2: the same person comes back; another person on a computer, in English
    V.linha(pessoa, s2, "entrada", "agua", lingua="pt", aparelho_="telemóvel", quando=inicio + timedelta(days=1)),
    V.linha(outra, s4, "entrada", "inicio", lingua="en", aparelho_="computador", origem_="linkedin", quando=inicio + timedelta(days=1, hours=2)),
    V.linha(outra, s4, "pagina", "zona", "Macaneta", lingua="en", aparelho_="computador", origem_="linkedin", quando=inicio + timedelta(days=1, hours=2, minutes=1)),
]
for linha_ in linhas:
    V.registar(linha_, esperar=True)
registos = V.ler()
verificar("grava e lê todas as linhas, da mais antiga à mais recente", len(registos) == 7 and registos["quando_utc"].is_monotonic_increasing, str(len(registos)))
verificar("lê só desde uma data", len(V.ler(inicio + timedelta(days=1))) == 3)
with sqlite3.connect(BASE) as ligacao:
    colunas = [c[1] for c in ligacao.execute("PRAGMA table_info(visitas)")]
verificar("a tabela não tem colunas para nomes, números ou IP", colunas == V.CAMPOS, str(colunas))
V.registar({"id": "x"}, esperar=False)                          # a background write that fails must not raise
verificar("gravar à parte não deixa erros na página", True)

# the panel
p = V.resumo(registos)
verificar("2 pessoas e 3 visitas (o robô fica fora)", p["pessoas"] == 2 and p["visitas"] == 3, f"{p['pessoas']} pessoas, {p['visitas']} visitas")
verificar("6 páginas, 2 por visita", p["paginas"] == 6 and p["por_visita"] == 2.0, f"{p['paginas']}, {p['por_visita']}")
verificar("67% das visitas num telemóvel", p["telemovel"] == 67, str(p["telemovel"]))
verificar("2 pessoas novas; a visita do dia 2 é um regresso", p["novas"] == 2 and sorted(p["registo"]["Primeira vez"]) == ["regressou", "sim", "sim"])
percurso = p["registo"].loc[p["registo"]["Páginas"] == 3, "Percurso"].iloc[0]
verificar("o percurso de uma visita, pela ordem", percurso == "Início → Cheias → Página de um lugar (Machubo)", percurso)
verificar("lugares mais abertos", dict(zip(p["lugares"]["Lugar"], p["lugares"]["Vezes"])) == {"Machubo": 1, "Macaneta": 1})
verificar("línguas, aparelhos e origens contam visitas", dict(zip(p["linguas"]["Língua"], p["linguas"]["Visitas"])) == {"PT": 2, "EN": 1}
          and dict(zip(p["origens"]["Origem"], p["origens"]["Visitas"])) == {"whatsapp": 1, "directa ou sem indicação": 1, "linkedin": 1})
hoje = datetime.now(timezone.utc).astimezone(__import__("zoneinfo").ZoneInfo("Africa/Maputo")).date()
dias_ = p["por_dia"]
verificar("visitas por dia, com zero nos dias sem visitas, até hoje", list(dias_["visitas"][:2]) == [1, 2] and list(dias_["pessoas"][:2]) == [1, 2]
          and (dias_["visitas"][2:] == 0).all() and dias_["dia"].iloc[-1] == hoje and len(dias_) == (hoje - dias_["dia"].iloc[0]).days + 1,
          str(dias_.head(3).to_dict("list")))
verificar("com os robôs, conta mais uma visita", V.resumo(registos, robos=True)["visitas"] == 4)
d2 = V.resumo(registos, desde=inicio + timedelta(days=1))
verificar("só o dia 2: o regresso não conta como pessoa nova", d2["visitas"] == 2 and d2["novas"] == 1, f"{d2['visitas']}, {d2['novas']}")
verificar("sem visitas, o painel mostra zeros", V.resumo(registos.iloc[0:0])["visitas"] == 0)
verificar("o registo mostra só o começo do número da pessoa", p["registo"]["Pessoa"].str.len().max() == 6)


# reading from Supabase: pages of 1000 rows until a shorter one
class Resposta:
    def __init__(self, dados):
        self.dados = dados

    def raise_for_status(self):
        pass

    def json(self):
        return self.dados


class SessaoFalsa:
    def __init__(self, total):
        self.linhas = [V.linha(pessoa, s1, "pagina", "inicio", quando=inicio + timedelta(seconds=i)) for i in range(total)]
        self.pedidos = []

    def get(self, url, headers=None, timeout=None):
        self.pedidos.append(url)
        inicio_ = int(url.split("offset=")[1])
        return Resposta(self.linhas[inicio_:inicio_ + V.PAGINA_SUPABASE])


os.environ.update({"SUPABASE_URL": "https://exemplo.supabase.co", "SUPABASE_SERVICE_KEY": "chave-de-teste"})
falsa = SessaoFalsa(2345)
lidas = V.ler(inicio, base=contas.TabelaSupabase("visitas", V.CAMPOS, "id", sessao=falsa))
verificar("Supabase: lê 2345 linhas em 3 pedidos", len(lidas) == 2345 and len(falsa.pedidos) == 3, f"{len(lidas)} linhas, {len(falsa.pedidos)} pedidos")
verificar("Supabase: pede por ordem e desde a data", all("order=quando_utc.asc" in u and "quando_utc=gte.2026-12-20T08%3A00%3A00%2B00%3A00" in u for u in falsa.pedidos),
          falsa.pedidos[0])

print("VISITAS SEM ERROS" if not falhas else f"{falhas} ERRO(S)")
sys.exit(1 if falhas else 0)
