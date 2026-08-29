import ollama

from .inference import InferenceMode
from .model import Model


class QwenModel(Model):
    """Qwen-backed implementation of the DUST model interface."""

    def __init__(self, model_name: str):
        self._model_name = model_name

    @property
    def name(self) -> str:
        return self._model_name

    def generate(
        self,
        prompt: str,
        mode: InferenceMode = InferenceMode.NORMAL,
        num_predict: int | None = None,
    ) -> str:
        """Generate a response using the requested inference mode."""
        options = None

        if num_predict is not None:
            options = {
                "num_predict": num_predict,
            }

        generate_kwargs = {
            "model": self._model_name,
            "prompt": prompt,
            "think": (mode == InferenceMode.DEEP),
            "stream": False,
        }

        if options is not None:
            generate_kwargs["options"] = options

        response = ollama.generate(
            **generate_kwargs,
        )

        text = response.response or ""

        if mode == InferenceMode.DEEP:
            marker = "</think>"
            if marker in text:
                text = text.split(marker, 1)[1].lstrip()

        return text
    