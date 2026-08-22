from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from dust_core.creator_metadata import CREATOR_LINKEDIN, CREATOR_NAME
from dust_core.creator_verification import (
    CreatorAuthorizationRecord,
    CreatorRecord,
    verify_creator_authorization,
    verify_creator_record,
)


def test_creator_record_verifies():
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    unsigned = CreatorRecord(
        name=CREATOR_NAME,
        profile_url=CREATOR_LINKEDIN,
        signature=b"",
    )

    signature = private_key.sign(unsigned.payload())

    record = CreatorRecord(
        name=unsigned.name,
        profile_url=unsigned.profile_url,
        signature=signature,
    )

    assert verify_creator_record(record, public_key) is True


def test_modified_creator_record_fails_verification():
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    original = CreatorRecord(
        name="Surya",
        profile_url="https://www.linkedin.com/",
        signature=b"",
    )

    signature = private_key.sign(original.payload())

    modified = CreatorRecord(
        name="Someone Else",
        profile_url=original.profile_url,
        signature=signature,
    )

    assert verify_creator_record(modified, public_key) is False

def test_dust_creator_metadata():
    assert CREATOR_NAME == "D. UDAY SURYA TEJ"
    assert (
        CREATOR_LINKEDIN
        == "https://www.linkedin.com/in/d-uday-surya-tej-a955a5379"
    )


def test_creator_authorization_verifies():
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    unsigned = CreatorAuthorizationRecord(
        name=CREATOR_NAME,
        profile_url=CREATOR_LINKEDIN,
        installation_id="installation-a",
        signature=b"",
    )

    signature = private_key.sign(
        unsigned.payload()
    )

    record = CreatorAuthorizationRecord(
        name=unsigned.name,
        profile_url=unsigned.profile_url,
        installation_id=unsigned.installation_id,
        signature=signature,
    )

    assert (
        verify_creator_authorization(
            record,
            public_key,
        )
        is True
    )

def test_creator_authorization_rejects_different_installation():
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    signature = private_key.sign(
        CreatorAuthorizationRecord(
            name=CREATOR_NAME,
            profile_url=CREATOR_LINKEDIN,
            installation_id="installation-a",
            signature=b"",
        ).payload()
    )

    record = CreatorAuthorizationRecord(
        name=CREATOR_NAME,
        profile_url=CREATOR_LINKEDIN,
        installation_id="installation-b",
        signature=signature,
    )

    assert (
        verify_creator_authorization(
            record,
            public_key,
        )
        is False
    )