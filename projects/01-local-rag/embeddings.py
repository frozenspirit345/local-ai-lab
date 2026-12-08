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

    vectors = _embed_texts(
        [f"search_document: {chunk.text}" for chunk in ordered_chunks], timeout=timeout
    )
    return [
        EmbeddedChunk(chunk, vector)
        for chunk, vector in zip(ordered_chunks, vectors, strict=True)
    ]


def embed_query(question: str, *, timeout: float = 30.0) -> tuple[float, ...]:
    """Gera o vetor de uma pergunta para a busca por similaridade."""
    question = question.strip()
    if not question:
        raise ValueError("A pergunta deve conter texto.")

    return _embed_texts([f"search_query: {question}"], timeout=timeout)[0]


def _embed_texts(inputs: list[str], *, timeout: float) -> list[tuple[float, ...]]:
    body = json.dumps({
        "model": MODEL,
        "input": inputs,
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
    if len(vectors) != len(inputs):
        raise EmbeddingError(
            f"Resposta inválida do Ollama. Esperava {len(inputs)} vetores e recebeu {len(vectors)}."
        )

    validated_vectors = []
    for index, vector in enumerate(vectors, start=1):
        if not isinstance(vector, list) or len(vector) != EMBEDDING_DIMENSION:
            raise EmbeddingError(
                f"Resposta inválida do Ollama. O vetor {index} deve ter dimensão {EMBEDDING_DIMENSION}."
            )
        if not all(isinstance(value, float) and isfinite(value) for value in vector):
            raise EmbeddingError(
                f"Resposta inválida do Ollama. O vetor {index} contém um valor que não é um número finito."
            )
        validated_vectors.append(tuple(vector))

    return validated_vectors
