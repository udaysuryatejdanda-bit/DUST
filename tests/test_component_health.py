from dust_core.component_health import ComponentHealth


def test_component_health_states():
    assert ComponentHealth.STOPPED.value == "stopped"
    assert ComponentHealth.STARTING.value == "starting"
    assert ComponentHealth.RUNNING.value == "running"
    assert ComponentHealth.ERROR.value == "error"