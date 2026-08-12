from enum import Enum


class RuntimeState(Enum):
    """Lifecycle states for the DUST runtime."""

    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    ERROR = "error"