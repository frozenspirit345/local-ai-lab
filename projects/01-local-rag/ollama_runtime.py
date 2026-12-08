from contextlib import closing
from http.client import HTTPConnection, HTTPException
import json
from threading import Lock
from time import monotonic, sleep

from embeddings import MODEL as EMBEDDING_MODEL
from generation import MODEL as GENERATION_MODEL


OLLAMA_LOCK = Lock()


class OllamaRuntimeError(RuntimeError):
    """O Ollama local não pôde fazer a troca de modelo com segurança."""


def _request(method: str, path: str, data: dict | None = None) -> dict:
    body = json.dumps(data).encode("utf-8") if data is not None else None
    try:
        with closing(HTTPConnection("127.0.0.1", 11434, timeout=5)) as connection:
            connection.request(method, path, body, {"Content-Type": "application/json"})
            with connection.getresponse() as response:
                if response.status != 200:
                    raise OllamaRuntimeError(f"Ollama retornou HTTP {response.status} em {path}.")
                payload = json.loads(response.read())
    except (HTTPException, OSError, ValueError) as error:
        raise OllamaRuntimeError("Falha ao consultar ou alternar os modelos no Ollama local.") from error

    if not isinstance(payload, dict):
        raise OllamaRuntimeError("Ollama retornou uma resposta inválida ao alternar os modelos.")
    return payload


def _loaded_models() -> set[str]:
    items = _request("GET", "/api/ps").get("models")
    if not isinstance(items, list) or any(
        not isinstance(item, dict) or not isinstance(item.get("name"), str) for item in items
    ):
        raise OllamaRuntimeError("Ollama retornou uma lista inválida de modelos carregados.")
    return {item["name"] for item in items}


def _tagged(model: str) -> str:
    return model if ":" in model else f"{model}:latest"


def select_model(model: str) -> None:
    """Deixa apenas o modelo solicitado, ou nenhum, antes da próxima inferência.

    Chame com OLLAMA_LOCK adquirido e mantenha o lock durante a inferência.
    """
    target = _tagged(model)
    managed = {_tagged(EMBEDDING_MODEL), _tagged(GENERATION_MODEL)}
    loaded = _loaded_models()
    if foreign := loaded - managed:
        names = ", ".join(sorted(foreign))
        raise OllamaRuntimeError(f"Encerre o modelo em uso no Ollama antes de continuar: {names}.")

    for name in loaded - {target}:
        _request("POST", "/api/generate", {"model": name, "keep_alive": 0, "stream": False})

    deadline = monotonic() + 15
    while loaded - {target}:
        loaded = _loaded_models()
        if not loaded - {target}:
            return
        if monotonic() >= deadline:
            raise OllamaRuntimeError("O modelo anterior ainda está carregado no Ollama.")
        sleep(0.25)
