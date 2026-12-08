import unittest
from unittest.mock import call, patch

from ollama_runtime import OllamaRuntimeError, select_model


class SelectModelTests(unittest.TestCase):
    def test_alterna_modelos_e_aguarda_descarga_antes_de_cada_inferencia(self) -> None:
        with (
            patch("ollama_runtime._request") as request,
            patch("ollama_runtime.sleep") as sleep,
        ):
            request.side_effect = [
                {"models": [{"name": "nomic-embed-text:latest"}]}, {},
                {"models": [{"name": "nomic-embed-text:latest"}]}, {"models": []},
                {"models": [{"name": "qwen2.5-coder:7b"}]}, {}, {"models": []},
            ]

            select_model("qwen2.5-coder:7b")
            select_model("nomic-embed-text")

        self.assertEqual(request.call_args_list, [
            call("GET", "/api/ps"),
            call("POST", "/api/generate", {"model": "nomic-embed-text:latest", "keep_alive": 0, "stream": False}),
            call("GET", "/api/ps"),
            call("GET", "/api/ps"),
            call("GET", "/api/ps"),
            call("POST", "/api/generate", {"model": "qwen2.5-coder:7b", "keep_alive": 0, "stream": False}),
            call("GET", "/api/ps"),
        ])
        sleep.assert_called_once()

    def test_bloqueia_modelo_externo_sem_descarrega_lo(self) -> None:
        with patch("ollama_runtime._request", return_value={"models": [{"name": "outro:latest"}]}) as request:
            with self.assertRaisesRegex(OllamaRuntimeError, "outro:latest"):
                select_model("nomic-embed-text")

        request.assert_called_once_with("GET", "/api/ps")

    def test_aborta_quando_modelo_anterior_nao_sai_da_memoria(self) -> None:
        loaded = {"models": [{"name": "nomic-embed-text:latest"}]}
        with (
            patch("ollama_runtime._request", side_effect=[loaded, {}, loaded]),
            patch("ollama_runtime.monotonic", side_effect=[0, 16]),
        ):
            with self.assertRaisesRegex(OllamaRuntimeError, "modelo anterior ainda está carregado"):
                select_model("qwen2.5-coder:7b")
