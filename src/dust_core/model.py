from abc import ABC, abstractmethod


class Model(ABC):
    """OS- and provider-independent interface for an AI model."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the model's name."""
        pass

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generate a response from the model."""
        pass