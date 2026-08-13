from dust_core.runtime import RuntimeState


def test_runtime_states():
    assert RuntimeState.STOPPED.value == "stopped"
    assert RuntimeState.STARTING.value == "starting"
    assert RuntimeState.RUNNING.value == "running"
    assert RuntimeState.STOPPING.value == "stopping"
    assert RuntimeState.ERROR.value == "error"

def test_valid_runtime_transitions():
    from dust_core.runtime import RuntimeState, can_transition

    assert can_transition(RuntimeState.STOPPED, RuntimeState.STARTING)
    assert can_transition(RuntimeState.STARTING, RuntimeState.RUNNING)
    assert can_transition(RuntimeState.RUNNING, RuntimeState.STOPPING)
    assert can_transition(RuntimeState.STOPPING, RuntimeState.STOPPED)


def test_invalid_runtime_transitions():
    from dust_core.runtime import RuntimeState, can_transition

    assert not can_transition(RuntimeState.STOPPED, RuntimeState.RUNNING)
    assert not can_transition(RuntimeState.RUNNING, RuntimeState.STARTING)
    assert not can_transition(RuntimeState.STOPPING, RuntimeState.RUNNING)
    assert not can_transition(RuntimeState.ERROR, RuntimeState.RUNNING)