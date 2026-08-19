from uuid import UUID

import pytest

from dust_core.ownership import (
    CreatorIdentity,
    DUSTOwnership,
    InstallationIdentity,
)


def test_installation_identity_is_unique():
    first = InstallationIdentity.create()
    second = InstallationIdentity.create()

    assert isinstance(first.installation_id, UUID)
    assert isinstance(second.installation_id, UUID)
    assert first.installation_id != second.installation_id


def test_primary_user_confirmation():
    installation = InstallationIdentity.create()

    assert installation.primary_user is None
    assert installation.primary_user_confirmed is False

    installation.confirm_primary_user("Surya")

    assert installation.primary_user == "Surya"
    assert installation.primary_user_confirmed is True


def test_empty_primary_user_is_rejected():
    installation = InstallationIdentity.create()

    with pytest.raises(ValueError):
        installation.confirm_primary_user("   ")


def test_dust_ownership():
    creator = CreatorIdentity(
        name="Surya",
        profile_url="https://www.linkedin.com/",
    )

    installation = InstallationIdentity.create()
    installation.confirm_primary_user("Surya")

    ownership = DUSTOwnership(
        creator=creator,
        installation=installation,
    )

    assert ownership.creator.name == "Surya"
    assert ownership.installation.primary_user == "Surya"
    assert ownership.installation.primary_user_confirmed is True