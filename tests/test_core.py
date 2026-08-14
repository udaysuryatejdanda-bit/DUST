import pytest
from dust_core.events import EventType
from dust_core.runtime import RuntimeState
from dust_core.config import DUSTConfig
from dust_core.core import DUSTCore
from dust_core.windows_platform import WindowsPlatform


def test_dust_core_status():
    dust = DUSTCore(WindowsPlatform(), DUSTConfig())

    assert dust.status() == "DUST core is operational."


def test_dust_core_platform():
    dust = DUSTCore(WindowsPlatform(), DUSTConfig())

    assert dust.platform_name() == "Windows"

def test_dust_core_initial_runtime_state():
    dust = DUSTCore(WindowsPlatform(), DUSTConfig())

    assert dust.runtime_state == RuntimeState.STOPPED

def test_dust_core_start():
    from dust_core.runtime import RuntimeState

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    assert dust.runtime_state == RuntimeState.STOPPED

    dust.start()

    assert dust.runtime_state == RuntimeState.RUNNING

def test_dust_core_stop():
    from dust_core.runtime import RuntimeState

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()
    assert dust.runtime_state == RuntimeState.RUNNING

    dust.stop()

    assert dust.runtime_state == RuntimeState.STOPPED

def test_dust_core_cannot_start_when_running():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()

    with pytest.raises(RuntimeError):
        dust.start()


def test_dust_core_cannot_stop_when_stopped():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    with pytest.raises(RuntimeError):
        dust.stop()

def test_dust_core_state():
    from dust_core.runtime import RuntimeState

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    assert dust.state() == RuntimeState.STOPPED

    dust.start()

    assert dust.state() == RuntimeState.RUNNING

    dust.stop()

    assert dust.state() == RuntimeState.STOPPED

def test_dust_core_error_and_recovery():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()

    with pytest.raises(RuntimeError):
        dust.start()

    dust._fail("Test failure")

    assert dust.state() == RuntimeState.ERROR

    dust._transition(RuntimeState.STOPPED)

    assert dust.state() == RuntimeState.STOPPED

def test_dust_core_error_reason():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()

    dust._fail("Test failure")

    assert dust.state() == RuntimeState.ERROR
    assert dust.error_reason == "Test failure"

def test_dust_core_recover():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()
    dust._fail("Test failure")

    assert dust.state() == RuntimeState.ERROR
    assert dust.error_reason == "Test failure"

    dust.recover()

    assert dust.state() == RuntimeState.STOPPED
    assert dust.error_reason is None

def test_dust_core_cannot_recover_when_stopped():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    with pytest.raises(RuntimeError):
        dust.recover()


def test_dust_core_cannot_recover_when_running():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()

    with pytest.raises(RuntimeError):
        dust.recover()

def test_dust_core_start_event():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()

    assert len(dust.events) == 1
    assert dust.events[0].event_type == EventType.STARTED
    assert dust.events[0].message == "DUST runtime started."

def test_dust_core_stop_event():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()
    dust.stop()

    assert len(dust.events) == 2
    assert dust.events[0].event_type == EventType.STARTED
    assert dust.events[1].event_type == EventType.STOPPED
    assert dust.events[1].message == "DUST runtime stopped."

def test_dust_core_error_event():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()
    dust._fail("AI engine failed to initialize")

    assert len(dust.events) == 2
    assert dust.events[0].event_type == EventType.STARTED
    assert dust.events[1].event_type == EventType.ERROR
    assert dust.events[1].message == "AI engine failed to initialize"

def test_dust_core_recovered_event():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()
    dust._fail("AI engine failed to initialize")
    dust.recover()

    assert len(dust.events) == 3
    assert dust.events[0].event_type == EventType.STARTED
    assert dust.events[1].event_type == EventType.ERROR
    assert dust.events[2].event_type == EventType.RECOVERED
    assert dust.events[2].message == "DUST runtime recovered."

def test_dust_core_get_events():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()
    dust.stop()

    events = dust.get_events()

    assert len(events) == 2
    assert events[0].event_type == EventType.STARTED
    assert events[1].event_type == EventType.STOPPED

def test_dust_core_get_last_event():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    assert dust.get_last_event() is None

    dust.start()
    dust.stop()

    last_event = dust.get_last_event()

    assert last_event is not None
    assert last_event.event_type == EventType.STOPPED

def test_dust_core_get_errors():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    dust.start()
    dust._fail("Test failure")

    errors = dust.get_errors()

    assert len(errors) == 1
    assert errors[0].event_type == EventType.ERROR
    assert errors[0].message == "Test failure"