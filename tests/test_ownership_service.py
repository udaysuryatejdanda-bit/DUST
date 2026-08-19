import pytest
from dust_core.ownership import DUSTOwnership
from dust_core.ownership_service import OwnershipService


def test_ownership_service_initialization():
    ownership = DUSTOwnership.create()
    service = OwnershipService(ownership)

    assert service.is_initialized() is False
    assert service.creator_name == "D. UDAY SURYA TEJ"
    assert service.primary_user is None


def test_ownership_service_sets_primary_user():
    ownership = DUSTOwnership.create()
    service = OwnershipService(ownership)

    service.initialize("D. UDAY SURYA TEJ")

    assert service.is_initialized() is True
    assert service.primary_user == "D. UDAY SURYA TEJ"


def test_creator_and_primary_user_are_separate_roles():
    ownership = DUSTOwnership.create()
    service = OwnershipService(ownership)

    service.initialize("Alex")

    assert service.creator_name == "D. UDAY SURYA TEJ"
    assert service.primary_user == "Alex"

    assert service.is_creator("D. UDAY SURYA TEJ") is True
    assert service.is_creator("Alex") is False

    assert service.is_primary_user("Alex") is True
    assert service.is_primary_user("D. UDAY SURYA TEJ") is False


def test_creator_can_also_be_primary_user():
    ownership = DUSTOwnership.create()
    service = OwnershipService(ownership)

    service.initialize("D. UDAY SURYA TEJ")

    assert service.is_creator("D. UDAY SURYA TEJ") is True
    assert service.is_primary_user("D. UDAY SURYA TEJ") is True

def test_primary_user_cannot_be_reinitialized():
    ownership = DUSTOwnership.create()
    service = OwnershipService(ownership)

    service.initialize("Alex")

    with pytest.raises(RuntimeError):
        service.initialize("Bob")

    assert service.primary_user == "Alex"