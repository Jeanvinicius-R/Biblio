import requests
import random
from urllib.parse import quote
from typing import Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher


# -------------------------
# FUNÇÃO BASE (API)
# -------------------------
def _buscar_livros(parametro: str, valor: str) -> list | None:
    from urllib.parse import quote

    # quebra nome em partes (machado, assis)
    partes = valor.split()

    try:
        for parte in partes:
            url = f"https://openlibrary.org/search.json?{parametro}={quote(parte)}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            livros = data.get("docs", [])
            if livros:
                return livros[:5]

        return []

    except Exception as e:
        print("ERRO NA API:", e)
        return None


# -------------------------
# FORMATADORES
# -------------------------
def _formatar_titulo_autor(livro: dict) -> str:
    autores = ", ".join(livro.get("author_name", ["Desconhecido"]))
    titulo = livro.get("title", "Sem título")
    return f"📚 {titulo} | ✍️ {autores}"


def _formatar_titulo_ano(livro: dict) -> str:
    titulo = livro.get("title", "Sem título")
    ano = livro.get("first_publish_year", "Ano desconhecido")
    return f"📚 {titulo} ({ano})"


# -------------------------
# MENSAGENS PADRÃO
# -------------------------
MENSAGEM_ERRO = "⚠️ Não consegui acessar a base de livros agora. Tente novamente."
MENSAGEM_SEM_RESULTADO = "📚 Não encontrei resultados para sua busca."


# -------------------------
# BUSCAR POR TÍTULO
# -------------------------
class ActionBuscarPorTitulo(Action):

    def name(self) -> Text:
        return "action_buscar_por_titulo"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict) -> List[Dict]:

        titulo = next(tracker.get_latest_entity_values("titulo"), None)

        if not titulo:
            dispatcher.utter_message(text="📖 Qual é o título do livro?")
            return []

        livros = _buscar_livros("title", titulo)

        if livros is None:
            dispatcher.utter_message(text=MENSAGEM_ERRO)
            return []

        if not livros:
            dispatcher.utter_message(text=MENSAGEM_SEM_RESULTADO)
            return []

        mensagens = [_formatar_titulo_autor(l) for l in livros]

        dispatcher.utter_message(
            text="📚 Aqui estão alguns livros:\n\n" + "\n".join(mensagens)
        )
        return []


# -------------------------
# BUSCAR POR AUTOR
# -------------------------
class ActionBuscarPorAutor(Action):

    def name(self) -> Text:
        return "action_buscar_por_autor"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict) -> List[Dict]:

        autor = next(tracker.get_latest_entity_values("autor"), None)

        if not autor:
            dispatcher.utter_message(text="✍️ Qual autor você quer?")
            return []

        livros = _buscar_livros("author", autor)

        if livros is None:
            dispatcher.utter_message(text=MENSAGEM_ERRO)
            return []

        if not livros:
            dispatcher.utter_message(text=MENSAGEM_SEM_RESULTADO)
            return []

        mensagens = [_formatar_titulo_ano(l) for l in livros]

        dispatcher.utter_message(
            text=f"📚 Livros de {autor}:\n\n" + "\n".join(mensagens)
        )
        return []


# -------------------------
# BUSCAR POR ASSUNTO
# -------------------------
class ActionBuscarPorAssunto(Action):

    def name(self) -> Text:
        return "action_buscar_por_assunto"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict) -> List[Dict]:

        assunto = next(tracker.get_latest_entity_values("assunto"), None)

        if not assunto:
            dispatcher.utter_message(text="📌 Qual assunto você quer?")
            return []

        livros = _buscar_livros("subject", assunto)

        if livros is None:
            dispatcher.utter_message(text=MENSAGEM_ERRO)
            return []

        if not livros:
            dispatcher.utter_message(text=MENSAGEM_SEM_RESULTADO)
            return []

        mensagens = [_formatar_titulo_autor(l) for l in livros]

        dispatcher.utter_message(
            text=f"📚 Livros sobre {assunto}:\n\n" + "\n".join(mensagens)
        )
        return []


# -------------------------
# RECOMENDAÇÃO
# -------------------------
class ActionRecomendarLivro(Action):

    def name(self) -> Text:
        return "action_recomendar_livro"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict) -> List[Dict]:

        recomendacoes = [
            "Dom Casmurro - Machado de Assis",
            "1984 - George Orwell",
            "O Pequeno Príncipe - Antoine de Saint-Exupéry",
            "A Revolução dos Bichos - George Orwell",
            "O Hobbit - J.R.R. Tolkien"
        ]

        dispatcher.utter_message(
            text="✨ Recomendo:\n\n" + random.choice(recomendacoes)
        )
        return []


# -------------------------
# SINOPSE
# -------------------------
class ActionSinopseLivro(Action):

    def name(self) -> Text:
        return "action_sinopse_livro"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict) -> List[Dict]:

        titulo = next(tracker.get_latest_entity_values("titulo"), None)

        if not titulo:
            dispatcher.utter_message(text="📖 Qual livro você quer a sinopse?")
            return []

        sinopses = {
            "dom casmurro": "Bentinho narra sua vida e o ciúme em relação a Capitu.",
            "1984": "Um regime totalitário controla toda a sociedade.",
            "o pequeno príncipe": "Uma história sobre amor, amizade e essência da vida.",
            "it": "Um grupo enfrenta um ser maligno em forma de palhaço.",
            "o hobbit": "Bilbo embarca em uma jornada cheia de aventuras.",
        }

        chave = titulo.lower().strip()

        if chave in sinopses:
            dispatcher.utter_message(
                text=f"📖 Sinopse de {titulo}:\n\n{sinopses[chave]}"
            )
        else:
            dispatcher.utter_message(
                text=f"📚 Não tenho sinopse de '{titulo}', mas recomendo a leitura!"
            )

        return []