from dust_core.component_errors import ComponentFailure


def test_component_failure():
    failure = ComponentFailure(
        component_name="fake",
        message="Startup failed",
    )

    assert failure.component_name == "fake"
    assert failure.message == "Startup failed"