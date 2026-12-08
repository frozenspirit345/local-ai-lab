from collections.abc import Iterable
from contextlib import closing
from dataclasses import dataclass
from http.client import HTTPConnection, HTTPException
import json
from math import isfinite

from chunking import TextChunk


MODEL = "nomic-embed-text"
EMBEDDING_DIMENSION = 768


@dataclass(frozen=True)
class EmbeddedChunk:
    chunk: TextChunk
    vector: tuple[float, ...]


class EmbeddingError(RuntimeError):
    """Falha ao gerar ou validar embeddings no Ollama local."""


def embed_chunks(
    chunks: Iterable[TextChunk], *, timeout: float = 30.0
) -> list[EmbeddedChunk]:
    """Gera um vetor por trecho, na ordem recebida."""
    ordered_chunks = list(chunks)
    if not ordered_chunks:
        return []

    body = json.dumps({
        "model": MODEL,
        "input": [f"search_document: {chunk.text}" for chunk in ordered_chunks],
        "truncate": False,
    }).encode("utf-8")

    try:
        with closing(HTTPConnection("127.0.0.1", 11434, timeout=timeout)) as connection:
            connection.request("POST", "/api/embed", body, {"Content-Type": "application/json"})
            with connection.getresponse() as response:
                if response.status != 200:
                    raise EmbeddingError(
                        f"Ollama retornou HTTP {response.status}. "
                        f"Verifique o endpoint /api/embed e o modelo {MODEL}."
                    )
                data = json.loads(response.read(), parse_int=float)
    except TimeoutError as error:
        raise EmbeddingError("Tempo limite excedido ao solicitar embeddings ao Ollama.") from error
    except OSError as error:
        raise EmbeddingError("Ollama indisponível em 127.0.0.1:11434. Verifique se está em execução.") from error
    except (HTTPException, ValueError) as error:
        raise EmbeddingError("Resposta inválida do Ollama ao solicitar embeddings.") from error

    if not isinstance(data, dict) or not isinstance(data.get("embeddings"), list):
        raise EmbeddingError("Resposta inválida do Ollama. Esperava uma lista de embeddings.")

    vectors = data["embeddings"]
    if len(vectors) != len(ordered_chunks):
        raise EmbeddingError(
            f"Resposta inválida do Ollama. Esperava {len(ordered_chunks)} vetores e recebeu {len(vectors)}."
        )

    embedded_chunks = []
    for index, (chunk, vector) in enumerate(zip(ordered_chunks, vectors, strict=True), start=1):
        if not isinstance(vector, list) or len(vector) != EMBEDDING_DIMENSION:
            raise EmbeddingError(
                f"Resposta inválida do Ollama. O vetor {index} deve ter dimensão {EMBEDDING_DIMENSION}."
            )
        if not all(isinstance(value, float) and isfinite(value) for value in vector):
            raise EmbeddingError(
                f"Resposta inválida do Ollama. O vetor {index} contém um valor que não é um número finito."
            )
        embedded_chunks.append(EmbeddedChunk(chunk, tuple(vector)))

    return embedded_chunks
