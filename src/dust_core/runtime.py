from enum import Enum


class RuntimeState(Enum):
    """Lifecycle states for the DUST runtime."""

    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    ERROR = "error"

def can_transition(current: RuntimeState, target: RuntimeState) -> bool:
    """Return whether a runtime state transition is valid."""

    allowed_transitions = {
        RuntimeState.STOPPED: {
            RuntimeState.STARTING,
        },
        RuntimeState.STARTING: {
            RuntimeState.RUNNING,
            RuntimeState.ERROR,
        },
        RuntimeState.RUNNING: {
            RuntimeState.STOPPING,
            RuntimeState.ERROR,
        },
        RuntimeState.STOPPING: {
            RuntimeState.STOPPED,
            RuntimeState.ERROR,
        },
        RuntimeState.ERROR: {
            RuntimeState.STOPPED,
        },
    }

    return target in allowed_transitions[current]