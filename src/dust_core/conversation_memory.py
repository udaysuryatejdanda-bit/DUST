from dataclasses import dataclass, field
from datetime import date, datetime, timezone
import json
from pathlib import Path


@dataclass(frozen=True)
class ConversationMemoryUnit:
    """One ordered compressed unit from a day's conversation."""

    period_date: date
    summary: str
    order: int = 1 
    important_facts: tuple[str, ...] = ()
    decisions: tuple[str, ...] = ()
    open_topics: tuple[str, ...] = ()
    source_message_start: int | None = None
    source_message_end: int | None = None
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def as_text(self) -> str:
        """Return this compressed unit as searchable text."""
        lines = [
            f"Date: {self.period_date.isoformat()}",
            f"Order: {self.order}",
            f"Summary: {self.summary}",
        ]

        if self.important_facts:
            lines.append("Important facts:")
            lines.extend(
                f"- {fact}"
                for fact in self.important_facts
            )

        if self.decisions:
            lines.append("Decisions:")
            lines.extend(
                f"- {decision}"
                for decision in self.decisions
            )

        if self.open_topics:
            lines.append("Open topics:")
            lines.extend(
                f"- {topic}"
                for topic in self.open_topics
            )

        return "\n".join(lines)

DailyConversationMemory = ConversationMemoryUnit

class ConversationMemoryStore:
    """Store ordered compressed conversation units by calendar day."""

    SCHEMA_VERSION = 2

    def __init__(
        self,
        path: Path | None = None,
    ) -> None:
        self._memories: dict[
            date,
            tuple[ConversationMemoryUnit, ...],
        ] = {}
        self._path = path

    def add(
        self,
        memory: ConversationMemoryUnit,
    ) -> ConversationMemoryUnit:
        """Add one compressed memory unit for compatibility."""
        self.add_units(
            memory.period_date,
            (memory,),
        )
        return memory

    def add_units(
        self,
        period_date: date,
        units: tuple[ConversationMemoryUnit, ...],
    ) -> None:
        """Store ordered compressed units for one day."""
        if not units:
            raise ValueError(
                "Conversation memory units cannot be empty."
            )

        ordered = tuple(
            sorted(
                units,
                key=lambda unit: unit.order,
            )
        )

        orders = tuple(
            unit.order
            for unit in ordered
        )

        expected_orders = tuple(
            range(1, len(ordered) + 1)
        )

        if orders != expected_orders:
            raise ValueError(
                "Conversation memory unit orders must start at 1 "
                "and increase sequentially."
            )

        for unit in ordered:
            if unit.period_date != period_date:
                raise ValueError(
                    "Conversation memory unit date does not match "
                    "the requested period date."
                )

        self._memories[period_date] = ordered

    def get_units(
        self,
        period_date: date,
    ) -> tuple[ConversationMemoryUnit, ...]:
        """Return ordered compressed units for one day."""
        return self._memories.get(
            period_date,
            (),
        )

    def get(
        self,
        period_date: date,
    ) -> ConversationMemoryUnit | None:
        """Return the first memory unit for a day."""
        units = self.get_units(period_date)

        if not units:
            return None

        return units[0]

    def list_units(
        self,
    ) -> tuple[ConversationMemoryUnit, ...]:
        """Return all compressed units in chronological order."""
        units: list[ConversationMemoryUnit] = []

        for period_date in sorted(self._memories):
            units.extend(
                self._memories[period_date]
            )

        return tuple(units)

    def list_memories(
        self,
    ) -> tuple[ConversationMemoryUnit, ...]:
        """Return compressed units in chronological order."""
        return tuple(
            unit
            for period_date in sorted(self._memories)
            for unit in self._memories[period_date]
        )

    def delete(
        self,
        period_date: date,
    ) -> bool:
        """Delete all compressed units for one day."""
        return (
            self._memories.pop(
                period_date,
                None,
            )
            is not None
        )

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
            "schema_version": self.SCHEMA_VERSION,
            "memories": [
                {
                    "period_date": period_date.isoformat(),
                    "units": [
                        {
                            "period_date": unit.period_date.isoformat(),
                            "order": unit.order,
                            "summary": unit.summary,
                            "important_facts": list(
                                unit.important_facts
                            ),
                            "decisions": list(
                                unit.decisions
                            ),
                            "open_topics": list(
                                unit.open_topics
                            ),
                            "source_message_start": (
                                unit.source_message_start
                            ),
                            "source_message_end": (
                                unit.source_message_end
                            ),
                            "created_at": unit.created_at.isoformat(),
                        }
                        for unit in units
                    ],
                }
                for period_date, units
                in sorted(self._memories.items())
            ],
        }

        temporary_path = self._path.with_suffix(
            self._path.suffix + ".tmp"
        )

        temporary_path.write_text(
            json.dumps(
                payload,
                indent=2,
            ),
            encoding="utf-8",
        )

        temporary_path.replace(
            self._path
        )

    @classmethod
    def load(
        cls,
        path: Path,
    ) -> "ConversationMemoryStore":
        """Load ordered compressed memories from disk."""
        if not path.exists():
            raise FileNotFoundError(
                f"Conversation-memory file not found: {path}"
            )

        payload = json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )

        schema_version = payload.get(
            "schema_version"
        )

        if schema_version == 1:
            return cls._load_v1(
                path,
                payload,
            )

        if schema_version != cls.SCHEMA_VERSION:
            raise ValueError(
                "Unsupported conversation-memory schema version."
            )

        store = cls(path)

        for item in payload.get(
            "memories",
            [],
        ):
            period_date = date.fromisoformat(
                item["period_date"]
            )

            units = tuple(
                ConversationMemoryUnit(
                    period_date=date.fromisoformat(
                        unit["period_date"]
                    ),
                    order=int(unit["order"]),
                    summary=unit["summary"],
                    important_facts=tuple(
                        unit.get(
                            "important_facts",
                            [],
                        )
                    ),
                    decisions=tuple(
                        unit.get(
                            "decisions",
                            [],
                        )
                    ),
                    open_topics=tuple(
                        unit.get(
                            "open_topics",
                            [],
                        )
                    ),
                    source_message_start=(
                        int(
                            unit["source_message_start"]
                        )
                        if unit.get(
                            "source_message_start"
                        ) is not None
                        else None
                    ),
                    source_message_end=(
                        int(
                            unit["source_message_end"]
                        )
                        if unit.get(
                            "source_message_end"
                        ) is not None
                        else None
                    ),
                    created_at=datetime.fromisoformat(
                        unit["created_at"]
                    ),
                )
                for unit in item.get(
                    "units",
                    [],
                )
            )

            if units:
                store.add_units(
                    period_date,
                    units,
                )

        return store

    @classmethod
    def _load_v1(
        cls,
        path: Path,
        payload: dict,
    ) -> "ConversationMemoryStore":
        """Load the previous one-memory-per-day format."""
        store = cls(path)

        for item in payload.get(
            "memories",
            [],
        ):
            period_date = date.fromisoformat(
                item["period_date"]
            )

            unit = ConversationMemoryUnit(
                period_date=period_date,
                order=1,
                summary=item["summary"],
                important_facts=tuple(
                    item.get(
                        "important_facts",
                        [],
                    )
                ),
                decisions=tuple(
                    item.get(
                        "decisions",
                        [],
                    )
                ),
                open_topics=tuple(
                    item.get(
                        "open_topics",
                        [],
                    )
                ),
                created_at=datetime.fromisoformat(
                    item["created_at"]
                ),
            )

            store.add_units(
                period_date,
                (unit,),
            )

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