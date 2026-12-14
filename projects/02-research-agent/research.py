import argparse
from collections.abc import Iterable
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import unicodedata


SOURCES_PATH = Path(__file__).with_name("sources.json")
STOP_WORDS = frozenset(
    "a ao aos as com da das de do dos e em na nas no nos o os para por qual quais "
    "quando quanto que se um uma".split()
)


@dataclass(frozen=True)
class Source:
    title: str
    identifier: str
    text: str


@dataclass(frozen=True)
class SearchResult:
    title: str
    identifier: str
    excerpt: str


def load_sources() -> list[Source]:
    with SOURCES_PATH.open(encoding="utf-8") as file:
        return [Source(**source) for source in json.load(file)]


def words(text: str) -> set[str]:
    decomposed = unicodedata.normalize("NFD", text.casefold())
    without_accents = "".join(char for char in decomposed if not unicodedata.combining(char))
    return set(re.findall(r"[^\W_]+", without_accents))


def search_sources(question: str, sources: Iterable[Source]) -> list[SearchResult]:
    """Retorna as linhas que contêm todos os termos relevantes da pergunta."""
    terms = words(question) - STOP_WORDS
    if not terms:
        return []

    return [
        SearchResult(source.title, source.identifier, excerpt)
        for source in sources
        for excerpt in source.text.splitlines()
        if terms <= words(excerpt)
    ]


def results_to_dict(results: Iterable[SearchResult]) -> list[dict[str, str]]:
    """Converte os resultados em registros com título, identificador e trecho."""
    return [asdict(result) for result in results]


def main() -> None:
    parser = argparse.ArgumentParser(description="Pesquisa uma pergunta nas fontes locais de exemplo.")
    parser.add_argument("pergunta", help="pergunta a pesquisar, entre aspas")
    parser.add_argument("--json", action="store_true", help="emite os resultados como JSON")
    args = parser.parse_args()
    results = search_sources(args.pergunta, load_sources())

    if args.json:
        print(json.dumps(results_to_dict(results)))
        return

    if not results:
        print("Nenhuma correspondência nas fontes locais.")
        return

    for result in results:
        print(f"Título: {result.title}\nIdentificador: {result.identifier}\nTrecho: {result.excerpt}")


if __name__ == "__main__":
    main()
