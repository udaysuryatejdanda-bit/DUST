from .config import DUSTConfig
from .core import DUSTCore
from .windows_platform import WindowsPlatform


def create_dust() -> DUSTCore:
    """Create a DUST instance using the configured platform."""
    config = DUSTConfig()
    platform = WindowsPlatform()

    return DUSTCore(platform, config)