from uuid import UUID
from dust_core import ownership
from dust_core.creator_metadata import CREATOR_LINKEDIN, CREATOR_NAME
import pytest
from dust_core.ownership import OwnershipState

from dust_core.ownership import (
    CreatorIdentity,
    DUSTOwnership,
    InstallationIdentity,
    OwnershipState,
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
    assert installation.state == OwnershipState.UNINITIALIZED
    assert installation.pending_primary_user is None

    installation.confirm_primary_user("Surya")

    assert installation.primary_user == "Surya"
    assert installation.state == OwnershipState.INITIALIZED
    assert installation.pending_primary_user is None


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

def test_dust_creator_identity():
    creator = CreatorIdentity.dust_creator()

    assert creator.name == CREATOR_NAME
    assert creator.name == "D. UDAY SURYA TEJ"
    assert creator.profile_url == CREATOR_LINKEDIN
    assert (
        creator.profile_url
        == "https://www.linkedin.com/in/d-uday-surya-tej-a955a5379"
    )

def test_dust_ownership_create():
    ownership = DUSTOwnership.create()

    assert ownership.creator.name == "D. UDAY SURYA TEJ"
    assert (
        ownership.creator.profile_url
        == "https://www.linkedin.com/in/d-uday-surya-tej-a955a5379"
    )

    assert ownership.installation.primary_user is None
    assert ownership.installation.state == OwnershipState.UNINITIALIZED
    assert ownership.installation.pending_primary_user is None
    assert ownership.installation.installation_id is not None

def test_dust_ownership_confirms_primary_user():
    ownership = DUSTOwnership.create()

    ownership.installation.confirm_primary_user("Alex")

    assert ownership.installation.primary_user == "Alex"
    assert ownership.installation.state == OwnershipState.INITIALIZED

def test_installation_identity_initialization_state():
    ownership = DUSTOwnership.create()

    assert ownership.installation.is_initialized is False

    ownership.installation.confirm_primary_user("Alex")

    assert ownership.installation.is_initialized is True

def test_primary_user_transfer_flow():
    ownership = DUSTOwnership.create()

    ownership.installation.confirm_primary_user("Alex")

    assert ownership.installation.state == OwnershipState.INITIALIZED
    assert ownership.installation.primary_user == "Alex"

    ownership.installation.request_primary_user_transfer("Sam")

    assert (
        ownership.installation.state
        == OwnershipState.TRANSFER_PENDING
    )
    assert ownership.installation.primary_user == "Alex"
    assert ownership.installation.pending_primary_user == "Sam"

    ownership.installation.confirm_primary_user_transfer()

    assert ownership.installation.state == OwnershipState.INITIALIZED
    assert ownership.installation.primary_user == "Sam"
    assert ownership.installation.pending_primary_user is None


def test_transfer_cannot_be_confirmed_without_pending_transfer():
    ownership = DUSTOwnership.create()

    with pytest.raises(RuntimeError):
        ownership.installation.confirm_primary_user_transfer()


def test_transfer_requires_initialized_installation():
    ownership = DUSTOwnership.create()

    with pytest.raises(RuntimeError):
        ownership.installation.request_primary_user_transfer("Sam")


def test_primary_user_cannot_be_reinitialized():
    ownership = DUSTOwnership.create()

    ownership.installation.confirm_primary_user("Alex")

    with pytest.raises(RuntimeError):
        ownership.installation.confirm_primary_user("Sam")

    assert ownership.installation.primary_user == "Alex"

def test_primary_user_transfer_flow():
    ownership = DUSTOwnership.create()

    ownership.installation.confirm_primary_user("Alex")

    assert ownership.installation.state == OwnershipState.INITIALIZED
    assert ownership.installation.primary_user == "Alex"

    ownership.installation.request_primary_user_transfer("Sam")

    assert (
        ownership.installation.state
        == OwnershipState.TRANSFER_PENDING
    )
    assert ownership.installation.primary_user == "Alex"
    assert ownership.installation.pending_primary_user == "Sam"

    ownership.installation.confirm_primary_user_transfer()

    assert ownership.installation.state == OwnershipState.INITIALIZED
    assert ownership.installation.primary_user == "Sam"
    assert ownership.installation.pending_primary_user is None

def test_transfer_cannot_be_confirmed_without_pending_transfer():
    ownership = DUSTOwnership.create()

    with pytest.raises(RuntimeError):
        ownership.installation.confirm_primary_user_transfer()

def test_transfer_requires_initialized_installation():
    ownership = DUSTOwnership.create()

    with pytest.raises(RuntimeError):
        ownership.installation.request_primary_user_transfer("Sam")

def test_primary_user_cannot_be_reinitialized():
    ownership = DUSTOwnership.create()

    ownership.installation.confirm_primary_user("Alex")

    with pytest.raises(RuntimeError):
        ownership.installation.confirm_primary_user("Sam")

    assert ownership.installation.primary_user == "Alex"
    assert ownership.installation.state == OwnershipState.INITIALIZED