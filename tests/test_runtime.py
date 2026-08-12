from dust_core.runtime import RuntimeState


def test_runtime_states():
    assert RuntimeState.STOPPED.value == "stopped"
    assert RuntimeState.STARTING.value == "starting"
    assert RuntimeState.RUNNING.value == "running"
    assert RuntimeState.STOPPING.value == "stopping"
    assert RuntimeState.ERROR.value == "error"