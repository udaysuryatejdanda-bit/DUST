from pathlib import Path

from .creator_key import CreatorKey


class CreatorKeyStore:
    """Persist and load the encrypted DUST creator private key."""

    def __init__(self, path: Path):
        self._path = path

    @property
    def path(self) -> Path:
        """Return the creator private-key storage path."""
        return self._path

    def exists(self) -> bool:
        """Return whether a creator private key exists."""
        return self._path.exists()

    def save(
        self,
        creator_key: CreatorKey,
        password: bytes,
    ) -> None:
        """Persist an encrypted creator private key."""
        if not password:
            raise ValueError(
                "Creator key password cannot be empty."
            )

        self._path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        encrypted_key = creator_key.export_private_key(
            password
        )

        temporary_path = self._path.with_suffix(
            self._path.suffix + ".tmp"
        )

        temporary_path.write_bytes(
            encrypted_key
        )

        temporary_path.replace(self._path)

    def load(
        self,
        password: bytes,
    ) -> CreatorKey:
        """Load an encrypted creator private key."""
        if not self._path.exists():
            raise FileNotFoundError(
                f"Creator private key not found: {self._path}"
            )

        if not password:
            raise ValueError(
                "Creator key password cannot be empty."
            )

        encrypted_key = self._path.read_bytes()

        return CreatorKey.load_private_key(
            encrypted_key,
            password,
        )

    def delete(self) -> bool:
        """Delete the stored creator private key."""
        if not self._path.exists():
            return False

        self._path.unlink()
        return True