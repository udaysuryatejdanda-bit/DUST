from .ownership import DUSTOwnership


class OwnershipService:
    """Manage DUST creator and primary-user relationships."""

    def __init__(self, ownership: DUSTOwnership):
        self._ownership = ownership

    @property
    def ownership(self) -> DUSTOwnership:
        """Return the current ownership state."""
        return self._ownership

    @property
    def creator_name(self) -> str:
        """Return the permanent DUST creator's name."""
        return self._ownership.creator.name

    @property
    def creator_profile_url(self) -> str:
        """Return the creator's public profile URL."""
        return self._ownership.creator.profile_url

    @property
    def primary_user(self) -> str | None:
        """Return the primary user of this installation."""
        return self._ownership.installation.primary_user

    def initialize(self, primary_user: str) -> None:
        """Confirm the primary user for this installation."""
        if self.is_initialized():
            raise RuntimeError(
                "This DUST installation already has a confirmed primary user."
            )

        self._ownership.installation.confirm_primary_user(primary_user)
    def is_initialized(self) -> bool:
        """Return whether the installation has a confirmed primary user."""

        return self._ownership.installation.is_initialized

    def needs_initialization(self) -> bool:
        """Return whether this installation still needs initialization."""
        return not self.is_initialized()

    def is_creator(self, name: str) -> bool:
        """Return whether a name matches the DUST creator."""
        return name.strip() == self._ownership.creator.name

    def is_primary_user(self, name: str) -> bool:
        """Return whether a name matches the installation's primary user."""
        primary_user = self.primary_user

        if primary_user is None:
            return False

        return name.strip() == primary_user