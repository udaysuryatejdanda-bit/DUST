from dataclasses import dataclass
from enum import Enum
from uuid import UUID, uuid4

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

    @classmethod
    def dust_creator(cls) -> "CreatorIdentity":
        """Return the canonical DUST creator identity."""
        return cls(
            name=CREATOR_NAME,
            profile_url=CREATOR_LINKEDIN,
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

