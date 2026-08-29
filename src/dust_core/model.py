from abc import ABC, abstractmethod

from .inference import InferenceMode


class Model(ABC):
    """OS- and provider-independent interface for an AI model."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the model's name."""
        pass

    @abstractmethod
    def generate(
        self,
        prompt: str,
        mode: InferenceMode = InferenceMode.NORMAL,
        num_predict: int | None = None,
    ) -> str:
        """Generate a response using the requested inference mode."""
        pass