from pathlib import Path
import subprocess
import sys
import unittest


PROJECT_DIR = Path(__file__).resolve().parents[1]


class ReportCliTests(unittest.TestCase):
    def search_json(self, question: str) -> str:
        search = subprocess.run(
            [sys.executable, "-B", str(PROJECT_DIR / "research.py"), "--json", question],
            capture_output=True,
            check=True,
            encoding="utf-8",
        )
        return search.stdout

    def run_report(self, data: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(PROJECT_DIR / "report.py")],
            input=data,
            capture_output=True,
            encoding="utf-8",
        )

    def test_relatorio_mantem_trechos_e_lista_a_fonte_uma_vez(self) -> None:
        report = self.run_report(self.search_json("farol"))

        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertEqual(report.stderr, "")
        self.assertEqual(report.stdout.splitlines(), [
            "# Relatório de pesquisa",
            "",
            "## Trechos",
            "",
            "- O intervalo da luz do Farol de Aurora é de doze segundos. (`farol-aurora`)",
            "- A equipe inspeciona a lente do farol toda segunda-feira. (`farol-aurora`)",
            "",
            "## Fontes",
            "",
            "- Inventário do Farol de Aurora (`farol-aurora`)",
        ])

    def test_relatorio_sem_resultados_exibe_mensagem(self) -> None:
        report = self.run_report(self.search_json("Qual é a profundidade da lagoa?"))

        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertEqual(report.stderr, "")
        self.assertEqual(report.stdout.splitlines(), [
            "# Relatório de pesquisa",
            "",
            "Nenhuma correspondência nas fontes locais.",
        ])

    def test_entrada_invalida_retorna_erro_sem_relatorio(self) -> None:
        for data in ("", "{", "{}", '[{"title": "Farol", "identifier": "farol", "excerpt": 42}]'):
            with self.subTest(data=data):
                report = self.run_report(data)

                self.assertEqual(report.returncode, 2)
                self.assertEqual(report.stdout, "")
                self.assertIn("JSON da busca inválido:", report.stderr)
