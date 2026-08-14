from abc import ABC, abstractmethod

from .component_health import ComponentHealth


class Component(ABC):
    """Base contract for a DUST runtime component."""

    def __init__(self) -> None:
        self._health = ComponentHealth.STOPPED

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the component's unique name."""
        pass

    @property
    def health(self) -> ComponentHealth:
        """Return the current health state of the component."""
        return self._health

    def _set_health(self, health: ComponentHealth) -> None:
        """Update the component health state."""
        self._health = health

    @abstractmethod
    def start(self) -> None:
        """Start the component."""
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop the component."""
        pass