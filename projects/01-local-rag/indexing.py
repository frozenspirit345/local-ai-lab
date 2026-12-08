from collections.abc import Iterable
from hashlib import file_digest, sha256
import json
from pathlib import Path

from chromadb.api import ClientAPI
from chromadb.utils.batch_utils import create_batches

from embeddings import MODEL, EmbeddedChunk


COLLECTION_NAME = "local_rag"


def pdf_document_id(path: str | Path) -> str:
    """Identifica o documento pelo conteúdo do arquivo PDF."""
    with Path(path).open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def index_chunks(
    client: ClientAPI,
    document_id: str,
    chunks: Iterable[EmbeddedChunk],
    *,
    chunk_size: int,
    overlap: int,
) -> list[str]:
    """Persiste os vetores recebidos e devolve os IDs na ordem dos trechos."""
    if not document_id.strip():
        raise ValueError("O identificador do documento deve ser preenchido.")

    configuration = json.dumps([document_id, MODEL, chunk_size, overlap]).encode("utf-8")
    prefix = sha256(configuration).hexdigest()
    ids = []
    vectors = []
    documents = []
    metadatas = []
    for position, item in enumerate(chunks):
        ids.append(f"{prefix}:{position}")
        vectors.append(list(item.vector))
        documents.append(item.chunk.text)
        metadatas.append({
            "document_id": document_id,
            "page_number": item.chunk.page_number,
            "chunk_index": position,
            "chunk_size": chunk_size,
            "overlap": overlap,
            "embedding_model": MODEL,
        })

    if not ids:
        return []

    collection = client.get_or_create_collection(COLLECTION_NAME, embedding_function=None)
    for batch_ids, batch_vectors, batch_metadatas, batch_documents in create_batches(
        api=client, ids=ids, embeddings=vectors, metadatas=metadatas, documents=documents
    ):
        collection.upsert(
            ids=batch_ids,
            embeddings=batch_vectors,
            metadatas=batch_metadatas,
            documents=batch_documents,
        )

    return ids
