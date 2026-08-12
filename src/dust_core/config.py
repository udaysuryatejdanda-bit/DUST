from dataclasses import dataclass


@dataclass(frozen=True)
class DUSTConfig:
    """Portable runtime configuration for DUST."""

    name: str = "DUST"
    version: str = "0.1.0"
    debug: bool = False