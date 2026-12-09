from contextlib import chdir
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from embeddings import EMBEDDING_DIMENSION, EmbeddedChunk
from generation import Answer, INSUFFICIENT_EVIDENCE
from indexing import index_chunks
from retrieval import retrieve_chunks
from test_generation import QUESTION, UNANSWERABLE, create_generation_pdf


class StreamlitAppTests(unittest.TestCase):
    def test_duas_perguntas_reutilizam_o_pdf_indexado_uma_vez(self) -> None:
        directory = Path(self.enterContext(TemporaryDirectory()))
        pdf = directory / "farol.pdf"
        create_generation_pdf(pdf)
        pdf_bytes = pdf.read_bytes()
        document_id = sha256(pdf_bytes).hexdigest()
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        vector = (0.25,) * EMBEDDING_DIMENSION
        answers = [Answer("Green.", (2,)), Answer(INSUFFICIENT_EVIDENCE, ())]

        with (
            chdir(directory),
            patch("ollama_runtime.select_model"),
            patch("embeddings.embed_chunks", side_effect=lambda chunks: [
                EmbeddedChunk(chunk, vector) for chunk in chunks
            ]),
            patch("retrieval.embed_query", return_value=vector),
            patch("generation.generate_answer", side_effect=answers),
            patch("indexing.index_chunks", wraps=index_chunks) as index,
            patch("retrieval.retrieve_chunks", wraps=retrieve_chunks) as search,
        ):
            app = AppTest.from_file(str(app_path)).run()
            self.assertFalse(app.exception)
            app.file_uploader(key="pdf_upload").upload(pdf.name, pdf_bytes, "application/pdf").run()
            self.assertFalse(app.exception)
            index.assert_not_called()

            next(button for button in app.button if button.label == "Indexar PDF").click().run()
            self.assertFalse(app.exception)
            index.assert_called_once()

            for question in (QUESTION, UNANSWERABLE):
                app.text_input(key="question").set_value(question)
                next(button for button in app.button if button.label == "Perguntar").click().run()
                self.assertFalse(app.exception)

            index.assert_called_once()
            self.assertEqual(
                [invocation.args[1:3] for invocation in search.call_args_list],
                [(document_id, QUESTION), (document_id, UNANSWERABLE)],
            )
