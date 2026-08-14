from enum import Enum


class ComponentHealth(Enum):
    """Health states for DUST components."""

    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    ERROR = "error"