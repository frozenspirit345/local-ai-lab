import argparse
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PyPdfError


@dataclass(frozen=True)
class PageText:
    page_number: int
    text: str


class PdfExtractionError(ValueError):
    """Falha ao obter texto de um PDF."""


def extract_pages(path: str | Path) -> list[PageText]:
    """Retorna o texto de cada página na ordem original, a partir de 1."""
    try:
        with Path(path).open("rb") as stream:
            reader = PdfReader(stream, strict=True)
            pages = [
                PageText(page_number, page.extract_text())
                for page_number, page in enumerate(reader.pages, start=1)
            ]
    except OSError as error:
        raise PdfExtractionError("Não foi possível abrir ou ler o arquivo PDF.") from error
    except (PyPdfError, ValueError) as error:
        raise PdfExtractionError("PDF inválido ou ilegível.") from error

    if not any(page.text.strip() for page in pages):
        raise PdfExtractionError(
            "PDF sem texto extraível. Documentos digitalizados podem exigir OCR."
        )

    return pages


def main() -> None:
    parser = argparse.ArgumentParser(description="Extrai o texto de um PDF por página.")
    parser.add_argument("pdf", type=Path, help="caminho do arquivo PDF")
    args = parser.parse_args()

    try:
        pages = extract_pages(args.pdf)
    except PdfExtractionError as error:
        parser.exit(1, f"Erro: {error}\n")

    for page in pages:
        print(f"Página {page.page_number}\n{page.text}")


if __name__ == "__main__":
    main()
