import ollama

from .model import Model


class QwenModel(Model):
    """Qwen-backed implementation of the DUST model interface."""

    def __init__(self, model_name: str):
        self._model_name = model_name

    @property
    def name(self) -> str:
        return self._model_name

    def generate(self, prompt: str) -> str:
        """Generate a response using the local Ollama-hosted Qwen model."""
        response = ollama.generate(
            model=self._model_name,
            prompt=prompt,
            think=False,
            stream=False,
        )

        return response.response or ""
    