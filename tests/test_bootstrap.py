from dust_core.ai_component import AIComponent
from dust_core.bootstrap import create_dust
from dust_core.inference_service import InferenceService
from dust_core.identity import DUSTIdentity
from dust_core.runtime import RuntimeState
from pathlib import Path
from datetime import datetime

from dust_core.ownership_store import OwnershipStore
from dust_core.data_paths import DUSTDataPaths

def test_create_dust():
    dust = create_dust()

    assert dust.status() == "DUST core is operational."
    assert dust.platform_name() == "Windows"


def test_create_dust_has_inference_service():
    dust = create_dust()

    assert isinstance(dust.inference_service, InferenceService)
    assert isinstance(dust.inference_service._ai_component, AIComponent)

def test_create_dust_has_dust_identity():
    dust = create_dust()

    assert isinstance(dust.inference_service.identity, DUSTIdentity)
    assert dust.inference_service.identity.name == "DUST"
    assert (
        dust.inference_service.identity.current_model
        == "qwen3:8b-q4_K_M"
    )
    assert (
        dust.inference_service.identity.model_backend
        == "Ollama"
    )
    assert (
        dust.inference_service.identity.backend_is_replaceable
        is True
    )

def test_create_dust_has_live_self_state_provider():
    dust = create_dust()

    provider = dust.inference_service._self_state_provider

    assert provider is not None

    state = provider.get()

    assert state.identity_name == "DUST"
    assert state.platform == "Windows"
    assert state.runtime_state == RuntimeState.STOPPED
    assert state.current_model == "qwen3:8b-q4_K_M"
    assert state.backend == "Ollama"

def test_create_dust_has_ownership(monkeypatch, tmp_path):
    from dust_core.ownership_store import OwnershipStore

    ownership_path = tmp_path / "ownership.json"

    def temporary_ownership_store():
        return OwnershipStore(ownership_path)

    monkeypatch.setattr(
        "dust_core.bootstrap.OwnershipStore",
        temporary_ownership_store,
    )

    dust = create_dust()

    assert dust.ownership is not None
    assert dust.ownership.creator.name == "D. UDAY SURYA TEJ"
    assert (
        dust.ownership.creator.profile_url
        == "https://www.linkedin.com/in/d-uday-surya-tej-a955a5379"
    )

    assert dust.ownership.installation.installation_id is not None
    assert dust.ownership.installation.primary_user is None
    assert dust.ownership.installation.primary_user_confirmed is False

def test_bootstrap_ownership_persistence(monkeypatch, tmp_path: Path):
    ownership_path = tmp_path / "ownership.json"

    def temporary_ownership_store():
        return OwnershipStore(ownership_path)

    monkeypatch.setattr(
        "dust_core.bootstrap.OwnershipStore",
        temporary_ownership_store,
    )

    first = create_dust()

    first.ownership.installation.confirm_primary_user(
        "D. UDAY SURYA TEJ"
    )

    original_installation_id = (
        first.ownership.installation.installation_id
    )

    first_store = OwnershipStore(ownership_path)
    first_store.save(first.ownership)

    second = create_dust()

    assert (
        second.ownership.installation.installation_id
        == original_installation_id
    )

    assert (
        second.ownership.installation.primary_user
        == "D. UDAY SURYA TEJ"
    )

    assert second.ownership.installation.is_initialized is True

def test_create_dust_has_conversation_memory_system():
    dust = create_dust()

    assert dust.conversation_archive is not None
    assert dust.conversation_memory_store is not None
    assert dust.conversation_consolidation_store is not None
    assert (
        dust.conversation_consolidation_service
        is not None
    )

def test_create_dust_has_conversation_startup():
    from dust_core.conversation_startup import ConversationStartup

    dust = create_dust()

    assert dust.conversation_startup is not None
    assert isinstance(
        dust.conversation_startup,
        ConversationStartup,
    )

def test_create_dust_inference_service_has_conversation_archive():
    dust = create_dust()

    assert dust.inference_service.conversation_archive is (
        dust.conversation_archive
    )

def test_create_dust_archives_real_conversation(
    monkeypatch,
    tmp_path: Path,
):
    data_paths = DUSTDataPaths(tmp_path)

    monkeypatch.setattr(
        "dust_core.bootstrap.DUSTDataPaths",
        lambda: data_paths,
    )

    dust = create_dust()

    ai = dust.inference_service._ai_component
    ai.generate = lambda _prompt, _mode: "Test response."

    dust.start()

    response = dust.ask("Hello from the archive test.")

    assert response == "Test response."

    messages = dust.conversation_archive.get_for_date(
        datetime.now(
            __import__("zoneinfo").ZoneInfo("Asia/Kolkata")
        ).date()
    )

    assert len(messages) == 2

    assert messages[0].role == "user"
    assert messages[0].content == "Hello from the archive test."

    assert messages[1].role == "assistant"
    assert messages[1].content == "Test response."

    assert (
        messages[0].session_id
        == messages[1].session_id
        == str(dust.inference_service.conversation.session_id)
    )

def test_create_dust_has_memory_store():
    from dust_core.memory import MemoryStore

    dust = create_dust()

    assert dust.memory_store is not None
    assert isinstance(
        dust.memory_store,
        MemoryStore,
    )

def test_create_dust_has_memory_retriever():
    from dust_core.memory_retriever import MemoryRetriever

    dust = create_dust()

    assert dust.inference_service.memory_retriever is not None
    assert isinstance(
        dust.inference_service.memory_retriever,
        MemoryRetriever,
    )