import json
from pathlib import Path
from uuid import UUID
from .data_paths import DUSTDataPaths

from .ownership import CreatorIdentity, DUSTOwnership, OwnershipState

from .creator_metadata import (
    CREATOR_LINKEDIN,
    CREATOR_NAME,
)
from .ownership import (
    CreatorIdentity,
    DUSTOwnership,
    OwnershipState,
)


class OwnershipStore:
    """Persist DUST installation ownership locally."""

    def __init__(
        self,
        path: Path | None = None,
        data_paths: DUSTDataPaths | None = None,
    ):
        if path is not None:
           self._path = path
        else:
           paths = data_paths or DUSTDataPaths()
           self._path = paths.ownership_file

    @property
    def path(self) -> Path:
        """Return the local ownership storage path."""
        return self._path

    def exists(self) -> bool:
        """Return whether persistent ownership data exists."""
        return self._path.exists()

    def save(self, ownership: DUSTOwnership) -> None:
        """Persist ownership state to local storage."""
        self._path.parent.mkdir(parents=True, exist_ok=True)

        payload = {
    "schema_version": 1,
    "creator": {
        "name": ownership.creator.name,
        "profile_url": ownership.creator.profile_url,
        "public_key": ownership.creator.public_key,
        "signature": ownership.creator.signature,
    },
    "installation_id": str(
        ownership.installation.installation_id
    ),
    "state": ownership.installation.state.value,
    "primary_user": ownership.installation.primary_user,
    "pending_primary_user": (
        ownership.installation.pending_primary_user
    ),
}

        temporary_path = self._path.with_suffix(
            self._path.suffix + ".tmp"
        )

        temporary_path.write_text(
            json.dumps(payload, indent=2),
            encoding="utf-8",
        )

        temporary_path.replace(self._path)

    def load(self) -> DUSTOwnership:
        """Load ownership state from local storage."""
        if not self._path.exists():
            raise FileNotFoundError(
                f"Ownership file not found: {self._path}"
            )

        payload = json.loads(
            self._path.read_text(encoding="utf-8")
        )

        if payload.get("schema_version") != 1:
            raise ValueError("Unsupported ownership schema version.")

        from .ownership import InstallationIdentity

        installation = InstallationIdentity(
            installation_id=UUID(payload["installation_id"]),
            state=OwnershipState(payload["state"]),
            primary_user=payload["primary_user"],
            pending_primary_user=payload["pending_primary_user"],
        )

        creator_payload = payload.get("creator", {})
        
        creator = CreatorIdentity(
           name=creator_payload.get(
               "name",
               CREATOR_NAME,
            ),
        profile_url=creator_payload.get(
              "profile_url",
              CREATOR_LINKEDIN,
            ),
        public_key=creator_payload.get(
              "public_key"
            ),
        signature=creator_payload.get(
              "signature"
            ),
        )

        return DUSTOwnership(
           creator=creator,
           installation=installation,
        )

    def load_or_create(self) -> DUSTOwnership:
        """Load existing ownership or create a new local installation."""
        if self.exists():
            return self.load()

        ownership = DUSTOwnership.create()
        self.save(ownership)

        return ownership