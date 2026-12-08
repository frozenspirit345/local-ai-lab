from collections.abc import Iterable
from dataclasses import dataclass

from extract_pdf import PageText


@dataclass(frozen=True)
class TextChunk:
    page_number: int
    text: str


def chunk_pages(
    pages: Iterable[PageText], *, chunk_size: int = 1000, overlap: int = 150
) -> list[TextChunk]:
    """Divide cada página em trechos de até `chunk_size` caracteres."""
    if chunk_size <= 0:
        raise ValueError("O tamanho do trecho deve ser positivo.")
    if not 0 <= overlap < chunk_size:
        raise ValueError("A sobreposição deve ser não negativa e menor que o tamanho do trecho.")

    chunks: list[TextChunk] = []
    step = chunk_size - overlap
    for page in pages:
        text = page.text
        if not text.strip():
            continue

        for start in range(0, len(text), step):
            end = start + chunk_size
            chunks.append(TextChunk(page.page_number, text[start:end]))
            if end >= len(text):
                break

    return chunks
