from abc import ABC, abstractmethod


class Platform(ABC):
    """Abstract interface between DUST and the host operating system."""

    @abstractmethod
    def get_platform_name(self) -> str:
        """Return the platform's human-readable name."""
        pass