from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path

@dataclass(frozen=True)
class MemoryRecord:
    """A single persistent DUST memory."""

    key: str
    value: str
    category: str
    source: str
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime | None = None


class MemoryStore:
    """In-memory representation of persistent DUST memories."""

    def __init__(self, path: Path | None = None) -> None:
       self._memories: dict[str, MemoryRecord] = {}
       self._path = path

    @property
    def path(self) -> Path | None:
       """Return the configured persistence path."""
       return self._path

    def save(self) -> None:
       """Persist all memories to local storage."""
       if self._path is None:
          raise RuntimeError(
            "Memory persistence path is not configured."
        )

       self._path.parent.mkdir(parents=True, exist_ok=True)

       payload = {
           "schema_version": 1,
           "memories": [
               {
                   "key": memory.key,
                   "value": memory.value,
                   "category": memory.category,
                   "source": memory.source,
                   "created_at": memory.created_at.isoformat(),
                   "updated_at": (
                       memory.updated_at.isoformat()
                       if memory.updated_at is not None
                       else None
                   ),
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
    def load(cls, path: Path) -> "MemoryStore":
        """Load a memory store from local storage."""
        if not path.exists():
            raise FileNotFoundError(
                f"Memory file not found: {path}"
            )

        payload = json.loads(
            path.read_text(encoding="utf-8")
        )

        if payload.get("schema_version") != 1:
            raise ValueError(
                "Unsupported memory schema version."
            )

        store = cls(path)

        for item in payload.get("memories", []):
            record = MemoryRecord(
                key=item["key"],
                value=item["value"],
                category=item["category"],
                source=item["source"],
                created_at=datetime.fromisoformat(
                    item["created_at"]
                ),
                updated_at=(
                    datetime.fromisoformat(
                        item["updated_at"]
                    )
                    if item["updated_at"] is not None
                    else None
                ),
            )

            store._memories[record.key] = record

        return store

    @classmethod
    def load_or_create(cls, path: Path) -> "MemoryStore":
        """Load an existing memory store or create a new one."""
        if path.exists():
            return cls.load(path)

        return cls(path)

    def remember(
        self,
        key: str,
        value: str,
        category: str,
        source: str,
    ) -> MemoryRecord:
        """Create or replace a memory."""
        if not key.strip():
            raise ValueError("Memory key cannot be empty.")

        if not value.strip():
            raise ValueError("Memory value cannot be empty.")

        now = datetime.now(timezone.utc)

        existing = self._memories.get(key)

        record = MemoryRecord(
            key=key.strip(),
            value=value.strip(),
            category=category.strip(),
            source=source.strip(),
            created_at=(
                existing.created_at
                if existing is not None
                else now
            ),
            updated_at=now if existing is not None else None,
        )

        self._memories[key.strip()] = record

        return record

    def get(self, key: str) -> MemoryRecord | None:
        """Return a memory by key."""
        return self._memories.get(key)

    def delete(self, key: str) -> bool:
        """Delete a memory and report whether it existed."""
        return self._memories.pop(key, None) is not None

    def list_memories(self) -> tuple[MemoryRecord, ...]:
        """Return all stored memories."""
        return tuple(self._memories.values())

    def clear(self) -> None:
        """Clear all memories."""
        self._memories.clear()