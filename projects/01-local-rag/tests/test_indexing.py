from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import chromadb
from chromadb.config import Settings

from chunking import TextChunk
from embeddings import EmbeddedChunk
from indexing import COLLECTION_NAME, index_chunks, pdf_document_id


class IndexChunksTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = Path(self.enterContext(TemporaryDirectory()))
        self.path = self.directory / "chroma"
        self.settings = Settings(anonymized_telemetry=False)

    def test_persiste_e_reabre_sem_duplicar_registros(self) -> None:
        chunks = [
            EmbeddedChunk(TextChunk(1, "Mesmo texto"), (0.125,) * 768),
            EmbeddedChunk(TextChunk(1, "Mesmo texto"), (0.25,) * 768),
            EmbeddedChunk(TextChunk(3, "Outro texto"), (0.5,) * 768),
        ]
        with closing(chromadb.PersistentClient(path=self.path, settings=self.settings)) as client:
            ids = index_chunks(client, "doc", chunks, chunk_size=30, overlap=5)
            repeated_ids = index_chunks(client, "doc", iter(chunks), chunk_size=30, overlap=5)
            self.assertEqual(repeated_ids, ids)

        with closing(chromadb.PersistentClient(path=self.path, settings=self.settings)) as client:
            collection = client.get_collection(COLLECTION_NAME, embedding_function=None)
            self.assertEqual(collection.count(), 3)
            result = collection.get(include=["documents", "metadatas", "embeddings"])

        records = dict(zip(result["ids"], zip(
            result["documents"], result["metadatas"], result["embeddings"], strict=True
        ), strict=True))
        for position, (id_, item) in enumerate(zip(ids, chunks, strict=True)):
            text, metadata, vector = records[id_]
            self.assertEqual(text, item.chunk.text)
            self.assertEqual(metadata["document_id"], "doc")
            self.assertEqual(metadata["page_number"], item.chunk.page_number)
            self.assertEqual(metadata["chunk_index"], position)
            self.assertEqual(tuple(vector), item.vector)

    def test_documento_e_configuracao_distintos_tem_ids_distintos(self) -> None:
        chunks = [EmbeddedChunk(TextChunk(1, "Texto"), (0.5,) * 768)]

        with closing(chromadb.PersistentClient(path=self.path, settings=self.settings)) as client:
            first = index_chunks(client, "doc", chunks, chunk_size=10, overlap=2)
            another_configuration = index_chunks(client, "doc", chunks, chunk_size=10, overlap=3)
            another_document = index_chunks(client, "outro-doc", chunks, chunk_size=10, overlap=2)

            self.assertEqual(len(set(first + another_configuration + another_document)), 3)
            self.assertEqual(client.get_collection(COLLECTION_NAME, embedding_function=None).count(), 3)

    def test_identificador_depende_dos_bytes_do_documento(self) -> None:
        original = self.directory / "original.pdf"
        copy = self.directory / "copia.pdf"
        original.write_bytes(b"conteudo")
        copy.write_bytes(original.read_bytes())

        self.assertEqual(pdf_document_id(original), pdf_document_id(copy))
        copy.write_bytes(b"outro conteudo")
        self.assertNotEqual(pdf_document_id(original), pdf_document_id(copy))
