from typing import cast

from chromadb.api import ClientAPI
from chromadb.api.types import Where
from chromadb.errors import NotFoundError

from chunking import TextChunk
from embeddings import MODEL, embed_query
from indexing import COLLECTION_NAME


def retrieve_chunks(
    client: ClientAPI,
    document_id: str,
    question: str,
    *,
    chunk_size: int,
    overlap: int,
    top_k: int = 5,
) -> list[TextChunk]:
    """Retorna até `top_k` trechos na ordem de similaridade do ChromaDB."""
    if top_k <= 0:
        raise ValueError("top_k deve ser positivo.")
    if not question.strip():
        return []

    try:
        collection = client.get_collection(COLLECTION_NAME, embedding_function=None)
    except NotFoundError:
        return []

    selection: Where = {"$and": [
        {"document_id": document_id},
        {"embedding_model": MODEL},
        {"chunk_size": chunk_size},
        {"overlap": overlap},
    ]}
    if not collection.get(where=selection, limit=1, include=[])["ids"]:
        return []

    result = collection.query(
        query_embeddings=[list(embed_query(question))],
        where=selection,
        n_results=top_k,
        include=["documents", "metadatas"],
    )
    documents = result["documents"]
    metadatas = result["metadatas"]
    if documents is None or metadatas is None:
        raise RuntimeError("O ChromaDB não retornou os textos e metadados solicitados.")

    return [
        TextChunk(cast(int, metadata["page_number"]), text)
        for text, metadata in zip(documents[0], metadatas[0], strict=True)
    ]
