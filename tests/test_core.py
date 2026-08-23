import pytest
from dust_core.events import EventType
from dust_core.runtime import RuntimeState
from dust_core.config import DUSTConfig
from dust_core.core import DUSTCore
from dust_core.windows_platform import WindowsPlatform
from unittest.mock import Mock

from dust_core.inference import InferenceMode
from dust_core.inference_service import InferenceService
from dust_core.ownership import DUSTOwnership
from dust_core.conversation_consolidation_service import (
    ConversationConsolidationService,
)
from dust_core.conversation_startup import ConversationStartup

 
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

def test_dust_core_ask_normal():
    service = Mock(spec=InferenceService)
    service.ask.return_value = "normal response"

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        service,
    )

    dust.start()

    response = dust.ask("Hello")

    assert response == "normal response"

    service.ask.assert_called_once_with(
        "Hello",
        InferenceMode.NORMAL,
    )


def test_dust_core_ask_deep():
    service = Mock(spec=InferenceService)
    service.ask.return_value = "deep response"

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        service,
    )

    dust.start()

    response = dust.ask(
        "Solve this hard problem",
        InferenceMode.DEEP,
    )

    assert response == "deep response"

    service.ask.assert_called_once_with(
        "Solve this hard problem",
        InferenceMode.DEEP,
    )


def test_dust_core_ask_without_service():
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
    )

    with pytest.raises(RuntimeError):
        dust.ask("Hello")

def test_dust_core_ask_rejected_when_stopped():
    service = Mock(spec=InferenceService)

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        service,
    )

    with pytest.raises(RuntimeError):
        dust.ask("Hello")


def test_dust_core_ask_allowed_when_running():
    service = Mock(spec=InferenceService)
    service.ask.return_value = "response"

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        service,
    )

    dust.start()

    assert dust.ask("Hello") == "response"


def test_dust_core_ask_rejected_on_error():
    service = Mock(spec=InferenceService)

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        service,
    )

    dust.start()
    dust._fail("Test failure")

    with pytest.raises(RuntimeError):
        dust.ask("Hello")


def test_dust_core_controls_component_lifecycle():
    from dust_core.ai_component import AIComponent
    from dust_core.component_health import ComponentHealth
    from dust_core.component_manager import ComponentManager
    from dust_core.inference_service import InferenceService
    from dust_core.qwen_model import QwenModel

    ai = AIComponent(QwenModel("qwen3:8b-q4_K_M"))
    manager = ComponentManager()
    manager.register(ai)

    service = InferenceService(ai)

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        service,
        manager,
    )

    assert ai.health == ComponentHealth.STOPPED

    dust.start()

    assert dust.state() == RuntimeState.RUNNING
    assert ai.health == ComponentHealth.RUNNING

    dust.stop()

    assert dust.state() == RuntimeState.STOPPED
    assert ai.health == ComponentHealth.STOPPED

def test_dust_core_self_state():
    from dust_core.component_manager import ComponentManager
    from dust_core.inference_service import InferenceService
    from dust_core.ai_component import AIComponent
    from dust_core.qwen_model import QwenModel
    from dust_core.runtime import RuntimeState

    ai = AIComponent(QwenModel("qwen3:8b-q4_K_M"))

    manager = ComponentManager()
    manager.register(ai)

    service = InferenceService(ai)

    ownership = DUSTOwnership.create()
    ownership.installation.confirm_primary_user("Alex") 
    
    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        service,
        manager,
        ownership,
    )

    dust.start()

    state = dust.self_state()

    assert state.identity_name == "DUST"
    assert state.platform == "Windows"
    assert state.runtime_state == RuntimeState.RUNNING
    assert state.current_model == "qwen3:8b-q4_K_M"
    assert state.backend == "Ollama"

    assert state.creator_name == "D. UDAY SURYA TEJ"
    assert state.primary_user == "Alex"
    assert state.primary_user_confirmed is True

    assert state.capabilities.local_inference is True
    assert state.capabilities.normal_inference is True
    assert state.capabilities.deep_inference is True

    assert state.capabilities.conversation_memory is False
    assert state.capabilities.persistent_memory is False
    assert state.capabilities.web_access is False
    assert state.capabilities.tools is False
    assert state.capabilities.voice is False
    assert state.capabilities.model_switching is False

    dust.stop()

def test_dust_core_exposes_ownership_service():
    ownership = DUSTOwnership.create()

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        None,
        None,
        ownership,
    )

    service = dust.get_ownership()

    assert service.creator_name == "D. UDAY SURYA TEJ"
    assert service.primary_user is None
    assert service.is_initialized() is False

def test_dust_core_detects_ownership_initialization():
    ownership = DUSTOwnership.create()

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        None,
        None,
        ownership,
    )

    assert dust.needs_ownership_initialization() is True

    dust.get_ownership().initialize("Alex")

    assert dust.needs_ownership_initialization() is False

def test_dust_core_initializes_and_persists_primary_user(tmp_path):
    from dust_core.ownership_store import OwnershipStore

    ownership = DUSTOwnership.create()
    store = OwnershipStore(tmp_path / "ownership.json")

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        None,
        None,
        ownership,
        store,
    )

    assert dust.needs_ownership_initialization() is True

    dust.initialize_primary_user("Alex")

    assert dust.needs_ownership_initialization() is False
    assert dust.get_ownership().primary_user == "Alex"

    loaded = store.load()

    assert loaded.installation.primary_user == "Alex"

def test_dust_core_exposes_conversation_consolidation_service():
    service = Mock(
        spec=ConversationConsolidationService
    )

    dust = DUSTCore(
    platform=WindowsPlatform(),
    config=DUSTConfig(),
    inference_service=None,
    component_manager=None,
    ownership=None,
    ownership_store=None,
    conversation_archive=None,
    conversation_memory_store=None,
    memory_store=None,
    conversation_consolidation_store=None,
    conversation_consolidation_service=service,
    conversation_startup=None,
)
    assert (
        dust.get_conversation_consolidation_service()
        is service
    )

def test_dust_core_runs_conversation_startup():
    startup = Mock(
        spec=ConversationStartup
    )

    dust = DUSTCore(
    platform=WindowsPlatform(),
    config=DUSTConfig(),
    inference_service=None,
    component_manager=None,
    ownership=None,
    ownership_store=None,
    conversation_archive=None,
    conversation_memory_store=None,
    memory_store=None,
    conversation_consolidation_store=None,
    conversation_consolidation_service=None,
    conversation_startup=startup,
)

    dust.start()

    startup.consolidate_if_due.assert_called_once()

def test_dust_core_memory_failure_does_not_prevent_startup():
    startup = Mock(
        spec=ConversationStartup
    )

    startup.consolidate_if_due.side_effect = RuntimeError(
        "Summarization failed."
    )

    dust = DUSTCore(
    platform=WindowsPlatform(),
    config=DUSTConfig(),
    inference_service=None,
    component_manager=None,
    ownership=None,
    ownership_store=None,
    conversation_archive=None,
    conversation_memory_store=None,
    memory_store=None,
    conversation_consolidation_store=None,
    conversation_consolidation_service=None,
    conversation_startup=startup,
)
    dust.start()

    assert dust.state() == RuntimeState.RUNNING
    assert len(dust.get_errors()) == 1
    assert "Conversation consolidation failed" in (
        dust.get_errors()[0].message
    )

def test_dust_core_binds_and_persists_creator_key(
    tmp_path,
):
    from dust_core.creator_key import CreatorKey
    from dust_core.ownership_store import OwnershipStore

    ownership = DUSTOwnership.create()
    store = OwnershipStore(
        tmp_path / "ownership.json"
    )

    dust = DUSTCore(
        WindowsPlatform(),
        DUSTConfig(),
        None,
        None,
        ownership,
        store,
    )

    creator_key = CreatorKey.generate()

    dust.bind_creator_key(
        creator_key
    )

    assert dust.ownership.creator.public_key
    assert dust.ownership.creator.signature

    loaded = store.load()

    assert loaded.creator.public_key == (
        dust.ownership.creator.public_key
    )

    assert loaded.creator.signature == (
        dust.ownership.creator.signature
    )