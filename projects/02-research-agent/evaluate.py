import json
from pathlib import Path
import subprocess
import sys
from typing import TypedDict


PROJECT_DIR = Path(__file__).resolve().parent
CASES_PATH = PROJECT_DIR / "evaluation_cases.json"


class EvaluationCase(TypedDict):
    id: str
    question: str
    expected_results: list[dict[str, str]]


def run_cli(script: str, *args: str, stdin: str | None = None) -> str:
    completed = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(PROJECT_DIR / script), *args],
        input=stdin,
        capture_output=True,
        encoding="utf-8",
    )
    if completed.returncode:
        raise RuntimeError(f"{script} terminou com código {completed.returncode}: {completed.stderr.strip()}")
    return completed.stdout


def expected_report_lines(results: list[dict[str, str]]) -> list[str]:
    heading = ["# Relatório de pesquisa", ""]
    if not results:
        return [*heading, "Nenhuma correspondência nas fontes locais."]

    excerpts = [f"- {item['excerpt']} (`{item['identifier']}`)" for item in results]
    sources = dict.fromkeys((item["identifier"], item["title"]) for item in results)
    source_lines = [f"- {title} (`{identifier}`)" for identifier, title in sources]
    return [*heading, "## Trechos", "", *excerpts, "", "## Fontes", "", *source_lines]


def evaluate_case(case: EvaluationCase) -> bool:
    expected = case["expected_results"]
    try:
        search_json = run_cli("research.py", "--json", case["question"])
        markdown = run_cli("report.py", stdin=search_json)
        found = json.loads(search_json)
    except (RuntimeError, json.JSONDecodeError) as error:
        print(f"[FALHA] {case['id']} | {error}")
        return False

    search_ok = found == expected
    report_ok = markdown.splitlines() == expected_report_lines(expected)
    status = "OK" if search_ok and report_ok else "FALHA"
    source_ids = ", ".join(dict.fromkeys(item["identifier"] for item in expected)) or "sem resposta"
    print(f"[{status}] {case['id']} | fontes esperadas: {source_ids}")
    if not search_ok:
        print(f"  Busca JSON: {len(expected)} resultado(s) esperado(s); retorno: {search_json.strip()}")
    if not report_ok:
        report_text = " ".join(line for line in markdown.splitlines() if line)
        print(f"  Relatório retornado: {report_text}")
    return search_ok and report_ok


def main() -> int:
    cases: list[EvaluationCase] = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    passed = sum(evaluate_case(case) for case in cases)
    print(f"{passed}/{len(cases)} casos aprovados.")
    return int(passed != len(cases))


if __name__ == "__main__":
    raise SystemExit(main())
