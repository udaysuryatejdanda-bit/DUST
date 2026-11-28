from .ai_component import AIComponent
from datetime import datetime
from .identity import DUSTIdentity
from .inference import InferenceMode
from .self_state_provider import SelfStateProvider
from .conversation import ConversationSession
from .conversation_archive import ConversationArchive
from .memory_retriever import MemoryRetriever
from .memory_context import MemoryContextAssembler
from .automatic_memory import AutomaticMemoryCapture
from .brain_manager import BrainManager
from .switch_brain_action import SwitchBrainAction
import json
import re

class InferenceService:
    """Public inference interface for DUST."""

    def __init__(
        self,
        ai_component: AIComponent,
        identity: DUSTIdentity | None = None,
        self_state_provider: SelfStateProvider | None = None,
        conversation: ConversationSession | None = None,
        conversation_archive: ConversationArchive | None = None,
        memory_retriever: MemoryRetriever | None = None,
        memory_context_assembler: MemoryContextAssembler | None = None,
        automatic_memory_capture: AutomaticMemoryCapture | None = None,
    ):
        self._ai_component = ai_component
        self._identity = identity or DUSTIdentity()
        self._self_state_provider = self_state_provider
        self._conversation = conversation or ConversationSession()
        self._conversation_archive = conversation_archive
        self._memory_retriever = memory_retriever
        self._memory_context_assembler = (
            memory_context_assembler or MemoryContextAssembler()
        )
        self._automatic_memory_capture = (
            automatic_memory_capture
        )
    @property
    def memory_retriever(self) -> MemoryRetriever | None:
        """Return the configured memory retriever."""
        return self._memory_retriever

    @property
    def conversation_archive(self) -> ConversationArchive | None:
        """Return the raw conversation archive, if configured."""
        return self._conversation_archive

    @property
    def conversation(self) -> ConversationSession:
        """Return the current DUST conversation session."""
        return self._conversation

    @property
    def identity(self) -> DUSTIdentity:
        """Return the identity used by the inference layer."""
        return self._identity

    @property
    def ai_component(self) -> AIComponent:
          """Return DUST's active AI component."""
          return self._ai_component

    @property
    def brain_manager(self) -> BrainManager | None:
        """Return the brain manager when multi-brain inference is configured."""
        model = self._ai_component.model

        if isinstance(model, BrainManager):
          return model

        return None

    def switch_brain(self, brain_id: str) -> str:
        """Switch DUST to another registered brain."""
        brain_manager = self.brain_manager

        if brain_manager is None:
            raise RuntimeError(
                "Multi-brain inference is not configured."
            )

        action = SwitchBrainAction(brain_manager)
        result = action.execute(brain_id=brain_id)

        if not result.success:
            raise KeyError(result.message)

        return result.data["model"]

    def ask(
        self,
        prompt: str,
        mode: InferenceMode = InferenceMode.NORMAL,
    ) -> str:
        """Generate a response using DUST identity, self-state, and conversation."""
        self._conversation.add_user(prompt)
        if self._conversation_archive is not None:
            self._conversation_archive.append(
                session_id=str(self._conversation.session_id),
                role="user",
                content=prompt,
            )
        contextual_prompt = f"{self._identity.system_prompt()}\n\n"

        current_time = datetime.now().astimezone()

        contextual_prompt += (
            "Authoritative system date and time:\n"
            f"Current date: {current_time.strftime('%A, %d %B %Y')}\n"
            f"Current time: {current_time.strftime('%I:%M:%S %p')}\n"
            f"Timezone: {current_time.tzname()}\n"
            "This information comes from the host operating system. "
            "Use it when answering questions about today's date or time. "
            "Do not substitute a remembered, training, or simulated date.\n\n"
        )

        if self._automatic_memory_capture is not None:
            try:
                self._automatic_memory_capture.capture(
                    prompt
                )
            except Exception:
                # Automatic memory capture must never
                # prevent the current response.
                pass

        if self._self_state_provider is not None:
            self_state = self._self_state_provider.get()

            contextual_prompt += (
                "Authoritative DUST self-state:\n"
                f"{self_state.describe()}\n\n"
            )

        history = self._conversation.format_for_model()

        memories = ()

        if self._memory_retriever is not None:
            memories = self._memory_retriever.retrieve(
                prompt,
                limit=5,
            )

        memory_context = self._memory_context_assembler.assemble(
            memories
        )

        if memory_context.text:
            contextual_prompt += (
                "Relevant DUST memories:\n"
                f"{memory_context.text}\n\n"
            )

        if history:
            contextual_prompt += (
                "Current conversation:\n"
                f"{history}\n\n"
            )

        contextual_prompt += "Respond to the latest user message as DUST."

        response = self._ai_component.generate(
            contextual_prompt,
            mode,
        )

        action_request = self._parse_action_request(response)

        if action_request is not None:
            brain_id = action_request["brain_id"]

            brain_manager = self.brain_manager

            if brain_manager is None:
                response = (
                    "The requested brain switch is unavailable."
                )
            else:
                action = SwitchBrainAction(brain_manager)
                result = action.execute(
                    brain_id=brain_id,
                )

                if result.success:
                    updated_state = None

                    if self._self_state_provider is not None:
                        updated_state = (
                            self._self_state_provider.get()
                        )

                    contextual_prompt += (
                        "\n\nThe requested brain-switch action "
                        "was executed successfully.\n"
                        f"Action result: {result.message}\n"
                    )

                    if updated_state is not None:
                        contextual_prompt += (
                            "Updated authoritative DUST self-state:\n"
                            f"{updated_state.describe()}\n"
                        )

                    contextual_prompt += (
                        "\nThe action is complete. "
                        "Respond normally to the user's request. "
                        "Do not output another action request."
                    )

                    response = self._ai_component.generate(
                        contextual_prompt,
                        mode,
                    )
                else:
                    response = result.message

        self._conversation.add_assistant(response)

        if self._conversation_archive is not None:
            self._conversation_archive.append(
                session_id=str(self._conversation.session_id),
                role="assistant",
                content=response,
            )

        return response

    def set_self_state_provider(
        self,
        provider: SelfStateProvider,
    ) -> None:
        """Attach the authoritative DUST self-state provider."""
        self._self_state_provider = provider

    @staticmethod
    def _parse_action_request(response: str) -> dict | None:
        """Parse one exact DUST action request."""
        match = re.fullmatch(
            r"\s*<ACTION>\s*(\{.*\})\s*</ACTION>\s*",
            response,
            re.DOTALL,
        )

        if match is None:
            return None

        try:
            action = json.loads(match.group(1))
        except json.JSONDecodeError:
            return None

        if not isinstance(action, dict):
            return None

        if action.get("name") != "switch_brain":
            return None

        brain_id = action.get("brain_id")

        if not isinstance(brain_id, str) or not brain_id.strip():
            return None

        return action