from dataclasses import dataclass
from enum import Enum
from uuid import UUID, uuid4
import base64

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PublicKey,
)

from .creator_metadata import CREATOR_LINKEDIN, CREATOR_NAME

class OwnershipState(Enum):
    """Lifecycle state of a DUST installation's primary-user relationship."""

    UNINITIALIZED = "uninitialized"
    INITIALIZED = "initialized"
    TRANSFER_PENDING = "transfer_pending"


@dataclass(frozen=True)
class CreatorIdentity:
    """Identity of the original DUST creator."""

    name: str
    profile_url: str
    public_key: str | None = None
    signature: str | None = None

    @classmethod
    def dust_creator(cls) -> "CreatorIdentity":
        """Return the canonical DUST creator identity."""
        return cls(
            name=CREATOR_NAME,
            profile_url=CREATOR_LINKEDIN,
        )
    @classmethod
    def from_creator_key(
        cls,
        creator_key,
    ) -> "CreatorIdentity":
        """Create a cryptographically authorized creator identity."""
        from .creator_verification import CreatorRecord

        identity = creator_key.public_identity()

        unsigned = CreatorRecord(
            name=identity.name,
            profile_url=identity.profile_url,
            signature=b"",
        )

        signature = creator_key.sign(
           unsigned.payload()
)

        return cls(
            name=identity.name,
            profile_url=identity.profile_url,
            public_key=identity.public_key,
            signature=signature,
        )

    def verify(
        self,
        trusted_public_key: Ed25519PublicKey,
    ) -> bool:
        """Verify this creator identity against the trusted key."""
        if not self.public_key or not self.signature:
            return False

        try:
            stored_public_key = base64.b64decode(
                self.public_key,
                validate=True,
            )
            stored_signature = base64.b64decode(
                self.signature,
                validate=True,
            )
        except ValueError:
            return False

        from cryptography.hazmat.primitives import serialization

        trusted_public_bytes = (
            trusted_public_key.public_bytes(
                encoding=serialization.Encoding.Raw,
                format=serialization.PublicFormat.Raw,
            )
        )

        if stored_public_key != trusted_public_bytes:
            return False

        from .creator_verification import CreatorRecord
        from .creator_verification import verify_creator_record

        record = CreatorRecord(
            name=self.name,
            profile_url=self.profile_url,
            signature=stored_signature,
        )

        return verify_creator_record(
            record,
            trusted_public_key,
        )

@dataclass
class InstallationIdentity:
    """Identity and primary-user state of one DUST installation."""

    installation_id: UUID
    primary_user: str | None = None
    state: OwnershipState = OwnershipState.UNINITIALIZED
    pending_primary_user: str | None = None

    @classmethod
    def create(cls) -> "InstallationIdentity":
        """Create a new local installation identity."""
        return cls(
            installation_id=uuid4(),
        )

    def confirm_primary_user(self, name: str) -> None:
        """Initialize the primary user of an uninitialized installation."""
        if self.state != OwnershipState.UNINITIALIZED:
            raise RuntimeError(
                "Primary user can only be initialized once."
            )

        if not name.strip():
            raise ValueError("Primary user name cannot be empty.")

        self.primary_user = name.strip()
        self.state = OwnershipState.INITIALIZED

    def request_primary_user_transfer(self, name: str) -> None:
        """Request transfer of this installation to another primary user."""
        if self.state != OwnershipState.INITIALIZED:
            raise RuntimeError(
                "Primary-user transfer can only be requested "
                "from an initialized installation."
            )

        if not name.strip():
            raise ValueError("New primary user name cannot be empty.")

        self.pending_primary_user = name.strip()
        self.state = OwnershipState.TRANSFER_PENDING

    def confirm_primary_user_transfer(self) -> None:
        """Confirm a pending primary-user transfer."""
        if self.state != OwnershipState.TRANSFER_PENDING:
            raise RuntimeError(
                "There is no pending primary-user transfer."
            )

        if self.pending_primary_user is None:
            raise RuntimeError(
                "Pending primary-user transfer is missing."
            )

        self.primary_user = self.pending_primary_user
        self.pending_primary_user = None
        self.state = OwnershipState.INITIALIZED

    @property
    def is_initialized(self) -> bool:
        """Return whether a primary user has been confirmed."""
        return self.state == OwnershipState.INITIALIZED

    @property
    def primary_user_confirmed(self) -> bool:
        """Return whether the primary user has been confirmed."""
        return self.state == OwnershipState.INITIALIZED


@dataclass(frozen=True)
class DUSTOwnership:
    """Creator identity plus local installation identity."""

    creator: CreatorIdentity
    installation: InstallationIdentity

    @classmethod
    def create(cls) -> "DUSTOwnership":
        """Create a new DUST ownership record."""
        return cls(
            creator=CreatorIdentity.dust_creator(),
            installation=InstallationIdentity.create(),
        )

    def bind_creator_key(self, creator_key):
        """Return ownership with a cryptographically authorized creator."""
        from .ownership import CreatorIdentity, DUSTOwnership

        if (
            self._ownership.creator.public_key is not None
            or self._ownership.creator.signature is not None
        ):
            raise RuntimeError(
                "Creator authorization is already bound."
            )

        creator = CreatorIdentity.from_creator_key(
            creator_key
        )

        self._ownership = DUSTOwnership(
            creator=creator,
            installation=self._ownership.installation,
        )

        return self._ownership
