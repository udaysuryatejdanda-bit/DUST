from dataclasses import dataclass
from uuid import UUID, uuid4
from .creator_metadata import CREATOR_LINKEDIN, CREATOR_NAME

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
    primary_user_confirmed: bool = False

    @classmethod
    def create(cls) -> "InstallationIdentity":
        """Create a new local installation identity."""
        return cls(
            installation_id=uuid4(),
        )

    def confirm_primary_user(self, name: str) -> None:
        """Set and confirm the primary user for this installation."""
        if not name.strip():
            raise ValueError("Primary user name cannot be empty.")

        self.primary_user = name.strip()
        self.primary_user_confirmed = True

    @property
    def is_initialized(self) -> bool:
        """Return whether a primary user has been confirmed."""
        return self.primary_user_confirmed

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

