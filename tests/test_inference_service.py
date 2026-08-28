from unittest.mock import Mock

from dust_core.ai_component import AIComponent
from dust_core.inference import InferenceMode
from dust_core.inference_service import InferenceService
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from dust_core.conversation_archive import ConversationArchive
from dust_core.memory_context import MemoryContextAssembler
from dust_core.memory_retriever import (
    MemoryRetriever,
    RetrievedMemory,
)

from dust_core.conversation_memory import (
    ConversationMemoryStore,
    DailyConversationMemory,
)
from dust_core.local_embedding_provider import (
    MultilingualE5EmbeddingProvider,
)
from dust_core.memory import MemoryStore
from dust_core.memory_embedding_store import MemoryEmbeddingStore
from dust_core.memory_retriever import MemoryRetriever
from dust_core.brain_manager import BrainManager
from dust_core.brain_manager import BrainManager
from dust_core.qwen_model import QwenModel


def test_inference_service_forwards_request():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "test response"

    service = InferenceService(ai)

    response = service.ask(
        "Hello",
        InferenceMode.NORMAL,
    )

    ai.generate.assert_called_once()

    contextual_prompt = ai.generate.call_args.args[0]
    mode = ai.generate.call_args.args[1]

    assert "You are DUST." in contextual_prompt
    assert "temporary and replaceable" in contextual_prompt
    assert "Current conversation:" in contextual_prompt
    assert "User: Hello" in contextual_prompt
    assert "Respond to the latest user message as DUST." in contextual_prompt
    assert mode == InferenceMode.NORMAL


from unittest.mock import Mock

from dust_core.ai_component import AIComponent
from dust_core.identity import DUSTIdentity
from dust_core.inference import InferenceMode
from dust_core.inference_service import InferenceService


def test_inference_service_uses_dust_identity():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "I'm DUST."

    identity = DUSTIdentity()

    service = InferenceService(
        ai,
        identity,
    )

    response = service.ask("What is your name?")

    assert response == "I'm DUST."

    ai.generate.assert_called_once()

    contextual_prompt = ai.generate.call_args.args[0]

    assert "You are DUST." in contextual_prompt
    assert "temporary and replaceable" in contextual_prompt
    assert "What is your name?" in contextual_prompt

    assert ai.generate.call_args.args[1] == InferenceMode.NORMAL

from dust_core.runtime import RuntimeState
from dust_core.self_awareness import DUSTSelfState
from dust_core.self_state_provider import SelfStateProvider

def test_inference_service_uses_self_state():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "I am DUST."

    state = DUSTSelfState.from_runtime(
        identity_name="DUST",
        platform="Windows",
        runtime_state=RuntimeState.RUNNING,
        current_model="qwen3:8b-q4_K_M",
        backend="Ollama",
    )

    provider = SelfStateProvider(lambda: state)

    service = InferenceService(
        ai,
        self_state_provider=provider,
    )

    service.ask("What are your current capabilities?")

    contextual_prompt = ai.generate.call_args.args[0]

    assert "Authoritative DUST self-state:" in contextual_prompt
    assert "Identity: DUST" in contextual_prompt
    assert "Runtime state: running" in contextual_prompt
    assert "Current model: qwen3:8b-q4_K_M" in contextual_prompt
    assert "Model backend: Ollama" in contextual_prompt
    assert "Conversation memory: UNAVAILABLE" in contextual_prompt
    assert "Persistent memory: UNAVAILABLE" in contextual_prompt
    assert "Web access: UNAVAILABLE" in contextual_prompt
    assert "Tools: UNAVAILABLE" in contextual_prompt
    assert "Voice: UNAVAILABLE" in contextual_prompt
    assert "Model switching: UNAVAILABLE" in contextual_prompt
    assert "What are your current capabilities?" in contextual_prompt

def test_inference_service_preserves_conversation_context():
    ai = Mock(spec=AIComponent)
    ai.generate.side_effect = [
        "Nice to meet you, Surya.",
        "Your name is Surya.",
    ]

    service = InferenceService(ai)

    first_response = service.ask("My name is Surya.")
    second_response = service.ask("What is my name?")

    assert first_response == "Nice to meet you, Surya."
    assert second_response == "Your name is Surya."

    assert ai.generate.call_count == 2

    second_prompt = ai.generate.call_args_list[1].args[0]

    assert "User: My name is Surya." in second_prompt
    assert "DUST: Nice to meet you, Surya." in second_prompt
    assert "User: What is my name?" in second_prompt

def test_new_inference_service_has_fresh_conversation():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "response"

    service = InferenceService(ai)

    service.ask("My name is Surya.")

    history = service.conversation.history()

    assert len(history) == 2
    assert history[0].role == "user"
    assert history[0].content == "My name is Surya."
    assert history[1].role == "assistant"
    assert history[1].content == "response"


def test_conversation_can_be_cleared():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "response"

    service = InferenceService(ai)

    service.ask("My name is Surya.")

    assert service.conversation.history()

    service.conversation.clear()

    assert service.conversation.history() == ()
    assert service.conversation.format_for_model() == ""

def test_inference_service_archives_user_and_assistant_messages(
    tmp_path: Path,
):
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "Hello from DUST."

    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    service = InferenceService(
        ai,
        conversation_archive=archive,
    )

    response = service.ask("Hello DUST.")

    assert response == "Hello from DUST."

    messages = archive.get_for_date(
        datetime.now(ZoneInfo("Asia/Kolkata")).date()
    )

    assert len(messages) == 2

    assert messages[0].role == "user"
    assert messages[0].content == "Hello DUST."

    assert messages[1].role == "assistant"
    assert messages[1].content == "Hello from DUST."

    assert messages[0].session_id == messages[1].session_id
    assert messages[0].session_id == str(
        service.conversation.session_id
    )

    assert messages[0].timestamp.tzinfo is not None
    assert messages[1].timestamp.tzinfo is not None

def test_inference_service_does_not_archive_failed_assistant_response(
    tmp_path: Path,
):
    ai = Mock(spec=AIComponent)
    ai.generate.side_effect = RuntimeError(
        "Local model failed."
    )

    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    service = InferenceService(
        ai,
        conversation_archive=archive,
    )

    try:
        service.ask("This should fail.")
        assert False, "Expected RuntimeError"
    except RuntimeError:
        pass

    messages = archive.get_for_date(
        datetime.now(ZoneInfo("Asia/Kolkata")).date()
    )

    assert len(messages) == 1
    assert messages[0].role == "user"
    assert messages[0].content == "This should fail."

def test_clearing_conversation_does_not_delete_archive(
    tmp_path: Path,
):
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "Archived response."

    archive = ConversationArchive(
        tmp_path / "conversation.jsonl"
    )

    service = InferenceService(
        ai,
        conversation_archive=archive,
    )

    service.ask("Remember this conversation.")
    service.conversation.clear()

    messages = archive.get_for_date(
        datetime.now(ZoneInfo("Asia/Kolkata")).date()
    )

    assert len(messages) == 2
    assert messages[0].content == "Remember this conversation."
    assert messages[1].content == "Archived response."

def test_inference_service_uses_memory_context_assembler():
    from unittest.mock import Mock

    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "response"

    retriever = Mock(spec=MemoryRetriever)

    memory = RetrievedMemory(
        kind="conversation",
        score=1.0,
        content="DUST uses daily memory consolidation.",
        source_key="2026-08-20",
    )

    retriever.retrieve.return_value = (memory,)

    assembler = MemoryContextAssembler()

    service = InferenceService(
        ai,
        memory_retriever=retriever,
        memory_context_assembler=assembler,
    )

    service.ask("What did we decide about memory?")

    contextual_prompt = ai.generate.call_args.args[0]

    assert "[DUST MEMORY]" in contextual_prompt
    assert "Type: conversation" in contextual_prompt
    assert "Source: 2026-08-20" in contextual_prompt
    assert (
        "DUST uses daily memory consolidation."
        in contextual_prompt
    )
    assert "[/DUST MEMORY]" in contextual_prompt

class IntegrationEmbeddingProvider:
    """Deterministic embeddings for inference integration tests."""

    model_name = "integration-test-model"

    def embed_query(
        self,
        text: str,
    ) -> tuple[float, ...]:
        if "python" in text.lower():
            return (1.0, 0.0, 0.0, 0.0)
        return (0.0, 0.0, 0.0, 0.0)

    def embed_document(
        self,
        text: str,
    ) -> tuple[float, ...]:
        if "python" in text.lower():
            return (1.0, 0.0, 0.0, 0.0)
        return (0.0, 0.0, 0.0, 0.0)

def test_inference_service_retrieves_persistent_memory_end_to_end(
    tmp_path: Path,
):
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "Python is your preferred language."

    conversation_store = ConversationMemoryStore()

    memory_store = MemoryStore()
    memory_store.remember(
        key="favorite_language",
        value="Python",
        category="preference",
        source="explicit_user_statement",
    )

    embedding_store = MemoryEmbeddingStore(
        tmp_path / "embeddings.json"
    )

    retriever = MemoryRetriever(
        conversation_memory_store=conversation_store,
        memory_store=memory_store,
        embedding_provider=IntegrationEmbeddingProvider(),
        embedding_store=embedding_store,
    )

    assembler = MemoryContextAssembler()

    service = InferenceService(
        ai,
        memory_retriever=retriever,
        memory_context_assembler=assembler,
    )

    response = service.ask(
        "What programming language do I prefer?"
    )

    contextual_prompt = ai.generate.call_args.args[0]

    assert "favorite_language" in contextual_prompt
    assert "Python" in contextual_prompt
    assert "[DUST MEMORY]" in contextual_prompt
    assert "Type: long_term" in contextual_prompt
    assert "[/DUST MEMORY]" in contextual_prompt

def test_inference_service_automatically_persists_durable_memory():
    ai = Mock(spec=AIComponent)
    ai.generate.return_value = "Got it."

    memory_service = Mock()

    from dust_core.automatic_memory import (
        AutomaticMemoryCapture,
    )

    capture = AutomaticMemoryCapture(
        memory_service
    )

    service = InferenceService(
        ai,
        automatic_memory_capture=capture,
    )

    response = service.ask(
        "My DUST test code is POINTBREAK-199999."
    )

    assert response == "Got it."

    memory_service.remember.assert_called_once_with(
        key="dust_test_code",
        value="POINTBREAK-199999",
        category="user_fact",
        source="automatic_memory_capture",
    )

    memory_service.save.assert_called_once()

def test_switch_brain_uses_brain_manager():
    class FakeModel:
        def __init__(self, model_name: str):
            self._model_name = model_name

        @property
        def name(self) -> str:
            return self._model_name

        def generate(self, prompt, mode=None) -> str:
            return prompt

    brain_manager = BrainManager()
    brain_manager.register("qwen", FakeModel("qwen-8b"))
    brain_manager.register("qwythos", FakeModel("qwythos-9b"))

    ai = AIComponent(brain_manager)
    service = InferenceService(ai)

    result = service.switch_brain("qwythos")

    assert result == "qwythos-9b"
    assert brain_manager.active_id() == "qwythos"

def test_switch_brain_routes_through_action():
    brain_manager = BrainManager()

    qwen = QwenModel("qwen3:8b-q4_K_M")
    qwythos = QwenModel(
        "richardyoung/qwythos-9b-abliterated:Q4_K_M"
    )

    brain_manager.register("qwen", qwen)
    brain_manager.register("qwythos", qwythos)

    ai = AIComponent(brain_manager)
    service = InferenceService(ai)

    result = service.switch_brain("qwythos")

    assert result == (
        "richardyoung/qwythos-9b-abliterated:Q4_K_M"
    )
    assert brain_manager.active_id() == "qwythos"

def test_inference_service_executes_model_requested_brain_switch():
    brain_manager = BrainManager()

    qwen = QwenModel("qwen3:8b-q4_K_M")
    qwythos = QwenModel(
        "richardyoung/qwythos-9b-abliterated:Q4_K_M"
    )

    brain_manager.register("qwen", qwen)
    brain_manager.register("qwythos", qwythos)

    ai = Mock(spec=AIComponent)
    ai.model = brain_manager
    ai.generate.side_effect = [
        '<ACTION>{"name":"switch_brain","brain_id":"qwythos"}</ACTION>',
        "I switched brains and can continue.",
    ]

    service = InferenceService(ai)

    response = service.ask("Use whichever brain you think is better.")

    assert response == "I switched brains and can continue."
    assert brain_manager.active_id() == "qwythos"
    assert ai.generate.call_count == 2