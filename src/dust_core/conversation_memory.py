from dataclasses import dataclass, field
from datetime import date, datetime, timezone
import json
from pathlib import Path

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

    def __init__(self, path: Path | None = None) -> None:
        self._memories: dict[date, DailyConversationMemory] = {}
        self._path = path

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

    @property
    def path(self) -> Path | None:
        """Return the configured persistence path."""
        return self._path

    def save(self) -> None:
        """Persist compressed conversation memories."""
        if self._path is None:
            raise RuntimeError(
                "Conversation-memory persistence path is not configured."
            )

        self._path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        payload = {
            "schema_version": 1,
            "memories": [
                {
                    "period_date": memory.period_date.isoformat(),
                    "summary": memory.summary,
                    "important_facts": list(
                        memory.important_facts
                    ),
                    "decisions": list(memory.decisions),
                    "open_topics": list(memory.open_topics),
                    "source_period_start": (
                        memory.source_period_start.isoformat()
                        if memory.source_period_start is not None
                        else None
                    ),
                    "source_period_end": (
                        memory.source_period_end.isoformat()
                        if memory.source_period_end is not None
                        else None
                    ),
                    "created_at": memory.created_at.isoformat(),
                }
                for memory in self._memories.values()
            ],
        }

        temporary_path = self._path.with_suffix(
            self._path.suffix + ".tmp"
        )

        temporary_path.write_text(
            json.dumps(payload, indent=2),
            encoding="utf-8",
        )

        temporary_path.replace(self._path)

    @classmethod
    def load(cls, path: Path) -> "ConversationMemoryStore":
        """Load compressed conversation memories from disk."""
        if not path.exists():
            raise FileNotFoundError(
                f"Conversation-memory file not found: {path}"
            )

        payload = json.loads(
            path.read_text(encoding="utf-8")
        )

        if payload.get("schema_version") != 1:
            raise ValueError(
                "Unsupported conversation-memory schema version."
            )

        store = cls(path)

        for item in payload.get("memories", []):
            memory = DailyConversationMemory(
                period_date=date.fromisoformat(
                    item["period_date"]
                ),
                summary=item["summary"],
                important_facts=tuple(
                    item.get("important_facts", [])
                ),
                decisions=tuple(
                    item.get("decisions", [])
                ),
                open_topics=tuple(
                    item.get("open_topics", [])
                ),
                source_period_start=(
                    datetime.fromisoformat(
                        item["source_period_start"]
                    )
                    if item["source_period_start"] is not None
                    else None
                ),
                source_period_end=(
                    datetime.fromisoformat(
                        item["source_period_end"]
                    )
                    if item["source_period_end"] is not None
                    else None
                ),
                created_at=datetime.fromisoformat(
                    item["created_at"]
                ),
            )

            store._memories[memory.period_date] = memory

        return store

    @classmethod
    def load_or_create(
        cls,
        path: Path,
    ) -> "ConversationMemoryStore":
        """Load an existing store or create a new one."""
        if path.exists():
            return cls.load(path)

        return cls(path)