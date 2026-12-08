import json
import unittest
from unittest.mock import patch

from chunking import TextChunk
from embeddings import EmbeddingError, embed_chunks, embed_query


class EmbedChunksTests(unittest.TestCase):
    def setUp(self) -> None:
        self.connect = self.enterContext(patch("embeddings.HTTPConnection"))
        self.connection = self.connect.return_value
        self.response = self.connection.getresponse.return_value.__enter__.return_value
        self.response.status = 200
        self.chunks = [TextChunk(7, "Texto com acento: café"), TextChunk(3, "Outro texto")]

    def set_response(self, payload: object) -> None:
        self.response.read.return_value = json.dumps(payload).encode("utf-8")

    def test_mantem_os_trechos_originais_na_ordem_recebida(self) -> None:
        self.set_response({"embeddings": [[1] * 768, [0.25] * 768]})

        result = embed_chunks(iter(self.chunks), timeout=5)

        self.assertEqual(len(result), 2)
        self.assertIs(result[0].chunk, self.chunks[0])
        self.assertIs(result[1].chunk, self.chunks[1])
        self.assertEqual([item.vector for item in result], [(1.0,) * 768, (0.25,) * 768])
        self.connect.assert_called_once_with("127.0.0.1", 11434, timeout=5)
        self.connection.request.assert_called_once()
        method, path, body, headers = self.connection.request.call_args.args
        self.assertEqual((method, path), ("POST", "/api/embed"))
        self.assertEqual(headers, {"Content-Type": "application/json"})
        self.assertEqual(json.loads(body), {
            "model": "nomic-embed-text",
            "input": ["search_document: Texto com acento: café", "search_document: Outro texto"],
            "truncate": False,
        })
        self.connection.close.assert_called_once_with()

    def test_entrada_vazia_dispensa_a_conexao(self) -> None:
        self.assertEqual(embed_chunks([]), [])
        self.connect.assert_not_called()

    def test_pergunta_usa_prefixo_de_busca_no_mesmo_cliente(self) -> None:
        self.set_response({"embeddings": [[0.25] * 768]})

        self.assertEqual(embed_query(" Qual é a capital do Japão? ", timeout=4), (0.25,) * 768)
        self.connect.assert_called_once_with("127.0.0.1", 11434, timeout=4)
        method, path, body, _ = self.connection.request.call_args.args
        self.assertEqual((method, path), ("POST", "/api/embed"))
        self.assertEqual(json.loads(body), {
            "model": "nomic-embed-text",
            "input": ["search_query: Qual é a capital do Japão?"],
            "truncate": False,
        })

    def test_embedding_da_pergunta_rejeita_texto_vazio(self) -> None:
        with self.assertRaisesRegex(ValueError, "pergunta deve conter texto"):
            embed_query(" \n")
        self.connect.assert_not_called()

    def test_exibe_erro_quando_o_ollama_esta_indisponivel(self) -> None:
        self.connection.request.side_effect = ConnectionRefusedError()

        with self.assertRaisesRegex(EmbeddingError, "Ollama indisponível"):
            embed_chunks(self.chunks)

    def test_exibe_erro_de_timeout(self) -> None:
        self.response.read.side_effect = TimeoutError()

        with self.assertRaisesRegex(EmbeddingError, "Tempo limite excedido"):
            embed_chunks(self.chunks)

    def test_exibe_status_http_quando_o_ollama_rejeita_a_requisicao(self) -> None:
        self.response.status = 404

        with self.assertRaisesRegex(EmbeddingError, "HTTP 404.*nomic-embed-text"):
            embed_chunks(self.chunks)

    def test_rejeita_json_invalido(self) -> None:
        self.response.read.return_value = b"{"

        with self.assertRaisesRegex(EmbeddingError, "Resposta inválida do Ollama"):
            embed_chunks(self.chunks)

    def test_rejeita_resposta_sem_lista_de_embeddings(self) -> None:
        for payload in ([], {}, {"embeddings": 42}):
            with self.subTest(payload=payload):
                self.set_response(payload)
                with self.assertRaisesRegex(EmbeddingError, "lista de embeddings"):
                    embed_chunks(self.chunks)

    def test_rejeita_quantidade_incorreta_de_vetores(self) -> None:
        for count in (1, 3):
            with self.subTest(count=count):
                self.set_response({"embeddings": [[0] * 768] * count})
                with self.assertRaisesRegex(EmbeddingError, f"Esperava 2 vetores e recebeu {count}"):
                    embed_chunks(self.chunks)

    def test_valida_a_dimensao_de_todos_os_vetores(self) -> None:
        self.set_response({"embeddings": [[0] * 768, [0] * 767]})

        with self.assertRaisesRegex(EmbeddingError, "vetor 2 deve ter dimensão 768"):
            embed_chunks(self.chunks)

    def test_rejeita_valores_que_nao_sao_numeros_finitos(self) -> None:
        for value in (True, "1", float("nan"), float("inf"), 10**400):
            with self.subTest(value=value):
                self.set_response({"embeddings": [[value] + [0] * 767]})
                with self.assertRaisesRegex(EmbeddingError, "número finito"):
                    embed_chunks(self.chunks[:1])
