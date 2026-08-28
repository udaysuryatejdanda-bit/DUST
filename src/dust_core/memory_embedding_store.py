import json
import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class MemoryEmbeddingRecord:
    """A persisted embedding for one DUST memory."""

    kind: str
    source_key: str
    model_name: str
    content_hash: str
    vector: tuple[float, ...]
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime | None = None

    @property
    def dimension(self) -> int:
        """Return the embedding vector dimension."""
        return len(self.vector)


class MemoryEmbeddingStore:
    """Persist embeddings used by DUST memory retrieval."""

    SCHEMA_VERSION = 2

    def __init__(self, path: Path):
        self._path = path
        self._embeddings: dict[tuple[str, str], MemoryEmbeddingRecord] = {}

    def is_compatible(
    self,
    kind: str,
    source_key: str,
    model_name: str,
    content_hash: str,
    dimension: int,
) -> bool:
        """Return whether a stored embedding matches the requested configuration."""
        record = self.get(
            kind=kind,
            source_key=source_key,
        )

        if record is None:
            return False

        return (
    record.model_name == model_name
    and record.content_hash == content_hash
    and record.dimension == dimension
    )

    @property
    def path(self) -> Path:
        """Return the embedding-store path."""
        return self._path

    def upsert(
    self,
    kind: str,
    source_key: str,
    model_name: str,
    content_hash: str,
    vector: tuple[float, ...],
) -> MemoryEmbeddingRecord:
        """Create or replace an embedding."""
        kind = kind.strip()
        source_key = source_key.strip()
        model_name = model_name.strip()
        content_hash = content_hash.strip()

        if not kind:
            raise ValueError("Embedding kind cannot be empty.")

        if not source_key:
            raise ValueError(
                "Embedding source key cannot be empty."
            )

        if not model_name:
            raise ValueError(
                "Embedding model name cannot be empty."
            )

        if not content_hash:
         raise ValueError(
         "Embedding content hash cannot be empty."
        )

        if not vector:
            raise ValueError(
                "Embedding vector cannot be empty."
            )

        normalized_vector = tuple(
            float(value)
            for value in vector
        )
        dimension = len(normalized_vector)

        if dimension <= 0:
            raise ValueError(
                "Embedding vector dimension must be positive."
            )

        if not all(
            math.isfinite(value)
            for value in normalized_vector
        ):
            raise ValueError(
                "Embedding vector must contain only finite values."
            )

        key = (kind, source_key)
        now = datetime.now(timezone.utc)

        existing = self._embeddings.get(key)

        record = MemoryEmbeddingRecord(
    kind=kind,
    source_key=source_key,
    model_name=model_name,
    content_hash=content_hash,
    vector=normalized_vector,
    created_at=(
        existing.created_at
        if existing is not None
        else now
    ),
    updated_at=(
        now
        if existing is not None
        else None
    ),
)

        self._embeddings[key] = record

        return record

    def get(
        self,
        kind: str,
        source_key: str,
    ) -> MemoryEmbeddingRecord | None:
        """Return an embedding by memory kind and source key."""
        return self._embeddings.get(
            (kind, source_key)
        )

    def delete(
        self,
        kind: str,
        source_key: str,
    ) -> bool:
        """Delete an embedding."""
        return (
            self._embeddings.pop(
                (kind, source_key),
                None,
            )
            is not None
        )

    def list_embeddings(
        self,
    ) -> tuple[MemoryEmbeddingRecord, ...]:
        """Return all persisted embeddings."""
        return tuple(
            sorted(
                self._embeddings.values(),
                key=lambda record: (
                    record.kind,
                    record.source_key,
                ),
            )
        )

    def clear(self) -> None:
        """Clear all embeddings."""
        self._embeddings.clear()

    def save(self) -> None:
        """Persist embeddings to local storage."""
        self._path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        payload = {
            "schema_version": self.SCHEMA_VERSION,
            "embeddings": [
                {
                    "kind": record.kind,
                    "source_key": record.source_key,
                    "model_name": record.model_name,
                    "content_hash": record.content_hash,
                    "dimension": record.dimension,
                    "vector": list(record.vector),
                    "created_at": record.created_at.isoformat(),
                    "updated_at": (
                        record.updated_at.isoformat()
                        if record.updated_at is not None
                        else None
                    ),
                }
                for record in self.list_embeddings()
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
    def load(
        cls,
        path: Path,
    ) -> "MemoryEmbeddingStore":
        """Load persisted embeddings from disk."""
        if not path.exists():
            raise FileNotFoundError(
                f"Embedding store not found: {path}"
            )

        payload = json.loads(
            path.read_text(encoding="utf-8")
        )

        schema_version = payload.get("schema_version")

        if schema_version not in (1, cls.SCHEMA_VERSION):
            raise ValueError(
                "Unsupported memory embedding schema version."
            )

        store = cls(path)

        for item in payload.get("embeddings", []):
            vector = tuple(
                float(value)
                for value in item["vector"]
            )
            dimension = item.get(
                "dimension",
                len(vector),
            )

            if dimension != len(vector):
                raise ValueError(
                    "Stored embedding dimension does not "
                    "match its vector length."
                )

            record = MemoryEmbeddingRecord(
                kind=item["kind"],
                source_key=item["source_key"],
                model_name=item["model_name"],
                vector=vector,
                content_hash=item.get(
                  "content_hash",
                    "legacy-schema-1",
                ),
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

            store._embeddings[
                (record.kind, record.source_key)
            ] = record

        return store

    @classmethod
    def load_or_create(
        cls,
        path: Path,
    ) -> "MemoryEmbeddingStore":
        """Load an existing embedding store or create a new one."""
        if path.exists():
            return cls.load(path)

        return cls(path)