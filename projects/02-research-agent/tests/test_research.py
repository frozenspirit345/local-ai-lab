import json
from pathlib import Path
import subprocess
import sys
import unittest

from research import SearchResult, load_sources, results_to_dict, search_sources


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


class JsonOutputTests(unittest.TestCase):
    def test_results_to_dict_preserva_a_ordem_dos_trechos(self) -> None:
        results = search_sources("farol", load_sources())

        self.assertEqual(results_to_dict(results), [
            {
                "title": "Inventário do Farol de Aurora",
                "identifier": "farol-aurora",
                "excerpt": "O intervalo da luz do Farol de Aurora é de doze segundos.",
            },
            {
                "title": "Inventário do Farol de Aurora",
                "identifier": "farol-aurora",
                "excerpt": "A equipe inspeciona a lente do farol toda segunda-feira.",
            },
        ])

    def run_cli_json(self, question: str) -> list[dict[str, str]]:
        script = Path(__file__).resolve().parents[1] / "research.py"
        completed = subprocess.run(
            [sys.executable, "-B", str(script), "--json", question],
            capture_output=True,
            check=True,
            encoding="utf-8",
        )
        self.assertEqual(completed.stderr, "")
        return json.loads(completed.stdout)

    def test_cli_json_retorna_titulo_identificador_e_trecho(self) -> None:
        results = self.run_cli_json("Qual é o intervalo da luz do farol de Aurora?")

        self.assertEqual(results, [{
            "title": "Inventário do Farol de Aurora",
            "identifier": "farol-aurora",
            "excerpt": "O intervalo da luz do Farol de Aurora é de doze segundos.",
        }])

    def test_cli_json_sem_correspondencia_retorna_lista_vazia(self) -> None:
        self.assertEqual(self.run_cli_json("Qual é a profundidade da lagoa?"), [])
