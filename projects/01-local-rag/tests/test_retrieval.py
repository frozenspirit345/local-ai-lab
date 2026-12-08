from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import chromadb
from chromadb.config import Settings

from chunking import TextChunk, chunk_pages
from embeddings import EmbeddedChunk
from extract_pdf import extract_pages
from indexing import COLLECTION_NAME, index_chunks, pdf_document_id
from retrieval import retrieve_chunks
from test_extract_pdf import write_test_pdf


QUESTION = "What is the capital of Japan?"
ANSWER_PAGE = "Tokyo is the capital city of Japan. It is the seat of the Japanese government."
CHOCOLATE_PAGE = "Chocolate is made from roasted cacao beans and is used in desserts."
PRIMARY = {"chunk_size": 160, "overlap": 5}
ALTERNATIVE = {"chunk_size": 40, "overlap": 10}


def create_test_pdfs(directory: Path) -> tuple[Path, Path]:
    first = directory / "geography.pdf"
    write_test_pdf(
        first,
        "Coral reefs are marine ecosystems that support many ocean species.",
        ANSWER_PAGE,
        CHOCOLATE_PAGE,
    )
    second = directory / "travel.pdf"
    write_test_pdf(
        second,
        "A travel guide covers trains, museums, and restaurants in Tokyo, Japan.",
        "Visitors can take a ferry across the bay and walk along the waterfront.",
    )
    return first, second


class RetrieveChunksTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = Path(self.enterContext(TemporaryDirectory()))
        self.client = self.enterContext(closing(chromadb.PersistentClient(
            path=directory / "chroma", settings=Settings(anonymized_telemetry=False)
        )))
        self.embed = self.enterContext(patch("retrieval.embed_query", return_value=(0.0,) * 768))
        self.pdfs = create_test_pdfs(directory)
        self.ids = tuple(pdf_document_id(path) for path in self.pdfs)

    def index_test_pdfs(self) -> dict[tuple[str, int], list[TextChunk]]:
        selections = {}
        coordinates = {1: 4.0, 2: 0.0, 3: 1.0}
        first, second = self.pdfs
        for path, config in [(first, PRIMARY), (first, ALTERNATIVE), (second, PRIMARY)]:
            document_id = pdf_document_id(path)
            chunks = chunk_pages(extract_pages(path), **config)
            vectors = [
                EmbeddedChunk(chunk, (coordinates[chunk.page_number],) * 768)
                for chunk in chunks
            ]
            index_chunks(self.client, document_id, vectors, **config)
            selections[document_id, config["chunk_size"]] = chunks
        return selections

    def test_pergunta_conhecida_retorna_pagina_esperada_e_respeita_top_k(self) -> None:
        self.index_test_pdfs()

        self.assertEqual(
            retrieve_chunks(self.client, self.ids[0], QUESTION, top_k=2, **PRIMARY),
            [TextChunk(2, ANSWER_PAGE), TextChunk(3, CHOCOLATE_PAGE)],
        )
        self.embed.assert_called_once_with(QUESTION)

    def test_filtra_documento_e_configuracao_mesmo_quando_top_k_e_maior(self) -> None:
        selections = self.index_test_pdfs()

        for document_id, config in [
            (self.ids[0], PRIMARY), (self.ids[0], ALTERNATIVE), (self.ids[1], PRIMARY)
        ]:
            with self.subTest(document_id=document_id, config=config):
                result = retrieve_chunks(self.client, document_id, QUESTION, top_k=30, **config)
                self.assertCountEqual(result, selections[document_id, config["chunk_size"]])

    def test_exclui_trecho_de_outro_modelo(self) -> None:
        self.index_test_pdfs()
        collection = self.client.get_collection(COLLECTION_NAME, embedding_function=None)
        collection.add(
            ids=["outro-modelo"], documents=["Trecho de outro modelo"], embeddings=[[0.0] * 768],
            metadatas=[{
                "document_id": self.ids[0], "embedding_model": "outro-modelo",
                "page_number": 99, **PRIMARY,
            }],
        )

        result = retrieve_chunks(self.client, self.ids[0], QUESTION, top_k=30, **PRIMARY)
        self.assertCountEqual([chunk.page_number for chunk in result], [1, 2, 3])

    def test_pergunta_vazia_nao_solicita_embedding(self) -> None:
        self.index_test_pdfs()

        self.assertEqual(retrieve_chunks(self.client, self.ids[0], " \n\t", **PRIMARY), [])
        self.embed.assert_not_called()

    def test_selecao_sem_registros_nao_solicita_embedding(self) -> None:
        self.index_test_pdfs()

        for document_id, size, overlap in [
            ("ausente", 160, 5), (self.ids[0], 160, 10), (self.ids[0], 40, 5)
        ]:
            with self.subTest(document_id=document_id, size=size, overlap=overlap):
                self.assertEqual(retrieve_chunks(
                    self.client, document_id, QUESTION, chunk_size=size, overlap=overlap
                ), [])
        self.embed.assert_not_called()

    def test_banco_sem_colecao_nao_solicita_embedding(self) -> None:
        self.assertEqual(retrieve_chunks(self.client, self.ids[0], QUESTION, **PRIMARY), [])
        self.embed.assert_not_called()

    def test_rejeita_top_k_nao_positivo(self) -> None:
        with self.assertRaisesRegex(ValueError, "top_k deve ser positivo"):
            retrieve_chunks(self.client, self.ids[0], QUESTION, top_k=0, **PRIMARY)
        self.embed.assert_not_called()
