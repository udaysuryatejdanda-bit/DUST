from .core import DUSTCore
from .windows_platform import WindowsPlatform


def create_dust() -> DUSTCore:
    """Create a DUST instance using the current platform adapter."""
    platform = WindowsPlatform()
    return DUSTCore(platform)