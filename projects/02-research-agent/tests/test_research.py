import unittest

from research import SearchResult, load_sources, search_sources


class SearchSourcesTests(unittest.TestCase):
    def test_pergunta_retorna_trecho_literal_de_uma_unica_fonte(self) -> None:
        sources = load_sources()
        question = "Qual é o INTERVÁLO da luz do farol de Aurora?"

        results = search_sources(question, sources)

        self.assertEqual(results, [SearchResult(
            "Inventário do Farol de Aurora",
            "farol-aurora",
            "O intervalo da luz do Farol de Aurora é de doze segundos.",
        )])
        result = results[0]
        source = next(source for source in sources if source.identifier == result.identifier)
        self.assertIn(result.excerpt, source.text.splitlines())

    def test_pergunta_sem_correspondencia_retorna_lista_vazia(self) -> None:
        results = search_sources("Qual é a profundidade da lagoa?", load_sources())

        self.assertEqual(results, [])

    def test_busca_por_palavra_inteira_e_ignora_perguntas_sem_termos(self) -> None:
        sources = load_sources()
        for question in ("auror", "Qual é o?", ""):
            with self.subTest(question=question):
                self.assertEqual(search_sources(question, sources), [])
