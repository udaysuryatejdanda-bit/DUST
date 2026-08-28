from .ai_component import AIComponent
from .component_manager import ComponentManager
from .config import DUSTConfig
from .core import DUSTCore
from .identity import DUSTIdentity
from .inference_service import InferenceService
from .qwen_model import QwenModel
from .self_state_provider import SelfStateProvider
from .windows_platform import WindowsPlatform
from .ownership_store import OwnershipStore
from .data_paths import DUSTDataPaths
from .conversation_archive import ConversationArchive
from .conversation_memory import ConversationMemoryStore
from .conversation_consolidation_store import (
    ConversationConsolidationStore,
)
from .conversation_consolidator import ConversationConsolidator
from .local_summarizer import LocalConversationSummarizer
from .conversation_consolidation_service import (
    ConversationConsolidationService,
)
from .conversation_startup import ConversationStartup
from .memory import MemoryStore

from .memory_embedding_store import MemoryEmbeddingStore
from .memory_retriever import MemoryRetriever
from .local_embedding_provider import (
    MultilingualE5EmbeddingProvider,
)
import threading
from .memory_service import MemoryService
from .automatic_memory import AutomaticMemoryCapture
from .brain_manager import BrainManager

def create_dust() -> DUSTCore:
    """Create a fully configured DUST instance."""
    config = DUSTConfig()
    platform = WindowsPlatform()

    qwen_brain = QwenModel("qwen3:8b-q4_K_M")
    qwythos_brain = QwenModel(
        "richardyoung/qwythos-9b-abliterated:Q4_K_M"
    )

    brain_manager = BrainManager()
    brain_manager.register("qwen", qwen_brain)
    brain_manager.register("qwythos", qwythos_brain)

    ai_component = AIComponent(brain_manager)

    identity = DUSTIdentity()

    ownership_store = OwnershipStore()
    ownership = ownership_store.load_or_create()
    data_paths = DUSTDataPaths()

    conversation_archive = ConversationArchive(
        data_paths.conversation_archive_file
    )

    conversation_memory_store = ConversationMemoryStore.load_or_create(
        data_paths.conversation_memory_file
    )
    memory_store = MemoryStore.load_or_create(
        data_paths.memory_file
    )

    memory_service = MemoryService(memory_store)

    automatic_memory_capture = AutomaticMemoryCapture(memory_service)

    embedding_store = MemoryEmbeddingStore.load_or_create(
        data_paths.embedding_file
    )

    embedding_provider = MultilingualE5EmbeddingProvider(
        device="cpu"
    )
    embedding_warmup_thread = threading.Thread(
        target=embedding_provider.warm_up,
        name="dust-e5-warmup",
        daemon=True,
    )

    embedding_warmup_thread.start()

    memory_retriever = MemoryRetriever(
        conversation_memory_store=conversation_memory_store,
        memory_store=memory_store,
        embedding_provider=embedding_provider,
        embedding_store=embedding_store,
    )


    conversation_consolidation_store = (
        ConversationConsolidationStore.load_or_create(
            data_paths.consolidation_ledger_file
        )
    )

    conversation_consolidator = ConversationConsolidator(
        conversation_archive
    )

    local_summarizer = LocalConversationSummarizer(
        brain_manager
    )

    conversation_consolidation_service = (
        ConversationConsolidationService(
            archive=conversation_archive,
            consolidator=conversation_consolidator,
            summarizer=local_summarizer,
            memory_store=conversation_memory_store,
            consolidation_store=conversation_consolidation_store,
            brain_manager=brain_manager,
        )
    )
    conversation_startup = ConversationStartup(
        conversation_consolidation_service
    )

    component_manager = ComponentManager()
    component_manager.register(ai_component)

    inference_service = InferenceService(
        ai_component,
        identity,
        conversation_archive=conversation_archive,
        memory_retriever=memory_retriever,
        automatic_memory_capture=automatic_memory_capture,
    )

    dust = DUSTCore(
        platform,
        config,
        inference_service,
        component_manager,
        ownership,
        ownership_store,
        conversation_archive,
        conversation_memory_store,
        memory_store,
        conversation_consolidation_store,
        conversation_consolidation_service,
        conversation_startup,
    )
    self_state_provider = SelfStateProvider(dust.self_state)
    inference_service.set_self_state_provider(self_state_provider)

    return dust

