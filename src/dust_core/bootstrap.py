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
from dust_core import ownership_store

def create_dust() -> DUSTCore:
    """Create a fully configured DUST instance."""
    config = DUSTConfig()
    platform = WindowsPlatform()

    model = QwenModel("qwen3:8b-q4_K_M")
    ai_component = AIComponent(model)

    identity = DUSTIdentity()

    ownership_store = OwnershipStore()
    ownership = ownership_store.load_or_create()

    component_manager = ComponentManager()
    component_manager.register(ai_component)

    inference_service = InferenceService(
        ai_component,
        identity,
    )

    dust = DUSTCore(
        platform,
        config,
        inference_service,
        component_manager,
        ownership,
        ownership_store,
    )

    self_state_provider = SelfStateProvider(dust.self_state)
    inference_service.set_self_state_provider(self_state_provider)

    return dust