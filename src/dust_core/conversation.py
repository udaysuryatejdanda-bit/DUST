from dataclasses import dataclass, field
from typing import Literal
from uuid import UUID, uuid4

Role = Literal["user", "assistant"]


@dataclass(frozen=True)
class ConversationMessage:
    """A single message in a DUST conversation."""

    role: Role
    content: str


@dataclass
class ConversationSession:
    """In-memory conversation context for the current DUST session."""
    session_id: UUID = field(default_factory=uuid4)
    messages: list[ConversationMessage] = field(default_factory=list)

    def add_user(self, content: str) -> None:
        """Add a user message to the conversation."""
        self.messages.append(
            ConversationMessage(
                role="user",
                content=content,
            )
        )

    def add_assistant(self, content: str) -> None:
        """Add a DUST response to the conversation."""
        self.messages.append(
            ConversationMessage(
                role="assistant",
                content=content,
            )
        )

    def history(self) -> tuple[ConversationMessage, ...]:
        """Return an immutable snapshot of the conversation."""
        return tuple(self.messages)

    def clear(self) -> None:
        """Clear the current conversation."""
        self.messages.clear()

    def format_for_model(self) -> str:
        """Format the conversation for model context."""
        if not self.messages:
            return ""

        lines = []

        for message in self.messages:
            role = "User" if message.role == "user" else "DUST"
            lines.append(f"{role}: {message.content}")

        return "\n".join(lines)