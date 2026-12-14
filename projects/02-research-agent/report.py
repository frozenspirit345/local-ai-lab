import argparse
import json
import sys
from typing import TextIO

from research import SearchResult


def load_results(stream: TextIO) -> list[SearchResult]:
    records = json.load(stream)
    if not isinstance(records, list):
        raise ValueError("esperado um array de resultados da busca")

    results: list[SearchResult] = []
    fields = {"title", "identifier", "excerpt"}
    for record in records:
        if (
            not isinstance(record, dict)
            or record.keys() != fields
            or not all(isinstance(value, str) for value in record.values())
        ):
            raise ValueError("cada resultado precisa de title, identifier e excerpt como texto")
        results.append(SearchResult(**record))
    return results


def format_report(results: list[SearchResult]) -> str:
    lines = ["# Relatório de pesquisa", ""]
    if not results:
        lines.append("Nenhuma correspondência nas fontes locais.")
        return "\n".join(lines)

    lines.extend(["## Trechos", ""])
    lines.extend(f"- {item.excerpt} (`{item.identifier}`)" for item in results)
    sources = {item.identifier: item.title for item in results}
    lines.extend(["", "## Fontes", ""])
    lines.extend(f"- {title} (`{identifier}`)" for identifier, title in sources.items())
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Gera um relatório Markdown com os resultados JSON recebidos pela entrada padrão."
    )
    parser.parse_args()
    try:
        results = load_results(sys.stdin)
    except ValueError as error:
        parser.error(f"JSON da busca inválido: {error}")

    print(format_report(results))


if __name__ == "__main__":
    main()
