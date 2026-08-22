from pathlib import Path

from platformdirs import user_data_dir

class DUSTDataPaths:
    """Resolve DUST's platform-appropriate local data paths."""

    APP_NAME = "DUST"

    def __init__(self, root: Path | None = None):
        self._root = root or Path(
            user_data_dir(self.APP_NAME)
        )

    @property
    def root(self) -> Path:
        """Return DUST's local data directory."""
        return self._root

    @property
    def ownership_file(self) -> Path:
        """Return the path used for persistent ownership."""
        return self.root / "ownership.json"

    @property
    def memory_directory(self) -> Path:
        """Return the future persistent-memory directory."""
        return self.root / "memory"

    @property
    def memory_file(self) -> Path:
        """Return the path used for persistent memories."""
        return self.memory_directory / "memories.json"

    @property
    def conversation_archive_file(self) -> Path:
        """Return the raw conversation archive path."""
        return self.root / "conversation_archive.jsonl"

    @property
    def conversation_memory_directory(self) -> Path:
        """Return the directory for compressed conversation memories."""
        return self.root / "conversation_memory"

    @property
    def conversation_memory_file(self) -> Path:
        """Return the persistent daily conversation-memory file."""
        return (
            self.conversation_memory_directory
            / "conversation_memories.json"
        )

    @property
    def consolidation_ledger_file(self) -> Path:
        """Return the persistent consolidation ledger path."""
        return self.root / "consolidation_ledger.json"

    @property
    def embedding_directory(self) -> Path:
        """Return the directory for persisted memory embeddings."""
        return self.root / "embeddings"

    @property
    def embedding_file(self) -> Path:
        """Return the persistent memory embedding store path."""
        return (
            self.embedding_directory
            / "memory_embeddings.json"
        )

    @property
    def creator_key_directory(self) -> Path:
        """Return the directory for creator key material."""
        return self.root / "creator"

    @property
    def creator_private_key_file(self) -> Path:
        """Return the encrypted creator private-key path."""
        return (
            self.creator_key_directory
            / "creator_private_key.pem"
        )
    
    @property
    def embedding_directory(self) -> Path:
        """Return the directory for persisted memory embeddings."""
        return self.root / "embeddings"

    @property
    def embedding_file(self) -> Path:
        """Return the persistent memory embedding store path."""
        return (
            self.embedding_directory
            / "memory_embeddings.json"
        )