import json
from datetime import date
from pathlib import Path


class ConversationConsolidationStore:
    """Persist the set of conversation days already consolidated."""

    SCHEMA_VERSION = 1

    def __init__(self, path: Path):
        self._path = path
        self._consolidated_dates: set[date] = set()

    @property
    def path(self) -> Path:
        """Return the consolidation ledger path."""
        return self._path

    def contains(self, period_date: date) -> bool:
        """Return whether a conversation day is already consolidated."""
        return period_date in self._consolidated_dates

    def add(self, period_date: date) -> None:
        """Mark a conversation day as successfully consolidated."""
        self._consolidated_dates.add(period_date)

    def remove(self, period_date: date) -> None:
        """Remove a day from the consolidation ledger."""
        self._consolidated_dates.discard(period_date)

    def list_dates(self) -> tuple[date, ...]:
        """Return consolidated days in chronological order."""
        return tuple(sorted(self._consolidated_dates))

    def save(self) -> None:
        """Persist the consolidation ledger to disk."""
        self._path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        payload = {
            "schema_version": self.SCHEMA_VERSION,
            "consolidated_dates": [
                period_date.isoformat()
                for period_date in self.list_dates()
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
    def load(cls, path: Path) -> "ConversationConsolidationStore":
        """Load a consolidation ledger from disk."""
        if not path.exists():
            raise FileNotFoundError(
                f"Consolidation ledger not found: {path}"
            )

        payload = json.loads(
            path.read_text(encoding="utf-8")
        )

        if payload.get("schema_version") != cls.SCHEMA_VERSION:
            raise ValueError(
                "Unsupported consolidation ledger schema version."
            )

        store = cls(path)

        for value in payload.get("consolidated_dates", []):
            store._consolidated_dates.add(
                date.fromisoformat(value)
            )

        return store

    @classmethod
    def load_or_create(
        cls,
        path: Path,
    ) -> "ConversationConsolidationStore":
        """Load an existing ledger or create a new one."""
        if path.exists():
            return cls.load(path)

        return cls(path)