from abc import ABC, abstractmethod


class Component(ABC):
    """Base contract for a DUST runtime component."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the component's unique name."""
        pass

    @abstractmethod
    def start(self) -> None:
        """Start the component."""
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop the component."""
        pass