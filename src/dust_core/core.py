from datetime import date, datetime, timezone
from .inference import InferenceMode
from .config import DUSTConfig
from .events import DUSTEvent, EventType
from .inference_service import InferenceService
from .runtime import RuntimeState, can_transition
from .platform import Platform
from .component_manager import ComponentManager
from .self_awareness import (
    DUSTCapabilities,
    DUSTSelfState,
)
from .ownership import DUSTOwnership
from .ownership_service import OwnershipService
from .ownership_store import OwnershipStore
from .conversation_archive import ConversationArchive
from .conversation_consolidation_service import (
    ConversationConsolidationService,
)
from .conversation_memory import ConversationMemoryStore
from .conversation_consolidation_store import (
    ConversationConsolidationStore,
)
from .conversation_startup import ConversationStartup
from .memory import MemoryStore
import base64
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PublicKey,
)

from .creator_metadata import CREATOR_PUBLIC_KEY
from datetime import date, datetime, timezone

class DUSTCore:
    """Core engine for DUST."""

    def __init__(
      self,
      platform: Platform,
      config: DUSTConfig,
      inference_service: InferenceService | None = None,
      component_manager: ComponentManager | None = None,
      ownership: DUSTOwnership | None = None,
      ownership_store: OwnershipStore | None = None,
      conversation_archive: ConversationArchive | None = None,
      conversation_memory_store: ConversationMemoryStore | None = None,
      memory_store: MemoryStore | None = None,
      conversation_consolidation_store: ConversationConsolidationStore | None = None,
      conversation_consolidation_service: ConversationConsolidationService | None = None,
      conversation_startup: ConversationStartup | None = None,
     ):
        
        self.name = config.name
        self.version = config.version
        self.debug = config.debug
        self.platform = platform
        self.runtime_state = RuntimeState.STOPPED
        self.error_reason: str | None = None
        self.events: list[DUSTEvent] = []
        self.inference_service = inference_service
        self.component_manager = component_manager
        self.ownership = ownership
        self.ownership_store = ownership_store
        self.conversation_archive = conversation_archive
        self.conversation_memory_store = conversation_memory_store
        self.conversation_consolidation_store = conversation_consolidation_store
        self.conversation_consolidation_service = (
    conversation_consolidation_service
)
        self.conversation_startup = conversation_startup
        self.ownership_service = (
             OwnershipService(ownership)
             if ownership is not None
             else None
        )
        self.memory_store = memory_store
        
    def status(self) -> str:
        return "DUST core is operational."

    def platform_name(self) -> str:
        return self.platform.get_platform_name()
    
    def state(self) -> RuntimeState:
        """Return the current DUST runtime state."""
        return self.runtime_state

    def self_state(self) -> DUSTSelfState:
        """Return an authoritative snapshot of DUST's current state."""
        if self.inference_service is None:
            raise RuntimeError(
                "DUST self-awareness requires an inference service."
            )

        identity = self.inference_service.identity

        if self.ownership is None:
            creator_name = "Unknown"
            primary_user = None
            primary_user_confirmed = False
        else:
            creator_name = self.ownership.creator.name
            primary_user = self.ownership.installation.primary_user
            primary_user_confirmed = (
            self.ownership.installation.primary_user_confirmed
            )
        creator_verified = False

        if self.ownership is not None:
            try:
                trusted_public_key = Ed25519PublicKey.from_public_bytes(
                    base64.b64decode(
                        CREATOR_PUBLIC_KEY,
                        validate=True,
                    )
                )

                creator_verified = (
                    self.ownership.creator.verify(
                        trusted_public_key
                    )
                )
            except (
                ValueError,
                TypeError,
            ):
                creator_verified = False

        current_user_is_creator = (
            creator_verified
            and primary_user is not None
            and primary_user.strip().casefold()
            == creator_name.strip().casefold()
        )

        brain_manager = self.inference_service.brain_manager

        capabilities = DUSTCapabilities(
            local_inference=True,
            normal_inference=True,
            deep_inference=True,
            conversation_memory=(
                self.conversation_memory_store is not None
            ),
            persistent_memory=(
                self.memory_store is not None
            ),
            web_access=False,
            tools=False,
            voice=False,
            model_switching=brain_manager is not None,
        )

        if brain_manager is not None:
            current_model = brain_manager.active_name()
            active_brain = brain_manager.active_id()
            available_brains = brain_manager.list_available()
            backend = "Ollama"
        else:
            current_model = self.inference_service.ai_component.model.name
            active_brain = "Unknown"
            available_brains = ()
            backend = "Ollama"

        return DUSTSelfState.from_runtime(
             identity_name=identity.name,
             platform=self.platform_name(),
             runtime_state=self.runtime_state,
             current_model=current_model,
             backend=backend,
             active_brain=active_brain,
             available_brains=available_brains,
             creator_name=creator_name,
             primary_user=primary_user,
             primary_user_confirmed=primary_user_confirmed,
             creator_verified=creator_verified,
             current_user_is_creator=current_user_is_creator,
             capabilities=capabilities,
        )

    def get_ownership(self) -> OwnershipService:
        """Return the DUST ownership service."""
        if self.ownership_service is None:
            raise RuntimeError(
                "DUST ownership is not configured."
            )

        return self.ownership_service

    def bind_creator_key(self, creator_key) -> None:
        """Bind the real Creator Key to this DUST installation."""
        if self.ownership_service is None:
            raise RuntimeError(
                "DUST ownership is not configured."
            )

        new_ownership = (
            self.ownership_service.bind_creator_key(
                creator_key
            )
        )

        self.ownership = new_ownership

        if self.ownership_store is not None:
            self.ownership_store.save(
                self.ownership
            )

    def needs_ownership_initialization(self) -> bool:
        """Return whether DUST needs first-run primary-user setup."""
        if self.ownership_service is None:
            raise RuntimeError(
                "DUST ownership is not configured."
            )

        return self.ownership_service.needs_initialization()

    def initialize_primary_user(self, name: str) -> None:
        """Initialize and persist the primary user for this installation."""
        if self.ownership_service is None:
            raise RuntimeError(
                "DUST ownership is not configured."
            )

        if self.ownership_store is None:
            raise RuntimeError(
                "DUST ownership store is not configured."
            )

        self.ownership_service.initialize(name)
        self.ownership_store.save(self.ownership)

    def ask(
        self,
        prompt: str,
        mode: InferenceMode = InferenceMode.NORMAL,
    ) -> str:
        """Generate a response through DUST's inference service."""
        if self.runtime_state != RuntimeState.RUNNING:
            raise RuntimeError(
                "DUST must be RUNNING before inference is allowed."
            )

        if self.inference_service is None:
            raise RuntimeError(
                "DUST inference service is not configured."
            )

        return self.inference_service.ask(prompt, mode)

    def switch_brain(self, brain_id: str) -> str:
        """Switch DUST to another registered brain."""
        if self.inference_service is None:
            raise RuntimeError(
                "DUST inference service is not configured."
            )

        return self.inference_service.switch_brain(brain_id)

    def clear_conversation(self) -> None:
        """Clear the current DUST conversation session."""
        if self.inference_service is None:
            raise RuntimeError(
                "DUST inference service is not configured."
            )

        self.inference_service.conversation.clear()

    
    def _transition(self, target: RuntimeState) -> None:
        """Move the DUST runtime to a valid target state."""
        if not can_transition(self.runtime_state, target):
            raise RuntimeError(
                f"Invalid DUST runtime transition: "
                f"{self.runtime_state.value} -> {target.value}"
            )

        self.runtime_state = target

    def _emit_event(
        self,
        event_type: EventType,
        message: str,
    ) -> None:
        """Record a runtime event."""
        event = DUSTEvent(
            event_type=event_type,
            message=message,
            timestamp=datetime.now(timezone.utc),
        )

        self.events.append(event)

    def get_events(self) -> tuple[DUSTEvent, ...]:
       """Return an immutable snapshot of the runtime event history."""
       return tuple(self.events)
    
    def get_last_event(self) -> DUSTEvent | None:
       """Return the most recent runtime event, if one exists."""
       if not self.events:
        return None

       return self.events[-1]
    
    def get_errors(self) -> tuple[DUSTEvent, ...]:
      """Return all recorded ERROR events."""
      return tuple(
        event
        for event in self.events
        if event.event_type == EventType.ERROR
      )
    
    def _fail(self, reason: str) -> None:
        """Move the DUST runtime into the ERROR state with a reason."""
        self._transition(RuntimeState.ERROR)
        self.error_reason = reason

        self._emit_event(
            EventType.ERROR,
            reason,
        )

    def recover(self) -> None:
         """Recover the DUST runtime from an error state."""
         if self.runtime_state != RuntimeState.ERROR:
          raise RuntimeError(
            "DUST can only recover from the ERROR state."
        )

         self._transition(RuntimeState.STOPPED)
         self.error_reason = None

         self._emit_event(
         EventType.RECOVERED,
         "DUST runtime recovered.",
        )

    def start(self) -> None:
        """Start the DUST runtime."""
        self._transition(RuntimeState.STARTING)

        if self.component_manager is not None:
            self.component_manager.start_all()

        self._transition(RuntimeState.RUNNING)

        self._emit_event(
            EventType.STARTED,
            "DUST runtime started.",
        )

        self.run_conversation_startup()

    def stop(self) -> None:
        """Stop the DUST runtime."""
        self._transition(RuntimeState.STOPPING)

        if self.component_manager is not None:
            self.component_manager.stop_all()

        self._transition(RuntimeState.STOPPED)

        self._emit_event(
            EventType.STOPPED,
            "DUST runtime stopped.",
        )

    def get_conversation_consolidation_service(
    self,
    ) -> ConversationConsolidationService:
        """Return the conversation consolidation service."""
        if self.conversation_consolidation_service is None:
            raise RuntimeError(
                "Conversation consolidation is not configured."
            )

        return self.conversation_consolidation_service

    def compress_conversation_date(
    self,
    period_date: date,
    ):
       """Manually consolidate one archived conversation day."""
       if self.conversation_consolidation_service is None:
        raise RuntimeError(
            "Conversation consolidation is not configured."
        )

       return self.conversation_consolidation_service.consolidate_period(
        period_date
    )

    def recompress_conversation_date(
       self,
       period_date: date,
):
      """Recompress one archived conversation day."""
      if self.conversation_consolidation_service is None:
          raise RuntimeError(
            "Conversation consolidation is not configured."
        )

      return self.conversation_consolidation_service.recompress_period(
        period_date
    )

    def run_conversation_startup(self) -> None:
        """Run overdue conversation consolidation without blocking startup."""
        if self.conversation_startup is None:
            return

        try:
            self.conversation_startup.consolidate_if_due(
                datetime.now(timezone.utc)
            )
        except Exception as exc:
            self._emit_event(
                EventType.ERROR,
                f"Conversation consolidation failed: {exc}",
            )