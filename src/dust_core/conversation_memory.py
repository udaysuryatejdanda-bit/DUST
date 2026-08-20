from dataclasses import dataclass, field
from datetime import date, datetime, timezone


@dataclass(frozen=True)
class DailyConversationMemory:
    """Compressed memory of one DUST conversation period."""

    period_date: date
    summary: str
    important_facts: tuple[str, ...] = ()
    decisions: tuple[str, ...] = ()
    open_topics: tuple[str, ...] = ()
    source_period_start: datetime | None = None
    source_period_end: datetime | None = None
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def as_text(self) -> str:
        """Return the compressed conversation memory as readable text."""
        lines = [
            f"Date: {self.period_date.isoformat()}",
            f"Summary: {self.summary}",
        ]

        if self.important_facts:
            lines.append("Important facts:")
            lines.extend(
                f"- {fact}" for fact in self.important_facts
            )

        if self.decisions:
            lines.append("Decisions:")
            lines.extend(
                f"- {decision}" for decision in self.decisions
            )

        if self.open_topics:
            lines.append("Open topics:")
            lines.extend(
                f"- {topic}" for topic in self.open_topics
            )

        return "\n".join(lines)


class ConversationMemoryStore:
    """Store compressed daily conversation memories."""

    def __init__(self) -> None:
        self._memories: dict[date, DailyConversationMemory] = {}

    def add(
        self,
        memory: DailyConversationMemory,
    ) -> DailyConversationMemory:
        """Add or replace a daily conversation memory."""
        self._memories[memory.period_date] = memory
        return memory

    def get(
        self,
        period_date: date,
    ) -> DailyConversationMemory | None:
        """Return the memory for a specific day."""
        return self._memories.get(period_date)

    def list_memories(
        self,
    ) -> tuple[DailyConversationMemory, ...]:
        """Return all daily conversation memories."""
        return tuple(
            self._memories[period]
            for period in sorted(self._memories)
        )

    def delete(self, period_date: date) -> bool:
        """Delete a daily conversation memory."""
        return self._memories.pop(period_date, None) is not None

    def clear(self) -> None:
        """Clear all compressed conversation memories."""
        self._memories.clear()